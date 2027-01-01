# Reduced Gatehouse ruleset

[`gatehouse.yaml`](gatehouse.yaml) runs Attack → Move → Attack as three separate
issues. The optional guard reaction resolves within Move. This package owns
the definition and behavioral tests; it is not a full ruleset or an
implementation of the Draft 10 schema.

The test reads the file in this package and passes its text to `engine.load`.
Use `game.issue(actor, command, target, draws)` for a targeted command, and
`game.issue_route(actor, command, route, draws, choose)` for a route command.
The route is a nonempty list of destination `engine.Square`s, excluding the
starting square. Inspect state with `game.field(entity, field)` and
`game.position(entity)`. Each successful issue returns its own receipt with
rolls, field changes, completed crossings, and choices, ordered within each
list. The caller supplies die faces in execution order; unused draws are
ignored.

`choose(offer)` runs synchronously when there is an eligible offer. It receives
the owner, prompt, and proposed crossing (mover, origin, destination) and
returns `true` to accept or `false` to decline. An accepted offer resolves
before the crossing is applied or charged. If it makes the mover unable to
continue, Move succeeds with only the completed prefix and the reaction.
An error leaves the game untouched, but cannot undo a callback already made.

## Supported syntax for this slice

- One YAML document with nonempty `entities` and `commands` maps. Identifiers
  start with a lowercase ASCII letter and may also contain digits and
  underscores after it. Entity properties are unsigned integers, apart from
  the optional `grants` list of command IDs and `position: [x, y]` with unsigned
  coordinates. The clear grid has eight neighbors per square (maximum
  coordinate difference of one); there are no board bounds or occupancy rules.
- Each command has a nonempty `resolve` list or a `walk` body. An actor can
  issue only a command listed in its grants. Optional `requires` maps that
  actor's field names to inclusive minimums, e.g. `{hp: 1}`. For `resolve`,
  the two entity references are `self` (the actor) and `target` (the caller's
  target).
- `walk` specifies `spend: self.field` and a positive `amount` per crossing.
  The engine checks the entire route for contiguity and sufficient starting
  balance before taking any steps or offering choices. It rechecks the
  mover's requirements and balance after any before-crossing resolution.
- A `walk` can specify one `before_crossing` offer. `owner` names an entity
  other than the mover. `leaves_reach: self.field` reads that owner's reach
  in squares: the origin must be at or inside that distance and the
  destination strictly outside. Optional `requires` checks the owner's fields
  before offering the `offer` text. On acceptance the inline `resolve` list
  executes with `self` as owner and `target` as mover; on decline it does not
  run. Inline resolution is not an issued command.
- `spend: self.field` with a positive integer `amount` subtracts that amount or
  rejects on insufficient balance.
- `roll: dN` with `as` (a unique label within the command) and a nonnegative
  `bonus` adds the bonus to a supplied face from `1` to `N`.
- `if: label.total >= target.field` runs the nonempty `then` list on a tie or
  higher. These spaces are required; there is no general expression language.
  `reduce: target.field` with `amount: label.total` subtracts that total,
  stopping at zero. Both operations refer to rolls already executed in the
  command; a missing roll or field rejects the issue.

Duplicate YAML keys, anchors, tags, and aliases are not supported. This slice
does not define traits, critical hits, turns, competing reactions, durable
prompts, or history.

## Run the demonstration

From the repository root with the [pinned Blood toolchain](../../README.md#native-blood-workspace):

```sh
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native .)
```

Expected: `ok listed=0 picked=9 executed=9 passed=9 failed=0 skipped=0 refused=0`.

The tests verify the guard takes 9 damage on the first Attack. The route
`[1,0] → [1,1] → [2,1] → [3,1]` costs 5 movement per completed crossing.
Declining before the second crossing spends no reaction. Accepting spends the
guard's reaction and deals 7 damage; Branna continues at 42 HP or, if she
started at 7 HP, stops at `[1,1]` with 25 movement and cannot issue the second
Attack. When able, her separate second Attack deals 8 damage to the scout and
spends her remaining attack. Tests also cover invalid route tails, invalid
draws, and loading fresh definitions with different authored values.

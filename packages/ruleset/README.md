# Reduced Gatehouse ruleset

[`gatehouse.yaml`](gatehouse.yaml) is a runnable fixture for one issued Attack,
not a full ruleset or an implementation of the Draft 10 schema. This package
owns the definition and behavioral tests. The engine does not know the names
of the command, entities, or their fields.

The test reads the file in this package and passes its text to `engine.load`.
The returned game exposes `game.issue(actor, command, target, draws)` and
`game.field(entity, field)`. Issuing returns ordered lists of roll facts and
field changes. The caller supplies die faces in execution order; unneeded
draws are ignored. A rejected command does not change the game.

## Supported syntax for this slice

- One YAML document with nonempty `entities` and `commands` maps. Identifiers
  start with a lowercase ASCII letter and may also contain digits and
  underscores after it. Entity properties are unsigned integers, apart from
  the optional `grants` list of command IDs.
- Each command has a nonempty `resolve` list. An actor can issue only a command
  listed in its grants. The two entity references are `self` (the actor) and
  `target` (the target passed by the caller).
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
does not define traits, critical hits, turns, movement, reactions, or history.

## Run the demonstration

From the repository root with the [pinned Blood toolchain](../../README.md#native-blood-workspace):

```sh
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native .)
```

The same native test loads the authored YAML, then loads a fresh copy with the
hit bonus changed from `7` to `6`. Face `8` first ties defense `15`; damage
`5 + 4` drops the guard from `30` to `21`. On the fresh load, the hit total is
`14`, there is no damage roll, and the guard stays at `30`. Each issue spends
one of Branna's two attacks. No engine rebuild or edit to a running game is
involved.

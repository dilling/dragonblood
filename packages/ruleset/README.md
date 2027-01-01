# Reduced Gatehouse ruleset

[`gatehouse.yaml`](gatehouse.yaml) runs Attack → Move → Attack as three separate
commands. The optional defender feature resolves within Move. This package owns
the definition and behavioral tests; it is not a full ruleset or an
implementation of the Draft 10 schema.

The test reads the file in this package and passes its text to `engine.load`.
Use `game.issue(actor, command, target, draws)` for a targeted command, and
`game.issue_route(actor, command, route, draws, choose)` for a route command.
The route is a nonempty list of destination `engine.Square`s, excluding the
starting square. Inspect state with `game.field(entity, field)` and
`game.position(entity)`. Each successful issue returns its own receipt.
`receipt.batch` identifies the issued actor and command and holds one ordered
`facts` list, including changes, crossings, choices, rolls, and calls.
The grouped lists on the receipt are convenience views, not the replay input.
The caller supplies die faces in execution order; unused draws are ignored.

`choose(offer)` runs synchronously when there is an eligible offer. It receives
the owner, prompt, and proposed crossing (mover, origin, destination) and
returns `true` to accept or `false` to decline. An accepted offer resolves
before the crossing is applied or charged. If it makes the mover unable to
continue, Move succeeds with only the completed prefix and the reaction.
An error leaves the game untouched, but cannot undo a callback already made.

## Command history

Each successful `issue` or `issue_route` creates one history step. `game.undo()`
restores the state before the last applied command. `game.redo()` restores
the next recorded result without re-running rules, requesting choices, or
taking new die rolls. Both return `Option<engine.Receipt>` with the original
forward receipt, not an inverse receipt. At either end, the unavailable
operation returns `.None` and leaves the game unchanged.

`game.initial()` returns a detached entity projection; `game.committed()`
returns the applied prefix of fact batches, excluding redo. Apply each batch
with `projection.apply(batch)`. It sets recorded values and positions and
returns the recorded observations in a receipt. It checks prior values and
origins, but neither loads definitions nor resolves anything. Compare the
result at each boundary with the corresponding `game.projection()` captured
during live play. The initial entity state includes the fixed grants and feature
attachments for that game. The compiled definitions never change during a run.

A Move is one step: all completed crossings, movement costs, and the nested
reaction are restored together. A failed issue leaves both undo and redo
unchanged; a new successful issue after undo discards the redo path. History
belongs to this in-memory game only. Loading YAML starts a fresh game with
no history; there is no persistence or rewind within a command.

## Supported syntax for this slice

- One YAML document with nonempty `entities` and `commands` maps and an optional
  `features` map. Identifiers
  start with a lowercase ASCII letter and may also contain digits and
  underscores after it. Entity properties are unsigned integers, apart from
  optional `grants` and `features` lists of IDs and `position: [x, y]` with
  unsigned coordinates. The clear grid has eight neighbors per square (maximum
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
- A feature can subscribe `before: crossing`, independently of `walk`. Its
  `leaves_reach: self.field` reads the owner's reach in squares: the owner
  cannot be the mover, the origin must be at or inside reach, and the
  destination strictly outside. Optional `requires` checks the owner's fields.
  The `offer` text goes to the eligible owner. On acceptance the feature's
  `resolve` list executes with `self` as owner and `target` as mover. Decline
  records the choice and skips that list. Competing eligible offers are
  unsupported.
- `call: command_id` invokes a fixed `resolve` command with the current `self`
  and `target`. The callee's requirements apply, but only an issued root needs a
  grant. Calls have separate roll labels and share the root's draw cursor.
  Unknown, route-taking, or cyclic calls are rejected at load. The root is
  limited to 1,024 `resolve` steps in total, including delegation.
- `spend: self.field` with a positive integer `amount` subtracts that amount or
  rejects on insufficient balance.
- `roll: dN` with `as` (a unique label within the program) and a nonnegative
  `bonus` adds the bonus to a supplied face from `1` to `N`. The die and bonus
  can instead read `self.field` for the side count and bonus respectively.
- `if: label.total >= target.field` runs the nonempty `then` list on a tie or
  higher. These spaces are required; there is no general expression language.
  `reduce: target.field` with `amount: label.total` subtracts that total,
  stopping at zero. Both operations refer to rolls already executed in the
  command; a missing roll or field rejects the issue.

Duplicate YAML keys, anchors, tags, and aliases are not supported. This slice
does not define traits, critical hits, turns, competing reactions, durable
prompts, or live definition edits.

## Run the demonstration

From the repository root with the [pinned Blood toolchain](../../README.md#native-blood-workspace):

```sh
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native .)
```

Expected: `ok listed=0 picked=14 executed=14 passed=14 failed=0 skipped=0 refused=0`.

The two correction checks can also be run independently (each selects one test):

```sh
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native . -k 'reconstructs every command boundary')
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native . -k 'transfers the defender feature')
```

To run just the three-command undo/redo demonstration:

```sh
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native . -k 'Gatehouse undoes and redoes')
```

Expected: `ok listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0`.
The demonstration asserts these states on issue, through three undos (bottom
to top), and through three redos (top to bottom), and checks that redo returns
the original ordered batch and grouped receipt.

| Checkpoint | Branna's square | HP (Branna / guard / scout) | Movement | Attacks | Guard reactions |
| --- | --- | --- | ---: | ---: | ---: |
| Start | `[1,0]` | `49 / 30 / 12` | 30 | 2 | 1 |
| Attack guard | `[1,0]` | `49 / 21 / 12` | 30 | 1 | 1 |
| Move, guard accepts | `[3,1]` | `42 / 21 / 12` | 15 | 1 | 0 |
| Attack scout | `[3,1]` | `42 / 21 / 4` | 15 | 0 | 0 |

The tests verify the guard takes 9 damage on the first Attack. The route
`[1,0] → [1,1] → [2,1] → [3,1]` costs 5 movement per completed crossing.
Declining before the second crossing spends no reaction. Accepting spends the
guard's reaction and deals 7 damage; Branna continues at 42 HP or, if she
started at 7 HP, stops at `[1,1]` with 25 movement and cannot issue the second
Attack. When able, her separate second Attack deals 8 damage to the scout and
spends her remaining attack. Tests also cover invalid route tails, invalid
draws, and loading fresh definitions with different authored values.

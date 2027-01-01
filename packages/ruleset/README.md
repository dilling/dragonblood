# Native ruleset demonstrations

## Gatehouse

[`gatehouse.yaml`](gatehouse.yaml) runs Attack → Move → Attack as three separate
commands in the original tests. The same definition and defender feature also
run the [mixed discovery demonstration](mixed-gatehouse.md), including the
weapon swap. This package owns the definition and behavioral tests; it is not
a full ruleset or an implementation of the Draft 10 schema.

The test reads the file in this package and passes its text to `engine.load`.
Use `game.discover(actor)` and `game.submit_with_choices(request, draw, choose)`
for both targeted and route commands. The M1 tests also cover the original
direct actor-grant adapters `game.issue(actor, command, target, draws)` and
`game.issue_route(actor, command, route, draws, choose)`.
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

Each successful issuance creates one history step. `game.undo()`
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

- One YAML document with nonempty `entities` and `commands` maps and optional
  `features`, `traits` and `items` maps. Identifiers
  start with a lowercase ASCII letter and may also contain digits and
  underscores after it. Entity properties are unsigned integers, apart from
  `label`, `grants`, `features`, `traits`, `inventory`, `equipped` and
  `position: [x, y]` with unsigned coordinates. The clear grid has eight neighbors per square (maximum
  coordinate difference of one); there are no board bounds or occupancy rules.
- Each command has a nonempty `resolve` list, a `walk` body, or the bounded
  Equip/Stow/reduction shorthand below. Labels are presentation only; when
  omitted the identifier is displayed. An actor can issue only a command
  granted by itself, an attached trait, or a currently equipped copy. Optional `requires` maps that
  actor's field names to inclusive minimums, e.g. `{hp: 1}`. For `resolve`,
  the two entity references are `self` (the actor) and `target` (the caller's
  target). The legacy positional target is discovered as a named `target`,
  or the definition can declare a name with `inputs: {name: entity}`.
- `walk` specifies `spend: self.field` and a positive `amount` per crossing.
  The engine checks the entire route for contiguity and sufficient starting
  balance before taking any steps or offering choices. It rechecks the
  mover's requirements and balance after any before-crossing resolution. The
  route input name defaults to `route` or can be set with `inputs: {name: route}`.
- A feature can subscribe `before: crossing`, independently of `walk`. Its
  `leaves_reach: self.field` reads the owner's reach in squares: the owner
  cannot be the mover, the origin must be at or inside reach, and the
  destination strictly outside. Optional `requires` checks the owner's fields.
  The `offer` text goes to the eligible owner. On acceptance the feature's
  `resolve` list executes with `self` as owner and `target` as mover. Decline
  records the choice and skips that list. Competing eligible offers are
  unsupported.
- `call: command_id` invokes a fixed `resolve` command with the current `self`,
  `target` and any bound item die. The callee's requirements apply, but only an
  issued root needs a grant. Calls have separate roll labels and share the
  root's draw source. Unknown, route-taking, root-only shorthand, or cyclic
  calls are rejected at load. The root is
  limited to 1,024 `resolve` steps in total, including delegation.
- `spend: self.field` with a positive integer `amount` subtracts that amount or
  rejects on insufficient balance.
- `roll: dN` with `as` (a unique label within the program) and a nonnegative
  `bonus` adds the bonus to a supplied face from `1` to `N`. The die and bonus
  can instead read `self.field` for the side count and bonus respectively.
  For the die, `roll: {weapon_or: self.field}` uses the die from the current
  equipped grant if one was bound, otherwise the named actor field. The
  defender feature in this trial doesn't select or inherit equipment.
- `if: label.total >= target.field` runs the nonempty `then` list on a tie or
  higher. These spaces are required; there is no general expression language.
  `reduce: target.field` with `amount: label.total` subtracts that total,
  stopping at zero. Both operations refer to rolls already executed in the
  command; a missing roll or field rejects the issue.

Duplicate YAML keys, anchors, tags, and aliases are not supported. This slice
does not define critical hits, turns, competing reactions, durable
prompts, or live definition edits.

## Run the demonstration

From the repository root with the [pinned Blood toolchain](../../README.md#native-blood-workspace):

```sh
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native .)
```

Expected: `ok listed=0 picked=32 executed=32 passed=32 failed=0 skipped=0 refused=0`
(the full ruleset suite, including Gatehouse and discovery).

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

## Run the discovery round trip

From the repository root, with Blood **0.0.30** on `PATH`:

```sh
blood pkg graph
blood check
blood lint
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native . -k discovery)
```

The discovery filter runs 10 native tests. To run a single probe, replace
`discovery` after `-k` with one of these quoted substrings (each selects one):

| Filter | What to observe |
| --- | --- |
| `equipment round trip` | Start with sword and 2 attacks. Greatsword Attack → Stow → Equip Flail → Flail Attack leaves Guard at 16 HP and Branna at 0 attacks. Check the intermediate states, reordered inventory and renamed definition, exact slot/instance facts, and full replay/undo/redo. |
| `unarmed trait` | From a fresh state with the sword held, deal 3 unarmed damage and spend one attack without changing the hand. |
| `renaming both command and input` | The same consumer vents Coolant from 3 to 2 and spends the crew's one use through both `vent(tank)` and `release(vessel)`. Neither name is in the consumer. |
| `original sword restored` | An old revision is rejected even with the original sword restored. |
| `unequipped and replaced source` | The old handle at the current revision is rejected with an empty hand and with a different copy of the same sword equipped. The new grant binds that exact copy. |
| `cross-actor grant` | Current foreign weapon and trait handles, extra `weapon`, missing/duplicate/wrong-name/wrong-type arguments, and unknown or ineligible entity references all fail. |
| `foreign item` | An identical foreign copy, an unknown item, and disabled Stow and Equip all fail. |
| `empty required sets` | Cost failure, prerequisite failure and an empty required candidate set remain visible as disabled grants. |
| `staged cost` | An out-of-range face fails after one draw callback; no staged spend is committed and redo remains available. |
| `invalid initial bindings` | Invalid initial equipment and attempts to bypass named arguments through the M1 target API fail. |

The test observer reads [equipment](discovery-equipment.yaml) and
[maintenance](discovery-maintenance.yaml), selects displayed references and
supplies controlled faces. The [shared consumer](discovery_consumer_tests.blood)
builds requests from only the public catalog and selections. It has no access
to fixture text, state, expected results, or game-specific command/argument names.

### Public loop and trial limits

- `game.discover(actor)` returns the actor, current revision and live grants.
  Submit `{actor, revision, grant, arguments}` via
  `game.submit_with_choices(request, draw, choose)` with the names and tagged
  values discovery describes. `game.submit(request, draw)` defaults to
  declining offers. Entity/item inputs give `Finite` labeled choices; a
  route input describes `DestinationSquares`, supplied as `.Route(squares)`.
  The submit path rechecks the current actor and exact grant source,
  prerequisites, known cost, names, types and eligible references. No draw
  or offer callback runs on an authorization or argument rejection.
  The caller can be asked for multiple die faces during resolution; an error
  aborts the root without rolling back callbacks already made.
- The trial loader supports one `main_hand`, fixed ownership with distinct
  per-game IDs, and trait or equipped grants. The #30 shorthand specifies an
  Equip, Stow, or field reduction, compiled into ordinary resolver steps.
  A shorthand reduction takes one named entity input;
  its candidates have a positive value in the reduced field. Equip takes one
  named item input of the owned copy; Stow has no inputs. `cost` is one actor
  field spend, and `requires` checks actor field minimums. Reductions can use
  a constant, die, or `weapon_die` from the declaring equipped instance.
  Ordinary targeted commands expose the entity roster in this trial. These
  are fixture conventions, not a new targeting/visibility policy or a general
  command language. Discovery checks leading unconditional spends; it doesn't
  execute a command or predict dynamic callee requirements or later costs.
- Successful issue, undo and redo advance the request revision. Endpoints and
  rejected requests do not. `Projection.equipped` gives the stable instance
  for a slot; the `Equipped` fact records its prior and next instance and
  `UsedItem` identifies the actual bound copy. For replay, load the same
  definitions and initial identities, apply each ordered batch to a detached
  initial projection, and use `fresh.inspect(projection, actor)` to derive
  the semantic catalog without issuing a revision. The tests do that from scratch
  for each prefix and rediscover after every undo/redo. They compare grants,
  sources, names, types, candidate references/labels and blocking reasons,
  ignoring order and handles.
- Handles and revisions are scoped to the in-memory game, not account
  authorization or network tokens. There is no hidden-information policy,
  persistence, new route discovery, or broader equipment system here.

See [runnable negative controls](mixed-gatehouse.md#run-the-negative-controls)
for equipment/maintenance regressions and mixed composition.

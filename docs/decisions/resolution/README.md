# What should a rules author have to write?

**Proposed authoring reference** · Recovered from [Draft 10](https://github.com/dilling/dragonblood/pull/8).
See the [living specification](../../design/README.md) for agreed architecture and open questions.

Start with [the gatehouse encounter](encounter.yaml). Branna has the `character` trait and a greatsword equipped. The engine resolves **Unarmed Attack** from the trait and **Greatsword Attack** from the item. Neither is copied into Branna's authored grants. Compare [the Pathfinder fighter](pathfinder.yaml) and [the level-five audit](level-five.md). These are proposed semantics, not running games or complete published rules.

| Open | Change to try | Expected difference |
|---|---|---|
| [Mountain pass](pass.yaml) | [Reverse the intercept order](../../design/resolution.md#worked-example-two-defenders-one-parry) and parry the first attack in both runs | The same two rolls leave the runner either safe across the pass or incapacitated at the origin. |
| [D&D spell interaction](magic.yaml) and [Pathfinder Fireball](pathfinder.yaml) | [Compare two rulesets](spells.md) | Each caster supplies a point, not a list of victims. Save outcomes and costs differ. |
| [Progression cases](progression.md) | Compare Fighter 1, 2 and 5 with an exhausted Fighter 5 | Action Surge is absent at 1, granted at 2 and still granted but disabled when spent. |
| [Gatehouse](encounter.yaml) | Remove `champion` from Branna, then unequip her sword | First lose Improved Critical and its associated movement, then lose Greatsword Attack. Unarmed Attack remains. |
| [Turn cases](turn-cases.yaml) | Follow the first two sequences side by side | The first finishes with a flail hit. In the second a reaction stops Branna before she draws it. Both undo as one Attack. |
| [Pathfinder](pathfinder.yaml) and [D&D](encounter.yaml) | Move from `[1,0]` to `[1,1]` | Same displacement. Stride can provoke; Step and ordinary D&D movement here do not. |
| [Percentile](percentile.yaml) and [live edit](edit.yaml) | Give the crew +5 on future repairs | Change a rule and initialize a field without reinterpreting any prior roll. |

## What is settled and what is proposed

The user wants a native Blood engine, a square grid, editable complete game definitions, bounded expressions without scripts, independent system tests, GM authority and command-level undo. Browser Wasm is a possible host target. D&D 2024 and Pathfinder 2e Remaster are design checks, not commitments to ship two systems now. The third game is an original control, not a request to implement another rulebook.

**Authoring decision:** features name an existing command or event with `before` or `after`. No separate timing declarations or trigger instructions in the command body. The exact modifier syntax below is proposed.

**One command catalog per game.** Being callable and being granted to an actor are independent. The GM is an actor without a board position, not a mode that bypasses rules. Any command can be granted if its required context is present. Removing a grant never deletes a definition. A command with no grants can still be called by name from another command or feature.

### Expected output of command discovery at the gatehouse

The YAML is authored input, not a dump of resolved runtime state. At game initialization resolve traits, actor-specific grants and equipped items against the active definition. Derive available commands, bound arguments and availability reasons. Do not write this projection back into the character or treat it as independent history. Recompute after relevant state changes, edits, restoration and undo. A fresh load and replay to the same state must yield the same catalog.

| Selected actor | Direct commands and caller-supplied inputs at setup |
|---|---|
| `gm` | `begin_turn(actor)`, `strength_check(subject, dc)`, `damage(target, amount)`, `rest(subject, long_rest)` |
| `guard` | `move(route)`, `unarmed_attack()`, `greatsword_attack()` from the guard's greatsword; disabled out of turn |
| `scout` | `move(route)`, `unarmed_attack()`, `test_balance()`; disabled out of turn |
| `branna` | `move(route)`, `unarmed_attack()` from `character`; `action_surge()`, `use_second_wind()` from `fighter`; `greatsword_attack()` from her greatsword |

Carrying a flail does not expose Flail Attack. Equipping it instead of the greatsword replaces only the weapon grant. Spending the action can **disable** both attacks without **removing** either grant. Follow delegated prerequisites during discovery when statically bound: both attack commands call `attack`, and neither grants a free second action. `attack` and `strike` themselves have no direct grant.

Never combine catalogs. Even a GM playing the guard cannot issue `damage` as the guard. Branna cannot override the bound weapon, submit `count: 99`, or invoke `strike` by guessing its name. The plate has a feature but no direct grants. Neither `ability_check` nor `strike` appears in any starting catalog. Adding `ability_check` to `gm.grants` would expose its three inputs without touching its definition.

When `gm` requests a Strength check, `strength_check` calls `ability_check`. The GM remains the actor. Branna is the subject and owns Tactical Mind, so the prompt is addressed to `branna`. The feature can improve the provisional total **before the caller receives it**. The die stays unchanged. Only the caller records success or failure.

## Reading and editing format 1

[One expression language](../../design/expressions.md#one-expression-language)
applies to every expression position below. Only bindings and expected result
types vary; `has` always tests presence and rounding is always explicit.

* Each definition has a stable `id`; keyed declarations use lower snake case. Maps name things, lists order operations. Reject duplicate keys, unknown keys, tags that construct objects, anchors, aliases and merge keys. Use the YAML 1.2 JSON-compatible scalar subset plus plain strings. No implicit file loading, interpolation, callbacks or execution of host code.
* `fields` declares game-specific entity properties. Only present fields exist. `integer` is signed 32-bit, `counter` additionally forbids negatives. Other types here: boolean, entity reference, tags (set of strings), path (nonempty list of destination cells excluding start), cell (pair of integers), dice (`dN` or `MdN`). `position`, `grants`, `features` and `equipped` describe generic bindings. `turn` in these fixtures is an optional game-defined entity reference, not an engine scheduler. `derived` fields are read-only, evaluated against their owner; reject dependency cycles. No default zero for a missing field. Validate required bindings for each granted command/feature; reject incompatible supplied entities before execution. A tank is not a valid strength-check subject.
* Names in declaration, reference and label positions are literal. Conditions, right-hand `value`, `values`, `with`, `bonuses`, `amount`, `copies`, `keep`, `repeat`, `up_to`, and derived formulas are expressions. `roll` accepts a dice literal, a dice-valued expression or a named roll. YAML quotation protects punctuation; it doesn't change expression meaning. Use single quotes **inside** an expression for a string literal. No `{{…}}`, `attr:` paths, or nested arithmetic objects.
* Expressions read typed bindings by name and dotted field, with parentheses, arithmetic, comparisons, `in`, short-circuit `not/and/or`, lazy `if`, `floor`, `min`, `max`, `length`, `has`, `adjacent`, `distance`. Usual arithmetic before comparisons before boolean operators; division is exact until rounded, no implicit narrowing. Reject unknown names, shadowing in one scope, invalid types, overflow and division by zero. No random draws, assignments, user functions, arbitrary iteration or network access in expressions.
* `example` seeds one game; it is not reapplied on edits. Persist the entire authored definition and its immutable identity, format semantics, starting state and later revisions. Edits use the same validation for people and agents. Example patch paths are JSON Pointers into the **specified revision**, with zero-based list indexes. `replace` requires an existing target; `add` requires an absent key. Permit complete document replacement too. Preserve unrelated text/comments for targeted edits; do not make a formatter rewrite a whole game for a one-line change.

### Reusable rolls

`rolls` defines plans, not commands. Bind `with` against typed `inputs` in a fresh scope. `dice` is a literal or dice field. Evaluate copies, selection and named bonuses before the first draw. Caller bonuses extend the plan; reject duplicate source names, mismatched inputs or ambiguous names. A plan cannot spend, prompt, call commands or draw other rolls. Literal `roll: d10` remains valid. Game-specific rules interpret results; there is no engine critical-hit flag.

`choose` from a list of bound roll results offers complete alternatives by stable draw ID, even on a tie. Persist both sets and the chosen ID. A resumed choice must not redraw; an invalid ID leaves it pending. `copies` groups dice within **one** roll; it never creates alternatives. See the [roll comparison](level-five.md#why-bring-back-named-rolls).

**Replacing a die is different from choosing a roll.** Before selection or bonuses, emit `dice_rolled` with `roller` (defaults to current actor), roll ID and ordered dice `{id, sides, face}`. `after: dice_rolled` sees these immutable facts **before** the roll returns. A GM-requested check explicitly sets `roller: subject`. A feature never needs to impersonate the GM.

`reroll: die` accepts only a die chosen from that pending draw. Draw the same die size once and record `die_replaced` with original ID, new ID and face. Never edit the original fact or recursively emit another `dice_rolled` for this replacement. Use the new face even when worse, recompute selection across the effective faces, then add bonuses once. Reject a foreign or stale selection before spending. Persist the choice, payment and replacement together before any later prompt; never redraw on recovery. Draft limit: one replacement per draw. A second competing replacement requires a precedence rule, not silent ID ordering.

`walk: prompt` requests an optional route from the current actor instead of reading a path argument. `up_to` bounds crossings, not feet. Decline means zero movement. Reject invalid answers without charging or advancing. All normal crossing rules still fire. `attach` creates an independent effect instance with a stable ID, feature, owner and source; replay restores that exact instance. Item `.definition` reads the shared definition ID, not the instance ID.

### Multiple targets and persistent effects

[Spell cases and proposed contracts](spells.md) introduce bounded `for_each` with optional `collect`, validated entity lists, and named effect slots with captured values. These extend the existing command and effect model. There is no engine `spell` type, casting phase, spellbook or spell-level table. The courtyard and gatehouse are independent examples: a command in one file cannot silently subscribe to an event in another.

## Boundary to the host

**Proposed boundary: the host decides who can speak for an actor; the engine decides what that actor can do.** Player accounts, sessions, agents and access lists are not part of a game definition, snapshot or replay. No player service is needed to run these fixtures.

For example, Sam and Lee can share Branna. Jo and Kim can both act as `gm` or as any character. These are many-to-many permissions in the host, not four extra actors. A GM answering Tactical Mind acts as `branna`, not `gm`. Changing who plays Branna does not change her grants, replenish her action or create another prompt.

Names below describe behavior, not a Blood ABI. The trusted host checks current permissions before each catalog read, issue and answer, and separately authorizes edits, cancellation and history operations. It supplies durable storage, randomness and transport. Never accept a client-selected actor ID as proof of permission. A model has no extra authority.

| Request | Result |
|---|---|
| `validate(definition, state)` | Typed catalog or diagnostics containing file, pointer, offending reference, expected type and reason. No mutation. |
| `catalog(actor, revision)` | Only that actor's grants: command ID, label (default ID), grant ID, source, unbound input schema, known disabled reasons and remaining constraints. |
| `issue(request_id, expected_revision, actor, grant_id, inputs)` | Rejection, completed command receipt, or durable prompt. Recheck actor, grants, types, predicates and costs. |
| `answer(request_id, expected_revision, responding_actor, prompt_id, choice)` | Require the prompt's designated actor, current prompt and a valid choice. Consume once or reject without advancing. |
| `activate(request_id, expected_revision, changes, initialize)` | Validate definition and migrated state together. Commit both as one command or neither. |
| `undo / redo(request_id, expected_revision)` | Move the active history to a complete command boundary. Return a new revision even if the restored state was seen before. |

One decision produces one durable prompt `{prompt_id, actor, choices, revision}`, regardless of how many people receive it. Accept the first valid answer atomically. A different request against a consumed prompt is stale; retrying the winning request returns its receipt. If nobody is available, keep the prompt pending until answered or cancelled. Host reassignment does not invalidate a prompt; undo never restores revoked access. The host can correlate request IDs with people for audit without feeding identities into rules.

### Traits and inventory

```yaml
traits: [character, human, fighter, champion, soldier]
fighter_level: 5
inventory: [greatsword, flail]
equipped: {main_hand: greatsword}
```

**Traits compose, they don't inherit.** Each entry references the current game's `traits` catalog. No parent chain, field overrides, special engine code or implied traits: `champion` does not silently add `fighter`. The listed order has no effect. Item and movement `tags` remain labels with no automatic grants.

**The ruleset decides progression.** A trait's `requires` validates a chosen trait. Its `grants` and `features` always apply. Each optional `provides` entry adds grants and features if its `when` expression is true; apply **all** matches, not just the last. `self.traits` is the explicit set of selected IDs, empty if omitted. `fighter_level`, `level` and `repair` are ordinary fields, not reserved names. See the [contract and boundary examples](progression.md).

Reject unknown or repeated trait IDs. Identical feature references and identical command grants from multiple traits or the actor apply once; retain every contributing source for explanation. Removing one source does not remove the capability until the last source is gone. Reject conflicting bindings for the same actor command rather than using list order. Independently attached effects and grants bound to different item instances remain distinct.

**A name in `inventory` is a definition reference, not a new name for a copy.** Each occurrence gives this owner one copy. `equipped` selects from that inventory; it never creates a second copy. Reject unknown definitions, missing inventory entries and assignments exceeding the available copies. Identical copies need no names: with `[dagger, dagger]` and `main_hand: dagger`, bind the first available copy in declaration order at initialization. For multiple slots, process slot IDs in sorted order. This shorthand is for interchangeable starting copies only.

The engine assigns stable instance IDs once and records the starting bindings. Runtime prompts, transfers, grants and effects refer to those IDs; never rematch by index, name or current list order on replay or rule edits. Changing the shared greatsword to `2d8` changes future rolls for both owners, not ownership, equipment or past facts. Separate instance state is still possible. Authoring a particular pre-enchanted copy among identical starting items is not defined by this shorthand.

### Grants and delegation

* `item?` means an optional typed item input. Omission is distinct from a missing required input. `has(weapon)` tests presence; absent optional values cannot be dereferenced. In the D&D example Unarmed Attack delegates without a weapon even while armed, while each weapon command passes its own bound instance. No synthetic item, inferred weapon, or automatic fallback.
* `grants: [move]` is shorthand for a list containing `{command: move}`. A grant may bind declared inputs via `with`. Resolve those expressions against the granting actor (`self`) and granting object (`source`), not caller data. The catalog omits bound inputs. Reject unknown, extra, missing or rebound inputs, and grants that lack required actor fields or item properties.
* A grant is identified by actor, command ID and, for equipment, the instance ID. Reject duplicate declarations on a single source. Record the contributing traits or actor on each intrinsic grant. A slot lookup returns an instance, not a string. Weapon attacks validate the initiating weapon at entry and each strike validates the current weapon. Stowing invalidates the old grant for future requests, not the ongoing Attack.
* `call` references a fixed command ID, never user-selected code. It does **not** require a second grant. It **does** enforce the callee's schema, `requires`, triggers and costs. A caller passes only the explicit `with` arguments. Normal calls retain the actor. A call from a feature uses its owner as actor: the guard strikes with its own weapon using its own proficiency, not Branna's. The originating actor, grant and root command remain in the audit trail. Returning restores the caller's context.
* Validation rejects recursive command calls, unknown IDs and incompatible bindings before activation. A missing grant denies a direct request before any roll or spending. A failed nested precondition aborts the staged root, except for explicit normal stops. Neither command names nor source labels confer authority.

### A command inside a command

`call: strike` delegates ruleset behavior even when the actor has no Strike grant. `offer: move` instead asks whether the actor wants to exercise an **existing grant**. The distinction prevents Attack from conferring free movement or a new power. An offer names one fixed command; never accept an arbitrary command tree from a client. Resolve current eligible grants from the staged state, skip if none, and present source selection only if ambiguous. One bounded offer accepts one invocation or decline. Revalidate submissions, including movement budget and route, before continuing. Invalid answers leave the same prompt open. Include offers in cycle and operation-limit checks.

In [Attack](encounter.yaml), the first strike spends one available action. After it, the actor may stow the first weapon. Before the next target is chosen, offer ordinary Move. Apply all crossings and reactions, then recompute eligibility. No living attacker or reachable target ends the repeat normally. `while` on a repeat is checked before each iteration. `choose` from inventory returns owned instance references, not template names. `unequip` empties the specified slot without removing ownership; `equip` requires a still-owned, unequipped item and an empty slot. Record each equipment change and immediately recompute grants. Never silently draw the original weapon again.

This is one **issued** command. Stopping at a choice preserves completed steps, including stowing. A suspended prompt is not an invitation to send an unrelated root command. Reloading restores the current actor, equipment, remaining choices and prior draws. Undo restores the entire pre-Attack state, including the guard's reaction. The host may cancel a suspended root as a recovery operation, not as a normal player choice to erase a bad roll.

## Resolution contract

1. **Bind.** Resolve the selected grant or a definition-authored call as above. Create a fresh scope. `item` is an instance reference. `has(path)` tests presence without reading a missing field; `and` short-circuits, so the plate and GM never need HP or reach.
2. **Sequence.** Read working state, including earlier writes. `let` and `as` bind immutable locals. `repeat` fixes a bounded count on entry and binds zero-based `index`. `choose` filters candidates against current state each iteration, prompts the current actor and binds the selection locally. `allow_stop` exits on stop or no candidates. Use the same first-choice filter in discovery and execution when evaluable before any writes or draws. Disable Attack if there are no legal targets. Stopping before the first selection spends nothing; stopping after one strike does not refund it. `spend` checks a positive amount and sufficient balance; `set` checks type and bounds. Both produce concrete change facts. `record` emits a named fact, not an implicit state mutation.
3. **Roll.** Evaluate the plan once. After any die replacement, sum all effective dice unless `keep` selects the highest/lowest single die (first on ties). `copies` defaults to one. `face` is defined only for a single selected die. Add named bonuses once. Persist plan, faces, selection, contributions with source IDs and total. Never ask the agent to calculate an authoritative result. Human roll confirmation can pause before drawing; a reroll is a new draw, not a replay.
4. **Trigger.** A target must resolve unambiguously to a command or event. Reject missing targets, wrong-phase references and incompatible fields. Before a command, bind validated inputs and command-defined `defaults` as `args`; callers cannot supply defaults. Apply before-features, then execute with the effective arguments. Evaluate the optional `result` map from locals, run after-features and return the adjusted result via `as`. After-command is not after-commit. Before an event, `event` is a proposal; after application it is a read-only fact. Consequences produce new facts, never rewrite old ones. Replay runs no triggers.
5. **Resolve participants.** See the phase and modifier rules below. Nested commands and events finish their own triggers before the enclosing sequence advances.
6. **Traverse.** A host may suggest a route; the engine checks contiguous grid crossings and resolves them in order, independent of animation. For these clear-board examples adjacency is eight neighbors and distance is maximum coordinate difference in cells. Routes tested are orthogonal, one cell per crossing. For each crossing `walk` proposes `entity_moved` with `mover`, `origin`, `destination` and command-defined `tags`. A `once_per_walk` offer is consumed on presentation, including decline, per feature instance. Recheck origin, `while` and cost after before-effects. If no longer legal, stop without charging for the unmade crossing or firing after-effects. Otherwise charge and apply displacement together, then resolve after-effects. Recheck before advancing. Previously completed crossings and resolved consequences stand on a normal stop. Step's protection is a tag interpreted by the rule, not a switch in the grid engine.
7. **Bound and explain.** Require finite host limits for input size, path length, repeats, dice, nesting, total operations and prompts per root, retained across resumes. Reject over-limit plans or abort invalid resolutions without publishing partial authoritative state. Diagnostics include command, operation path and source. Trace each predicate, selected grant, contribution and parent operation. A trace explains an outcome; it is not needed to recreate it.

### Feature scope and modifiers

Match active features across entities at the start of each phase. `self` in a feature is its owner. `command.actor` identifies the actor of the command being observed. An effect instance's own `source` is separate. `expires` removes only that instance after the matching phase and records removal. New instances cannot join a phase in progress.

`consume: true` removes the participating effect instance after its contribution is accepted, before nested resolution can reuse it. A declined or ineligible feature is not consumed. An independently matching expiry removes an unused instance without applying it. Remove at most once per instance, restore on root rollback or undo. Two Sap instances both apply to the same next attack, enable one disadvantage flag and are both consumed. Other actors' attacks and ability checks consume neither.

Evaluate `when` against phase-entry values and working state. `optional` prompts the feature owner before executing; decline has no cost. Within a feature, later operations see its own adjustments: Tactical Mind tests the **updated** total, not the original or a twice-added bonus.

Only command defaults before execution and numeric result fields after execution are adjustable here. `add` sums numeric adjustments, `at_least` raises to the highest floor, `at_most` lowers to the lowest ceiling, `enable` sets a boolean true. Record each source. Event fields in these examples are read-only; `set: event.mover.immobilized` writes state on the referenced entity, not the event. Process independent features in stable owner/feature/instance order. Reject mixed operations on one field or competing outcome-dependent choices rather than deciding game precedence by ID. Tactical Mind assumes one total adjustment; general ordering remains open.

### History and interruptions

Proposed first boundary: serialize root commands per game. Persist a suspended command's working changes, draws, prompt, definition version and continuation before exposing the prompt. Only its valid answer or authorized cancellation can advance it; unrelated commands, edits and undo return `busy`, not an implicit queue. Cancellation discards staged changes, retaining an audit record. This simplifies recovery but blocks independent GM checks during a pending decision. GM checks otherwise ignore turn order.

Append a complete root command's ordered facts durably before publishing the resulting state. Nested calls, reactions and answers belong to that root. On failure never acknowledge or expose a partial commit. Retry by request ID returns the recorded outcome; conflicting reuse fails. On uncertain writes recover by ID before retrying. Reject stale revisions even after undo. Recovery either restores the pending prompt without redrawing or restores the complete committed outcome.

Undo **one issued command**, never one event or one crossing. Restore the nearest compatible ancestor snapshot plus recorded facts through the target command. Include definitions, effects, positions, balances and outcomes. Snapshots are optional accelerators; discard incompatible snapshots. Redo follows the recorded continuation without evaluating current rules or drawing dice. A new successful command after undo clears normal redo; preserve abandoned records for audit. No branch UI or arbitrary mid-command rewind proposed. History navigation does not itself become the next gameplay command to undo.

Edit activation records the complete resulting definition and concrete migration facts, not just a mutable filename. Reject broken references, invalid existing values or unaccounted incompatible fields; never silently coerce or discard data. The example `initialize` adds previously absent values only. Destructive migrations require an explicit replacement state reviewed with the definition; no migration scripts. Rule changes affect subsequent resolutions only.

## Review cases — expected, not observed runtime results

| Input | Observable result |
|---|---|
| GM check, Branna, DC 15, d20 = 8 | Total 12. An answer as `gm` fails without consuming Branna's prompt. Decline → 12, three uses. Accept +2 → 14, three uses. Accept +3 → 15, two uses. A natural 11 needs no prompt. Reload mid-prompt must not redraw. |
| Shared Branna: two answers with distinct request IDs to the same Tactical Mind prompt | Exactly one decision, at most one extra die and one expenditure. The other answer is stale. Test with actor IDs alone. |
| Host integration: two GMs, then revoke one while a prompt is pending | Either can initially act as `gm` or `branna`; host blocks the revoked person's next request. The other may answer as `branna` without reissuing the check. No rules edit or replay needed. |
| Attack guard then scout; decline optional features; faces 19 and 6; damage dice 1,2,3,4 then 3,3 | One action spent. Guard loses 14 (four dice +4), scout loses 10 (13 hits). Undo restores both and the action. Without Champion the 19 hits but only two damage dice roll. Direct `strike` rejected. |
| GM begins scout turn, scout tests balance, GM begins Branna turn | Advantage and disadvantage cancel to one die, +1. Only `venom_1` expires; on scout's next turn take higher of two +1. Undoing the triggering turn command restores the instance. |
| PF runner or Branna `[1,0] → [1,1] → [2,1] → [3,1]` | PF Stride offers on first exit only, costs one action. Step accepts only the first crossing as its own route, no offer. D&D offers on second exit only. Accept with guard face 15 (+4) and damage dice 3,4 (+2): Branna loses 9 HP, guard spends a reaction but no action. Plate stops the third crossing; movement left 20. Undo Move restores HP, 30 movement, starting position, reaction and mobility together. |
| Jo switches from GM to guard and reuses the GM damage grant | Rejected, no facts. A successful guard strike may still call the identical damage definition. A stale grant after unequipping also fails. |
| Station, face 65, then edit, then 65 again | First attempt fails, pressure 3. Second succeeds, pressure 0. Undo twice restores pre-edit definition and removes `leaks`. Redo repeats the same outcomes. Invalid field reference or stale patch changes nothing. |
| Crash after append but before acknowledgement | Restart plus identical request produces one receipt and one expenditure. Full replay and snapshot-assisted replay agree on active state and definition. |

Verification target: same fixtures, injected draws and choices yield the same ordered facts and final state natively and in browser Wasm. The engine suite owns generic invariants and the station control. System suites own mechanics. Changing a rule must not require recompiling Blood.

## Limits and questions for review

* Both examples resolve a movement-triggered strike. Both assume visible enemies, ordinary voluntary land movement, clear terrain and one-cell reach. PF Step also excludes difficult terrain; neither fixture covers forced movement, non-displacing move actions, terrain prices or diagonal distance rules. [PF Step](https://2e.aonprd.com/Actions.aspx?ID=2304), [Stride](https://2e.aonprd.com/Actions.aspx?ID=2305), [timing](https://2e.aonprd.com/Rules.aspx?ID=2355), [Reactive Strike](https://2e.aonprd.com/Actions.aspx?ID=2256), [D&D Opportunity Attacks](https://www.dndbeyond.com/sources/dnd/br-2024/playing-the-game#OpportunityAttacks). PF's square-exit trigger is modeled at the before boundary here, not a claim of identical timing text.
* The fighter fixtures cover selected progression rules through level five, not complete character creation. [The coverage audit](level-five.md) distinguishes demonstrated sequences from unsupported combinations such as starting unarmed and drawing for the first attack.
* How should several actors order simultaneous reactions? Draft assumes compatible instances follow the active definition. Inline definitions and editing an individual instance into a distinct definition still need authoring examples.
* Triggers now depend on command and event names. Renaming or inlining `ability_check` must flag affected features at validation. Which proposed event fields, if any, should rules be able to adjust or prevent before application?

See [evidence and comparison](evidence.md) for what changed from the Rust project.

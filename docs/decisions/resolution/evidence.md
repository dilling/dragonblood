# Why these examples differ from ChatDND

[Draft design](README.md) · Historical sources reviewed 2026-12-31, not accepted requirements. No vault files copied or modified.

## Prior art

Old checkout: [`dilling/chatdnd` at 463445c](https://github.com/dilling/chatdnd/tree/463445c) (2026-07-23). Static inspection, not a runtime audit. [Branna](https://github.com/dilling/chatdnd/blob/463445c/docs/example-level-5-fighter.md) and the [April gap analysis](https://github.com/dilling/chatdnd/blob/463445c/docs/level-5-fighter-engine-gap-analysis.md) describe a richer fighter than `assets/characters/fighter.yaml`. Later code already had roll interrupts and natural-die handling; the April gaps are not all current.

| Historical observation | Draft response and cost |
|---|---|
| `assets/character_templates/base_character.yaml` + `assets/characters/{fighter,rogue,orc1}.yaml`: derived stats, overrides, reset rules, health maximum represented twice. | Declare field types once; keep values separate from formulas. No implicit template merging. Reusable inheritance and bounded maximums remain unproven. |
| `docs/level-5-fighter-engine-gap-analysis.md:221–259` distinguishes character build choices from effective state and asks for acquisition provenance. | [Conditional trait contributions](progression.md) explain automatic gains separately from explicitly selected traits. The game defines thresholds, not the engine. This does not validate a complete build. |
| The same base template supplies `endTurn` and `battlemapMoveStep` without equipment. The inspected YAML didn't define Unarmed Attack. | Keep intrinsic commands through the `character` trait. Compose additional traits rather than overriding one base sheet. Inventory uses item definitions directly; instance IDs belong to resolved state. |
| `items.yml`, `modifiers.yml`: equipment grants a labeled move; proficiency independently adds a bonus. `packages/chatdnd_engine/src/command_runtime.rs` generates item commands and emits modifier changes on equip. | Preserve composition through a source grant and `before: strike`. Derive grants from current equipment even at load. Slots, inventory transactions and unequip costs are not demonstrated. |
| `commands.yml`: each `attack` spends an action. `rolls.yml` and `rules.yaml` coordinate critical labels and repeated dice. | Spend once on the first target selected. Attack and the guard's reaction both call `strike`; neither actor is granted it directly. Explicit faces and copies keep bonuses out of doubled dice. |
| `command_runtime.rs:983–1046,1804–1855,8029–8063` separates the role catalog from shared command lookup and tests rules on delegated attacks. | Keep that distinction. A fixed call needs no separate grant but still obeys the callee's rules. Bind the granting item rather than trusting the caller to supply weapon data. The earlier draft's separate command classes would have made `damage` unnecessarily hard to reuse. |
| `character.rs`, `features.rs`, `command_runtime.rs`: attribute/move effects, roll effects, modifier cleanup, resource resets and global rules follow different paths. `GlobalRuleTrigger` names `RollResolved`. | Features attach directly before or after commands and events. Expiry uses the same triggers per instance. Not every historical effect is supported by these examples. |
| `assets/game_master.yaml` and `rules.yaml`: GM has its own moves; turn guard depends on nonempty actor ID. `apps/chatdnd_server/src/main.rs:670–693,1012` distinguishes session identity from role target; `interrupt.rs:47–73` names a character responder. | Keep people in the host. Distinguish originating actor, subject and responding actor in the engine. Explicit choices generalize rolls. Rejecting unrelated commands while paused differs from queuing them. |
| `packages/chatdnd_battlemap/src/lib.rs:672,781`, `apps/chatdnd_web/src/lib.rs:761`, `command_runtime.rs:2253,5116`: animation emits commands for individual crossings; event has more data than the rule context. | One issued command, route resolved by engine with origin/destination exposed per crossing. No client timing dependency. Less undo granularity by design. |
| `game_engine.rs:320–342` applies success events before pushing an in-memory command record; `projection.rs` can replay facts. | Keep projection; require durable append before publication. Distinguish failed attempts and prompts from committed gameplay. |

## Capability audit

2027-01-01 · Static comparison of [ChatDND engine at 463445c](https://github.com/dilling/chatdnd/tree/463445c/packages/chatdnd_engine/src)
with [Dragonblood engine at b6dd34e](https://github.com/dilling/dragonblood/tree/b6dd34e/packages/engine)
and the [living design](../../design/README.md). The [accepted native evidence](https://github.com/dilling/dragonblood/issues/10#issuecomment-8273474021)
applies to the reduced encounter, not every example. Neither suite was rerun for
this comparison. The two agent consumers below illustrate why engine results
matter; this is not a parity audit of the old web app, server or agent stack.

### Where the design needs more precision

| Old source and observed behavior | What a superficially equivalent implementation could miss |
|---|---|
| [Catalog](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/command_runtime.rs#L983-L1045) returned argument specs. The [agent adapter](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_agent/src/command_schema.rs#L37-L127) separately extracted character, inventory, equipped item and slot IDs. | **Input discovery.** `item` alone doesn't tell a caller how to select an owned copy. The old ID lists weren't proofs of legal targets either. Distinguish known references, filtered candidates and final validation. [Proposed contract](../../design/commands.md#can-a-caller-use-what-it-discovers). |
| [Traces](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/trace.rs#L8-L100) linked parent calls, triggering events, costs, rule results and die contributions. A [summary consumer](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_agent/src/summarize_llm.rs#L138-L161) used authored summaries or root arguments. | **Explanation.** Replay can produce correct HP yet fail to explain which invocation, source and modifier caused a change. The design distinguishes facts from traces but does not yet define what an ordinary player versus a GM can inspect. A full trace is not a safe default player response. |
| [Inventory operations](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/character.rs#L782-L862) handled quantity and slot capacity. [Shield, potion and sword](https://github.com/dilling/chatdnd/blob/463445c/items.yml#L1-L79) respectively changed a stat, consumed an item and granted a move. | **Independent lifetimes.** Equipping is not synonymous with adding an attack. A passive bonus needs source-specific removal. A consumable may grant use **without** equipment. Quantity, last-copy removal and limited slots are not specified by the current single-hand example. |
| [Parent and child labels](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/command_runtime.rs#L6954-L7068) have explicit propagation tests. [Rules](https://github.com/dilling/chatdnd/blob/463445c/rules.yaml) include global assertions and roll-dependent labels. | **Context and policy.** Invocation labels follow direct calls, not handlers. Arguments remain explicit. No general scope for game-wide assertions has been settled. |
| [Combat start](https://github.com/dilling/chatdnd/blob/463445c/commands.yml#L1-L37) collected participant rolls and sorted with tie-breakers. [Projection](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/projection.rs#L101-L111) tracked the turn; [resources](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/character.rs#L897-L948) supported bounds and resets. | **Time and membership.** Calling `begin_turn` manually doesn't define who acts next. Insertion, removal of the current actor, tied order, round wrap and exactly-once expiry need worked examples. Preserve the questions, not the old game's fixed combat model. |
| [Domain](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/domain.rs#L7-L68) represented scenes, signed positions, sides and statuses. [Health projection](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/projection.rs#L70-L99) could change status on healing. | **Location and lifecycle.** Two occupants at the same coordinates on different maps must not interact by accident. Death, unconsciousness and recovery aren't interchangeable with `hp == 0`. If supported, make consequences explicit in game rules and recorded facts, not implicit in a field named `health`. Multiple scenes remain an open product choice. |

### Already designed does not mean implemented

| Boundary | Observed Blood behavior at the audited revision | Design direction or deliberate change |
|---|---|---|
| [Definitions](https://github.com/dilling/dragonblood/blob/b6dd34e/packages/engine/load.blood#L42-L128) | Specific die and bonus forms, a `roll.total >= target.field` comparison and field minimums. | [Expressions](../../design/expressions.md) replace the old mix of templates, [numeric objects](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/command_runtime.rs#L97-L161) and expression strings. Signed values, derived dependencies and general predicates are not demonstrated by the loader. |
| [Invocation](https://github.com/dilling/dragonblood/blob/b6dd34e/packages/engine/game.blood#L132-L185) | Target-based calls reuse actor and target. Direct names are checked against fixed grants. Route issuance is separate. | [Source-bound grants and named inputs](../../design/commands.md) are proposed. Preserve [revision checks](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/game_engine.rs#L250-L275) without requiring callers to encode all values as strings or duplicate the rules. |
| [Movement](https://github.com/dilling/dragonblood/blob/b6dd34e/packages/engine/grid.blood#L50-L112) | A transferable exit feature and synchronous callback. Multiple eligible offers are explicitly rejected. | [Reactions](../../design/triggers-and-reactions.md) extend beyond crossing. A real pause must allow an answer to change subsequent work. Old [interruptible execution](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/game_engine.rs#L442-L605) had responder checks but computed resolution before presenting roll requests. Do not confuse delayed reveal with branching execution. |
| [History](https://github.com/dilling/dragonblood/blob/b6dd34e/packages/engine/history.blood#L1-L144) | Ordered per-root batches, fresh projection and in-memory undo/redo. Only field changes and crossings mutate the projection. Calls, choices and rolls remain observations. | Retain this proof as new state kinds arrive. [Recovery](../../design/state-and-history.md) across process loss, pending input and [definition edits](../../design/definition-editing.md) is broader. Old [event replay](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/projection.rs#L8-L31) alone doesn't establish those properties either. |

### What survives the restart

[User direction](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273653605):
account for significant old behavior when designing its counterpart. These are
design dispositions, **not implementation status**. Preserve the useful outcome
even when replacing its mechanism. An open question is not a decision to drop
the capability. Keep the sources above and amend the corresponding topic when
an answer changes; do not create a parallel delivery plan here.

| Capability | Disposition and test of intent |
|---|---|
| Role-specific tools, argument validation, stale requests | **Preserve** actor-scoped discovery and revalidation; **replace** adapter-side inference with [public input discovery](../../design/commands.md#discovery-round-trip). A consumer can select an owned copy without reading the sheet. |
| Attack wrappers, movement actions and item-bound moves | **Preserve** delegation and source attribution; **replace** parallel internal definitions with [one catalog](../../design/commands.md). Another owner's identical weapon grants no authority. |
| Conditional grants, formulas and resource refresh | **Replace** implicit template merging and special reset paths with [traits](../../design/entities-and-traits.md), derived values and explicit rule effects. A higher cap alone does not refill a balance. General overflow policy remains **open**. |
| Inventory quantity, consumable use, slots and passive bonuses | **Preserve** ownership distinct from equipment. Stack identity, consumption and overlapping bonuses remain **open**; see [item lifetimes](../../design/items-and-equipment.md#beyond-a-weapon-swap). |
| Turn order, participant changes, combat start/stop, status and recovery | **Exclude** fixed combat, side and health conventions from the generic core, not from games. Lifecycle and ordering examples remain **open**; see [ruleset boundaries](../../design/rulesets.md#lifecycle-questions). |
| Scene membership, signed coordinates and map transitions | **Open** beyond the square grid. Compare same coordinates on different maps before assuming one global position space. |
| Command labels, delegated policy and global assertions | **Preserve** enforcement on delegated work. [Direct calls inherit labels](../../design/commands.md#label-propagation); [handlers do not](../../design/triggers-and-reactions.md#observing-a-command-is-not-calling-it). [Test a nested exception](../../design/rulesets.md#lifecycle-questions). |
| Roll labels, source bonuses, interrupts and modifier cleanup | **Replace** precomputed reveal with [resumable decisions](../../design/state-and-history.md) where an answer changes subsequent execution. Preserve roll attribution and [independent effect lifetimes](../../design/effects-and-modifiers.md). |
| Summaries, errors, event origins and rule explanations | **Preserve** the ability to explain results separately from replay. Trace retention and audience filtering remain **open**; see [explanation boundaries](../../design/events.md#explaining-an-outcome). |
| Projected state, revisions and history | **Preserve** replay and freshness checks. **Exclude** silent acceptance of incompatible facts; [recovery](../../design/state-and-history.md) must not invent a state. Storage and encoding remain **open**. |

### Where attack costs belong

The user suggested looking at the shared invocation in the attack tree.
[Gatehouse](encounter.yaml) has three named attacks delegating to `attack`,
which selects the target and pays before `strike`. In [Pathfinder](pathfinder.yaml),
both a one-action Strike and Vicious Swing reach `strike` but the latter also
spends a flourish and advances the penalty twice. [Fireball](magic.yaml)
checks three balances and selects a slot according to an argument. Thus a
shared descendant does not identify either an eligible grant or which debits
are interchangeable. The [earlier proposal](https://github.com/dilling/dragonblood/blob/bb3e496/docs/design/commands.md#paying-for-the-same-attack-in-different-circumstances)
called the circumstance `payment`. That conflated why an attack happens with
what it consumes. The [revised design](../../design/commands.md#invocation-context-and-costs)
keeps the shared command as the decision point but lets several rules interpret
the same circumstance independently, even if nothing is spent. This
extends the offer design, not the current native trial.

### Agent tool selection

At Rust `463445c`, the [engine](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/command_runtime.rs#L983-L1040)
returned role-specific command names and named argument specs. The
[tool builder](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_agent/src/command_schema.rs#L210-L237)
generated a tool per command plus `unsupported`. The [parameter schemas](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_agent/src/command_schema.rs#L322-L427)
required the declared keys and rejected extras. Character enums used
[all character IDs](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_agent/src/command_schema.rs#L73-L106);
some empty or unavailable lists fell back to nonempty strings. The actual
[LLM adapter](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_agent/src/interpret_llm.rs#L211-L255)
requested strict tools and validated returned arguments against the chosen
schema. Static source inspection, not a provider guarantee.

The [proposed successor](../../design/commands.md#named-arguments-for-people-and-agents)
preserves pre-selection constraints without conflating a meaningful but
blocked request with a nonsensical reference. A broad entity enum and an
executable-only enum each lose information needed by a player-facing agent.

### Schema comparison

The [Rust resource records](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/character.rs#L334-L351)
combine balances with game policy such as defaults and reset behavior. The
[field proposal](../../design/entities-and-traits.md#field-types-and-command-inputs)
separates the stored type from those policies. Compare [Triage](triage.yaml)
and [Station](percentile.yaml): a missing balance on the actor may break a
grant while a missing field on a candidate can be an expected exclusion.
The original Station predicate read pressure without guarding heterogeneous
candidates. Requiring an explicit guard preserves the distinction between
an absent field and an empty tank. Typed grant arguments also let the same
command take different values without adding stored fields to actors.

### Expression compatibility

Static inspection, 2027-01-01. In the old [Rust evaluator](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/expression.rs#L548-L667),
`and`/`or` and `if` evaluate only needed operands. Preserve that property.
Two other behaviors are superseded by the [agreed expression
contract](../../design/expressions.md#one-expression-language):

* `has(x)` tested a resolved number against zero. A port of a test for remaining
  uses should compare the count with zero, not ask whether the field exists.
  Otherwise an exhausted actor could look eligible. Conversely a zero-HP
  patient must still have an HP field.
* Division used `div_euclid` immediately. For a positive divisor, preserve an
  intentional old integer quotient with explicit `floor`. Compare `2 < 5 / 2`
  with `2 < floor(5 / 2)` before translating a threshold. Negative divisors
  need separate review: Euclidean division is not always floor division.

The [native loader at b6dd34e](https://github.com/dilling/dragonblood/blob/b6dd34e/packages/engine/load.blood#L58-L118)
accepts a reduced comparison and field minimums, not this expression language.
The [triage example](triage.yaml) describes design intent, not a working native
fixture or an expansion of the [discovery trial](https://github.com/dilling/dragonblood/issues/29).

### Tests that distinguish designs

These are probes, not a proposed release checklist. A negative result identifies
an assumption to examine; it does not automatically justify porting an old feature.

* **Shield and potion:** remove one of two independent +2 sources. Only its bonus
  disappears. Drink the last carried potion. Its use disappears, but the shared
  item definition remains. Undo restores the same source and balance exactly once.
* **Two identical strikes:** make two calls with the same actor and target, but
  different bonuses. Can an explanation attribute each result to its own source
  without rerunning the rules or exposing another actor's private choices?
* **Interrupt before a draw:** decline an offered strike. No attack die should
  have been consumed or exposed. Accept on a fresh run, pause before a later
  choice, and verify that recovery repeats neither payment nor earlier draws.
* **Different game:** use the [station](percentile.yaml) technician's `tank`
  argument rather than `target`. A consumer that only knows how to construct a
  weapon attack cannot pass by renaming a button.

## User-provided iCloud Obsidian vault `ChatDND`

Paths relative to `iCloud Drive/Obsidian/ChatDND`. Consulted 2026-12-31; original note dates not established. Checkboxes and exploratory ideas are historical, not a backlog.

* `Tasks/TODO.md:12–48,118–168`, `Rules.md:28–50`, `Get Commands Route.md`, `Don't pass in command schema.md`: explicit GM commands, uncertainty about checking authorization on nested changes, unified expressions and role-derived tools. Hence no `gm_only` escape on individual effects, no separately maintained agent schema, no public free strike.
* `Commands.md`, `Events.md`, `Attributes.md`, `Base Character Config.md`, `Tickets/Commands have a defined input syntax.md`: several shapes for arguments, paths and formulas. Prefer one ordered operation form and one expression grammar. `updateRules` was already sketched; use version-checked activation rather than treating edited YAML as external state.
* `Roll Primitive.md`, `Interrupts.md`: preserve a single understandable roll plan, named modifier list and post-roll choice. Multiple simultaneous replies and human roll prompts were contemplated; the examples only require serialized choices.
* `Modifiers.md`, `Abilities.md`, `Inventory.md`, `Tasks/TODO.md:17–20`: overlapping concepts and changing views on whether to separate them. Distinguish **definition**, **active instance**, and **contribution** rather than creating a separate execution mechanism for each noun.
* `Step should use movement resource.md`: historical D&D movement price is a command concern. PF Step demonstrates why that name and price cannot be generic grid semantics.
* `AI Gen/Technical Plan.md:46–48` is historical AI-generated material on snapshots, not authority. The user's current command-level undo clarification supersedes the old event-undo wording.

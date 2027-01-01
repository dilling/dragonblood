# Why these examples differ from ChatDND

[Draft design](README.md) · Historical sources reviewed 2026-12-31, not accepted requirements. No vault files copied or modified.

## Prior art

Old checkout: [`dilling/chatdnd` at 463445c](https://github.com/dilling/chatdnd/tree/463445c) (2026-07-23). Static inspection, not a runtime audit. [Branna](https://github.com/dilling/chatdnd/blob/463445c/docs/example-level-5-fighter.md) and the [April gap analysis](https://github.com/dilling/chatdnd/blob/463445c/docs/level-5-fighter-engine-gap-analysis.md) describe a richer fighter than `assets/characters/fighter.yaml`. Later code already had roll interrupts and natural-die handling; the April gaps are not all current.

| Historical observation | Draft response and cost |
|---|---|
| `assets/character_templates/base_character.yaml` + `assets/characters/{fighter,rogue,orc1}.yaml`: derived stats, overrides, reset rules, health maximum represented twice. | Declare field types once; keep values separate from formulas. No implicit template merging. Reusable inheritance and bounded maximums remain unproven. |
| The same base template supplies `endTurn` and `battlemapMoveStep` without equipment. The inspected YAML didn't define Unarmed Attack. | Keep intrinsic commands through the `character` trait. Compose additional traits rather than overriding one base sheet. Inventory uses item definitions directly; instance IDs belong to resolved state. |
| `items.yml`, `modifiers.yml`: equipment grants a labeled move; proficiency independently adds a bonus. `packages/chatdnd_engine/src/command_runtime.rs` generates item commands and emits modifier changes on equip. | Preserve composition through a source grant and `before: strike`. Derive grants from current equipment even at load. Slots, inventory transactions and unequip costs are not demonstrated. |
| `commands.yml`: each `attack` spends an action. `rolls.yml` and `rules.yaml` coordinate critical labels and repeated dice. | Spend once on the first target selected. Attack and the guard's reaction both call `strike`; neither actor is granted it directly. Explicit faces and copies keep bonuses out of doubled dice. |
| `command_runtime.rs:983–1046,1804–1855,8029–8063` separates the role catalog from shared command lookup and tests rules on delegated attacks. | Keep that distinction. A fixed call needs no separate grant but still obeys the callee's rules. Bind the granting item rather than trusting the caller to supply weapon data. The earlier draft's separate command classes would have made `damage` unnecessarily hard to reuse. |
| `character.rs`, `features.rs`, `command_runtime.rs`: attribute/move effects, roll effects, modifier cleanup, resource resets and global rules follow different paths. `GlobalRuleTrigger` names `RollResolved`. | Features attach directly before or after commands and events. Expiry uses the same triggers per instance. Not every historical effect is supported by these examples. |
| `assets/game_master.yaml` and `rules.yaml`: GM has its own moves; turn guard depends on nonempty actor ID. `apps/chatdnd_server/src/main.rs:670–693,1012` distinguishes session identity from role target; `interrupt.rs:47–73` names a character responder. | Keep people in the host. Distinguish originating actor, subject and responding actor in the engine. Explicit choices generalize rolls. Rejecting unrelated commands while paused differs from queuing them. |
| `packages/chatdnd_battlemap/src/lib.rs:672,781`, `apps/chatdnd_web/src/lib.rs:761`, `command_runtime.rs:2253,5116`: animation emits commands for individual crossings; event has more data than the rule context. | One issued command, route resolved by engine with origin/destination exposed per crossing. No client timing dependency. Less undo granularity by design. |
| `game_engine.rs:320–342` applies success events before pushing an in-memory command record; `projection.rs` can replay facts. | Keep projection; require durable append before publication. Distinguish failed attempts and prompts from committed gameplay. |

## User-provided iCloud Obsidian vault `ChatDND`

Paths relative to `iCloud Drive/Obsidian/ChatDND`. Consulted 2026-12-31; original note dates not established. Checkboxes and exploratory ideas are historical, not a backlog.

* `Tasks/TODO.md:12–48,118–168`, `Rules.md:28–50`, `Get Commands Route.md`, `Don't pass in command schema.md`: explicit GM commands, uncertainty about checking authorization on nested changes, unified expressions and role-derived tools. Hence no `gm_only` escape on individual effects, no separately maintained agent schema, no public free strike.
* `Commands.md`, `Events.md`, `Attributes.md`, `Base Character Config.md`, `Tickets/Commands have a defined input syntax.md`: several shapes for arguments, paths and formulas. Prefer one ordered operation form and one expression grammar. `updateRules` was already sketched; use version-checked activation rather than treating edited YAML as external state.
* `Roll Primitive.md`, `Interrupts.md`: preserve a single understandable roll plan, named modifier list and post-roll choice. Multiple simultaneous replies and human roll prompts were contemplated; the examples only require serialized choices.
* `Modifiers.md`, `Abilities.md`, `Inventory.md`, `Tasks/TODO.md:17–20`: overlapping concepts and changing views on whether to separate them. Distinguish **definition**, **active instance**, and **contribution** rather than creating a separate execution mechanism for each noun.
* `Step should use movement resource.md`: historical D&D movement price is a command concern. PF Step demonstrates why that name and price cannot be generic grid semantics.
* `AI Gen/Technical Plan.md:46–48` is historical AI-generated material on snapshots, not authority. The user's current command-level undo clarification supersedes the old event-undo wording.

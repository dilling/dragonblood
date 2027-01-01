# Design decisions and evidence

Read the [living specification](../design/README.md) for current meaning. These
sources explain why the design has its shape. They are not a task list.

| User direction | Consequence |
|---|---|
| [Extra Attack permits another issuance](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273913651) | [Separate roots](../design/commands.md#extra-attack-is-a-separate-issuance) replace the [nested repeat](https://github.com/dilling/dragonblood/blob/00e5274/docs/decisions/resolution/encounter.yaml#L256-L303). That kept payment local but forced the next choice and grouped unrelated work into one undo. |
| [One expression language, presence and explicit rounding](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273811094) | Avoid relearning formula conventions per subsystem. [Identical inputs produce identical results](../design/expressions.md#one-expression-language); the [old numeric presence test and immediate integer division](resolution/evidence.md#expression-compatibility) do not carry over. |
| [Preserve capability coverage, not Rust structure](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273653605) | Revisit the [audit](resolution/evidence.md#what-survives-the-restart) when a subsystem changes. A caller must be able to discover and use commands without private ruleset knowledge. |
| [Generic caller trial approved](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273716622) | Verify the [discovery round trip](../design/commands.md#discovery-round-trip) with the same consumer in two games. This checks source binding and ruleset independence without prescribing a wire format. |
| [Commands → events and write-ahead history](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266564115) · [undo unit](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269704924) | Reconstruct from resolved facts; group all consequences under the issued command. |
| [Replay and composition evidence](https://github.com/dilling/dragonblood/issues/10#issuecomment-8273086167) | Matching final state alone cannot distinguish snapshot swapping from [replay](../design/events.md#agreed-verification-reconstruct-each-command-boundary) or an embedded reaction from [independent delegation](../design/triggers-and-reactions.md#agreed-verification-transfer-the-defender-feature). Verify both without mandating storage or syntax. |
| [Editable per-game definitions](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266740784) · [live item references](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270120877) | An edit may change schemas and future behavior without rewriting earlier results. |
| [GM authority](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269510182) · [shared actors](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270380977) · [one command catalog](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270312590) | Separate host access, direct grants and ruleset delegation. |
| [Crossings](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269627214) · [before/after](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270186938) | Movement exposes general events. Reactions do not belong to the mover's definition. |
| [Authored versus resolved state](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270745957) · [inventory and trait preference](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270811234) | Derive available commands. Do not require aliases for ordinary possessions. |
| [Levels](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270869438) · [spells](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271079247) | The game defines progression and casting, not the engine. |
| [Linear history and simultaneous outcomes](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271255669) | Preserve applicable effects for the simultaneous group. The grouping mechanism is proposed. |
| [Turn controller orders simultaneous effects](https://github.com/dilling/dragonblood/issues/18#issuecomment-8273367580) | Replaces [player-owned reactions first](https://github.com/dilling/dragonblood/issues/18#issuecomment-8273343936) to follow 2024 turn authority. Initiative automates that decision only when the computer makes it. Ordering is not permission to spend another actor's reaction. |
| [Native package boundary](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271406859) | Native Blood is the current target. Browser Wasm is a host/deployment direction, not an engine requirement. |

The [authoring examples and investigations](resolution/README.md) originate in
[PR #8 at 87ee8c8](https://github.com/dilling/dragonblood/tree/87ee8c8/docs/decisions/resolution).
See [historical evidence](resolution/evidence.md) for prior Rust and user-supplied
Obsidian sources. Neither prior behavior nor a proposed example overrides a user decision.

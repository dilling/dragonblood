# Dragonblood

A fresh workspace for restarting Chat D ND.

## Project coordination

- [GitHub Issues](https://github.com/dilling/dragonblood/issues) tracks backlog items and implementation tasks.
- [Dragonblood project](https://github.com/users/dilling/projects/2) organizes deliverables and work status.
- Relevant material from the existing Obsidian notes will be imported selectively.

## Project-management agent

Run `/pm` in OpenCode, or select the `pm` agent, to start or resume project management.
The agent reads the live GitHub backlog and recorded decisions before coordinating work.

- [Working agreement](docs/workflow.md): responsibilities, ticket lifecycle, and completion criteria.
- [Agent harness](docs/harness.md): builder, evaluator, conceptual designer, and DeepSeek worker swarms.
- [Restart context](docs/restart-context.md): background for the first scope conversation.
- [First PM conversation](https://github.com/dilling/dragonblood/issues/1): agree the first restart milestone.

Work is organized as **milestone → deliverable → task**, moving through
**Backlog → Ready → In Progress → Review → Done**.

## Agent commands

| Command | Purpose |
| --- | --- |
| `/pm` | Project coordination and decisions |
| `/design` | Conceptual design with GPT-6.3 Astra high and optional [quick or deep read-only research](docs/harness.md#designer-research) |
| `/implement` | Bounded implementation with the flagship builder |
| `/swarm` | Builder-coordinated DeepSeek workers; default 4 active / 4 total |
| `/evaluate` | Fresh independent flagship evaluation |

Supply an issue and relevant context with each execution command. Model references
are centralized in `opencode.json`. Large batches are supported as an operating
pattern, not a claim that 50 simultaneous workers have been capacity-tested.

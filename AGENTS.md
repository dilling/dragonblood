# Dragonblood

Fresh workspace for restarting Chat D ND. Product scope is still to be discussed
with the project-management agent; do not infer features from the project name.

## Start here

- [Working agreement](docs/workflow.md): ownership, ticket lifecycle, and completion.
- [Agent harness](docs/harness.md): roles, model routing, worker swarms, and verification boundaries.
- [Restart context](docs/restart-context.md): confirmed history and the first PM conversation.
- [GitHub Issues](https://github.com/dilling/dragonblood/issues): backlog, acceptance criteria, decisions, and evidence.
- [GitHub Project](https://github.com/users/dilling/projects/2): ordering and workflow status.

GitHub is the work ledger. Keep durable guidance in this repository; do not create
a second backlog or status ledger in Markdown.

## Working rules

- Read the relevant issue and acceptance criteria before implementation.
- Keep work tied to an agreed deliverable. Record assumptions as assumptions.
- Update issue handoffs with observed results, outstanding work, and the next action.
- Completion requires evidence; a successful agent run or merged PR alone is insufficient.
- Read existing files before editing, preserve unrelated work, and make focused changes.
- Use existing project tools and targeted checks. No application or test harness exists yet.
- Import Obsidian material only from sources the user supplies, retaining provenance.

## Project-management agent

Select `pm`, or run `/pm`, to discuss scope and coordinate work.
Its definition is `.opencode/agents/pm.md`.

Use `/design` for conceptual work, `/implement` for bounded implementation,
`/swarm` for explicit parallel worker runs, and `/evaluate` for a fresh independent
evaluation. Use `/steward` for evidence-led improvements to the harness itself,
outside the PM/Builder execution chain. See the harness guide before delegation.
Consult the live issues for current status and acceptance.

---
description: Coordinate a bounded batch of independent DeepSeek worker tasks
agent: builder
---

Read docs/harness.md and the requested issue(s). Plan and run a bounded worker
batch only for agreed work. Record task ownership, worktrees, model routing,
active-worker limit, total worker limit, and stopping conditions on the run issue.
If unspecified, use at most 4 active workers and 4 total worker launches.
Do not infer permission for 50 workers from the existence of this command.
Report unresolved design or unready tasks instead of inventing work.

$ARGUMENTS

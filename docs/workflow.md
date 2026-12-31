# Working agreement

## Source of truth

- Repository: https://github.com/dilling/dragonblood
- Issues: https://github.com/dilling/dragonblood/issues
- Project: https://github.com/users/dilling/projects/2
- GitHub issues hold requirements, decisions, dependencies, handoffs, and evidence.
- The project's Status field holds workflow state; item order expresses priority.
- GitHub milestones group work toward an agreed product outcome.
- Repository documents hold enduring context and working agreements, not a second backlog.

The PM acts during sessions. There is no unattended dispatcher or synchronization
automation. The PM must add new issues to the project and reconcile statuses.

## Work structure

**Milestone → deliverable issue → task sub-issues**

| Unit | Purpose | Completion |
| --- | --- | --- |
| Milestone | A useful end-to-end outcome agreed with the user | Integrated outcome demonstrated and accepted by the user |
| Deliverable | A usable or demonstrable capability, labelled `deliverable` | Acceptance evidence and user acceptance recorded on the issue |
| Task | Bounded implementation or enabling work, labelled `task` | Relevant criteria verified, results recorded, and code integrated when applicable |

Use native GitHub parent/sub-issue links for tasks and put both levels in the same
milestone. A small deliverable can be executed directly without artificial subtasks.
Discovery tasks may stand alone before a milestone exists.

Use `discovery` for a bounded investigation with a question and expected output.
Do not automatically turn every historical idea into a committed deliverable.
Create a milestone after its outcome is agreed; no speculative dates or estimates.

## Ticket lifecycle

**Backlog → Ready → In Progress → Review → Done**

| Status | Meaning |
| --- | --- |
| Backlog | Captured work; scope or priority may still be unresolved |
| Ready | Agreed scope, clear criteria, verification approach, and resolved blocking dependencies |
| In Progress | A named person or agent session is actively responsible for the work |
| Review | Output is available; verification or acceptance is outstanding |
| Done | Completion criteria below are satisfied |

New issues start in Backlog. Move incomplete reviews back to In Progress with
specific feedback. Start with one active deliverable and one implementation task;
change that limit deliberately when work is independently executable.
An explicit `/swarm` request uses the bounded run contract in
[the harness guide](harness.md); it does not expand product scope or authorize
unlimited workers.

For a blocked item, keep its current status, add `blocked`, and record the blocker,
who or what can resolve it, and the next action. Use native dependency links when
available, otherwise explicit issue links. Remove the label when resolved.
Add `decision-needed` when a specific user decision is blocking progress; include
options and the PM's recommendation. GitHub assignees identify people; record the
responsible agent/session in a comment rather than inventing an agent account.

## Ready criteria

A ticket needs:

- The outcome or problem and its connection to the current deliverable.
- Scope boundaries and explicit acceptance criteria.
- A concrete verification approach, including human review where appropriate.
- Relevant context and source links.
- Dependencies resolved, or work explicitly scoped to an independent portion.

Discovery may be Ready with unknown answers when the question and expected
decision or artifact are clear.

## Completion and evidence

Before marking a task Done, record:

- What changed and the relevant PR, commit, document, or other output.
- Which acceptance criteria were verified, how, and the observed results.
- Any remaining gaps and their disposition.

For code, run checks appropriate to the change and verify the relevant behavior.
Put implementation changes through a PR linked to the task. Use `Refs #N` while
acceptance remains outstanding rather than auto-closing an unverified issue.
Merge is not proof of acceptance.

A deliverable additionally needs an end-to-end demonstration and recorded user
acceptance. Closing every child task does not establish that the integrated
deliverable works. Close a milestone only after the user accepts its outcome.

On completion, close the issue as completed and set project Status to Done.
If reopening, update both. For cancellation or duplication, record the rationale,
close as not planned, and remove the item from the active project; retain the issue
and links. Do not count cancellation as delivery.

An independent reviewer or evaluator is useful when warranted by complexity or
uncertainty. It is not a mandatory extra agent for every minor change.
Swarm-produced implementation requires independent evaluation of the integrated
revision; per-worker checks do not establish that the combined result works.

## PM authority

The PM owns backlog hygiene, readiness, dependency tracking, within-scope sequencing,
evidence-backed status, and handoffs. It may maintain tickets and guidance directly.
The user owns product priorities, scope changes, major tradeoffs, and milestone
and deliverable acceptance.

If repeated implementation or review attempts stall, identify the missing
decision, information, tooling, or design change rather than retrying indefinitely.
After three rounds on the same problem, reconsider the approach.

## Decisions and handoffs

Keep decisions on the affected issue with the decision, concise rationale,
source of agreement, and consequences. Update acceptance criteria when scope changes;
preserve the change history in a comment.

At the end of meaningful work, leave a short issue comment:

```text
Verified progress:
Evidence:
Outstanding work / blocker:
Decisions:
Next action and owner:
```

Report progress to the user as: verified outcome, next outcome, blocker, decision
needed. Favor complete experiences over ticket counts, code volume, or agent activity.

## Importing Obsidian material

Start with user-selected notes relevant to the first milestone. Record the source
note/path, import date, and whether a statement is historical, proposed, or currently
confirmed. Bring forward relevant decisions and constraints; link source material.
The user determines which old commitments survive. Keep the original vault intact.

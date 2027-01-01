# State, history and recovery

**Agreed.** Undo and redo operate on [one issued command and its consequences](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269704924).
There is no ordinary operation to undo a single die, reaction or crossing. A GM
can rewind instead of depending on real-time intervention. [Snapshot plus replay](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269627214)
is preferred; snapshot frequency is not a product rule.

**Proposed model.** Keep the initial game (including assigned IDs), immutable
definition revisions, committed [fact batches](events.md) and the active command
boundary. Distinguish an always-fresh request revision from a history position:
going back to the same board must not make an old request valid again.

| Operation | Required result under this proposal |
|---|---|
| Commit | Append the complete batch before acknowledging or publishing it. Publish only its corresponding projection. |
| Suspend | Save working facts, continuation, scopes, pending actor and prompt, used draws, budget and definition revision before exposing a choice. No new gameplay boundary yet. |
| Resume | Recover the same choice, not a new issuance. Accept one answer. Reuse previously paid costs and drawn dice. |
| Cancel | Authorized recovery discards the pending root, retaining an audit record. Declining an optional feature is normal play, not cancellation. |
| Undo / redo | Select the previous / next complete boundary. At an endpoint do nothing. Navigation is not a new gameplay command. |
| New play after undo | A successful new root clears normal redo. A rejected or abandoned attempt does not. Preserve abandoned records for audit, not as part of the active sequence. |

A snapshot is usable only if its history prefix, schema and definition are
compatible with the selected boundary. Apply the remaining recorded facts. If no
snapshot qualifies, start at initialization. Never use a snapshot from a discarded
continuation merely because its command count matches.

**Failure and recovery.** Serialize roots per game in this proposal. A pending
choice returns `busy` to unrelated issuances, edits and history navigation. This
can delay even a GM check; being out of turn is different from being mid-resolution.
After uncertain append, look up the request ID before retrying. An identical retry
returns the stored outcome; conflicting reuse fails. A truncated, uncommitted batch
cannot become a published prefix of a command.

**Verification.** Interrupt before a prompt, after a recorded answer and after
commit but before acknowledgement. Recover without double-spending or redrawing.
Compare replay with and without a snapshot across an [edit](definition-editing.md).
Undo Move with a reaction, try an invalid replacement, then redo; the reaction
must be identical without a second prompt.

**Open.** Durable store, cancellation audit visibility, concurrent independent
commands, retention of abandoned history and whether to expose branches.

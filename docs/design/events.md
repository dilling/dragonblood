# Events and projection

**Agreed direction.** [Record what happened](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266564115),
not just the intent or the final board. An issued command can cause many events.
Its nested calls form a tree of causes, but the facts have one linear order.
Random outcomes are recorded, not regenerated.

**Proposed contract.** An event has a stable identity, root, order within the
root, producing invocation or cause, kind and resolved payload. The batch names
the active definition revision and predecessor boundary. The storage format is
not prescribed. A later change may supersede a fact but cannot rewrite it.

| Kind of fact | What replay needs |
|---|---|
| Field change | Entity, field and typed resulting value. A recorded prior value can detect applying against the wrong state. |
| Crossing | Mover, origin, destination and relevant tags. Do not recompute a path. |
| Decision or roll | Responder or roller, stable choice/draw IDs, actual selection, faces, replacements, contributions and result as applicable. |
| Instance change | Identity, owner, source and concrete attachment, removal or binding. Do not infer which copy was meant. |
| Definition activation | Resulting definition identity and retrievable immutable content, plus concrete state migrations. |
| Ruleset observation | Name and resolved values. A `missed` fact can trigger Graze during resolution; replay does not trigger it again. |

## Explaining an outcome

**Proposed.** A fact answers *what changed*. A trace answers *why this
invocation produced that fact*. A summary is a presentation of permitted
information, not another authority. The [old trace and its consumers](../decisions/resolution/evidence.md#capability-audit)
could distinguish individual invocations even when they used the same command.

Example: two strikes by the same actor against the same target roll 10. One
has +4 strength and +3 training; the other has only +4. Against 15, explain
why the first hit and the second missed. Correlate each fact with its invocation,
parent, grant or feature source, evaluated contributions and outcome. A command
name or a single aggregate bonus cannot distinguish the causes. Never reconstruct
the explanation by evaluating today's definition against yesterday's state.

A rejected request may have a diagnostic without a committed gameplay fact.
Removing optional explanation data must not change replay. If details were
not retained or cannot be disclosed, report that limit rather than guessing.
**Open:** minimum retained attribution, authored summaries, visibility of hidden
modifiers and what is available after reload.

## Example: the exit that never happened

Suppose Branna has 5 HP, 30 movement and a guard has one reaction. The first
crossing remains within reach. The next would leave it. The guard accepts and
deals 9 damage. A possible **abbreviated trace**, not a serialization standard:

```text
root M: branna issues move([1,1], [2,1])
  M.1  movement changed  branna 30 → 25
  M.2  entity moved      branna [1,0] → [1,1]
  M.3  choice answered   guard accepts the proposed exit reaction
  M.4  reactions changed guard 1 → 0
  M.5  roll resolved     guard hit: 15 + 4 = 19
  M.6  roll resolved     guard damage: [3,4] + 2 = 9
  M.7  HP changed        branna 5 → 0
end M: stopped before exit
```

The second crossing was a **proposal**, never a committed displacement. No second
payment, arrival trigger or exit event exists. The reaction still happened.
Undo M restores all three resources and the starting position together.

`apply(state, fact)` projects a concrete change or preserves state for an
observation. It never calls the resolver, asks a question, draws randomness or
rechecks current game rules. Reject corrupt sequences, missing required content
and unsupported fact versions rather than inventing replacements. A receipt may
group rolls or changes for display; grouped lists alone lose interleaving.

## Agreed verification: reconstruct each command boundary

[User decision](https://github.com/dilling/dragonblood/issues/10#issuecomment-8273086167).
Discard every derived projection and snapshot. Apply the initial
state plus ordered facts to each complete boundary. Compare positions, values,
recorded choices and any applicable instances, definitions and derived catalogs
with live resolution. A checkpoint swap alone cannot pass this test. The test
may run in memory. Snapshots remain valid accelerators outside this proof.

For separately issued Attack → Move → Attack, compare the initial state and
each completed prefix. Within Move, verify the order across kinds of fact:
choice before reaction payment and rolls, damage before any exit crossing.
Decline spends no reaction. Incapacitation leaves no exit or follow-up attack.
Undo and redo cross Move as one unit. Fail a request after a staged spend:
neither the committed facts nor projected state change, and redo remains available.
This check fixes observable ordering, not the example's event names or encoding.

**Open.** Which explanations deserve permanent facts rather than optional traces,
and how to evolve the fact encoding without changing prior meaning.

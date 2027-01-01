# Command resolution

**Agreed direction.** Compose commands and independent features. Nested work
belongs to the [issued root](commands.md). Distinguish normal game outcomes
(miss, decline, incapacitation) from invalid requests or broken rules.

**Proposed sequence**, shared by direct and nested invocations:

1. Bind inputs and an actor in a new scope. Check grants where required,
   types, requirements and costs. Keep the original issuer and parent.
2. Populate declared defaults. Run matching `before` features. Only permitted
   adjustments can change the effective arguments.
3. Execute operations in order. `let` and `as` introduce immutable locals.
   Concrete changes produce facts applied to the working state immediately.
   Complete each nested call and its consequences before the next operation.
4. Evaluate the result map. `after` features see the provisional result and may
   adjust declared outputs. Return the effective result to the caller. This is
   **not** a commit point.
5. At root completion commit the ordered facts together. A pause preserves the
   continuation; an invalid answer leaves the same choice open.

`choose` filters candidates against current working state. A bounded `repeat`
fixes its count on entry and rechecks `while` before each iteration. A voluntary
stop before first payment costs nothing; stopping after a strike does not refund
it. Do not treat exhaustion of declared candidates as a failure if the definition
permits a stop.

| Condition | Outcome |
|---|---|
| Failed direct grant or invalid input | Reject before draws and payments. |
| Broken nested binding, illegal spend or exhausted operation budget | Abort the staged root. No partial authoritative changes or new undo boundary. |
| Valid reaction leaves mover unable to continue | Complete normally with the reaction and earlier crossings intact. |
| Missed attack | Apply the rules for a miss; do not roll back the attack. |

Bound input size, draws, path length, nested depth, candidate scans, repeats,
operations and prompts across the whole root, including resumes. Diagnostics
identify the source definition, invocation and operation path.

## Simultaneous outcomes

**User preference:** [keep history linear and preserve effects through a simultaneous group](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271255669).
Root atomicity alone does not solve this: earlier working-state changes would
still be visible to later saves within that root.

**Proposed example.** [Fireball](../decisions/resolution/magic.yaml) fixes membership,
rolls once, collects each save and damage amount, then applies damage. Both Mira
and Tor benefit from Bless before any loss of concentration. With 27 damage and
the [worked rolls](../decisions/resolution/spells.md), Mira finishes at 13 HP and
Tor at 27 regardless of target traversal when draws are keyed to the same rollers.
Each fact still has a deterministic position. Ordinary sequential loops do not
automatically provide isolation.

**Open.** Collection handles this case, not arbitrary simultaneous writes,
competing resource claims or multiple reactions. A general transaction construct,
read snapshot and rules for conflicting outcomes remain undecided.

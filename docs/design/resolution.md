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

## Worked example: two defenders, one parry

**Proposed, not runtime evidence.** In the [mountain pass](../decisions/resolution/pass.yaml)
the runner at `[1,0]` wants to reach `[2,0]`. Both defenders threaten the origin,
neither threatens the destination. An intercept costs one reaction even on a
miss. A tie hits. The runner has one parry, raising defense from 15 to 18 for
**one strike**. North deals 6 damage; South deals 2. This is an original game
chosen to isolate timing, not a D&D or Pathfinder ruling.

There are three distinct questions: **who goes first**, **who decides whether
to react**, and **when do we know the outcome**? It is the runner's turn.
Under the [turn-controller default](triggers-and-reactions.md#competing-reactions),
the runner's player orders the offers, each defender chooses for itself, and
the runner decides whether to parry after seeing a would-be hit but before damage.
The example assumes both defenders are known and both elect to attack.

```text
issue runner.move([ [2,0] ])
  propose entity_moved [1,0] → [2,0]         not yet a fact
    before: north.intercept                  accepted
      call strike(target: runner)            actor north
        call defend(target: runner, total: 16)
          after: runner.parry                accepted; threshold 15 → 18
        return threshold 18                  strike misses
    before: south.intercept                  accepted
      call strike(target: runner)            actor south
        call defend(target: runner, total: 16)
        return threshold 15                  no parry left; strike hits
  apply movement cost and displacement
```

`defend` is a ruleset calculation, not a change of actor. Its caller is still
the attacker. `parry` belongs to the target and adjusts the provisional result
before Strike receives it. Putting the same feature `after: strike` would be
too late: damage would already be applied. No inverse damage or privileged
interrupt instruction is needed.

### Ordered facts and working state

Each row summarizes the next facts **in order** under the one Move root.
The balances are working values after that row; `N/S/R` are remaining reactions.
Prompt delivery, a proposed crossing and eligibility scans are not displacements.

| Order | Resolved facts | N/S/R | Runner HP / movement / position |
|---|---|---|---|
| 1 | Runner's controller orders North then South | 1/1/1 | 6 / 10 / `[1,0]` |
| 2 | North accepts; North spends; North rolls 16 | 0/1/1 | 6 / 10 / `[1,0]` |
| 3 | Runner accepts; runner spends; defense +3; North misses | 0/1/0 | 6 / 10 / `[1,0]` |
| 4 | South accepts; South spends; South rolls 16 | 0/0/0 | 6 / 10 / `[1,0]` |
| 5 | Runner HP 6 → 4 | 0/0/0 | 4 / 10 / `[1,0]` |
| 6 | Movement 10 → 5; runner moves `[1,0]` → `[2,0]` | 0/0/0 | 4 / 5 / `[2,0]` |

Pause after row 2. The runner sees the incoming strike, total 16, current
threshold 15 and cost. South has not decided or rolled. The host must not
expose later draws or another actor's private options. Keep the ordered remaining
candidates, current invocation, provisional result and prior draws with the
[continuation](state-and-history.md). Resume at the parry, not the start of
Move. An answer as North fails without losing the runner's prompt. A successful
commit publishes the batch once. Undo restores all three reactions; redo
replays the facts without another order decision.

### Discriminating cases

| Change one condition | Expected difference |
|---|---|
| Runner declines the first parry | North deals 6. No South prompt, roll, spend, crossing charge or arrival. Runner and South retain their reactions. Move succeeds with a stopped route. |
| North declines | No North spend or roll. South can still intercept. A parry against South can prevent all damage. |
| Computer orders for the runner; established initiative puts South first; runner still parries the first 16 | No ordering prompt. South misses. North hits for 6. Both defenders spent; runner stays at `[1,0]` with 10 movement. The same order chosen by a human gives the same outcome. |
| Both defenders automated, runner's turn controlled by a player | Still ask the runner's player to order the offers. Automating the defenders does not automate the turn controller. |
| North rolls 14 instead | No parry offered on the miss. A parry is still available against South's 16. |
| North rolls 18 and runner parries | The tie hits even after payment. Do not refund the parry or offer South an intercept. |
| A nested effect displaces the runner before exit | Keep the new position, abandon the stale proposal and skip further intercepts for it. Never teleport back to the planned origin. |
| Invalid die after a staged payment | Resolution error, not a miss. Abort the entire root, leaving no published payment, partial facts or lost redo. |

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

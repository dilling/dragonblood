# Triggers and reactions

**Agreed.** Features attach [before or after commands and events](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270186938).
Authors do not declare windows or insert reaction callbacks in every observed
command. An entity can react without receiving an independent turn or becoming
the issuer of a new root.

**Proposed timing.**

| Target | Before | After |
|---|---|---|
| Command | Inputs bound; modify permitted defaults before the body. | Body complete; adjust provisional result before returning it. |
| Event | Observe a proposal. Resolve consequences and recheck whether the transition is still legal. | Observe the applied fact. Any further change is a new fact. |

For example the guard, not Move, owns this feature from [Gatehouse](../decisions/resolution/encounter.yaml):

```yaml
opportunity_attack:
  before: entity_moved
  when: >
    self != event.mover and self.hp > 0 and self.reactions > 0
    and has(self.equipped.main_hand) and 'own_speed' in event.tags
    and distance(self, event.origin) <= self.reach
    and distance(self, event.destination) > self.reach
  optional: Make an Opportunity Attack?
  resolve:
    - spend: self.reactions
      amount: 1
    - call: strike
      with: {weapon: self.equipped.main_hand, target: event.mover}
```

At phase entry, identify eligible features across entities. `self` is the owner;
`event.mover` is not necessarily the owner. An optional choice goes to the owner.
Decline spends nothing. Acceptance uses the guard's weapon, bonuses and resources,
then restores the caller's context. The movement root retains the entire reaction.
New attachments cannot join a phase already in progress.

**Checks.** Remove the guard's feature: no offer, unchanged Move definition.
Move the feature to another eligible defender: the new owner receives the choice.
Rename an observed event without changing its subscribers: reject the definition.
Replay the facts: no reaction fires a second time.

**Open.** How to resolve competing noncommuting reactions and which proposed event
fields, if any, may be prevented or altered. Stable ID ordering is suitable for
independent effects, not a substitute for game-specific precedence.

## Competing reactions

**Proposal: fix the candidates, not the outcomes.** For sequential reactions:

1. At phase entry capture the identities of matching instances and the observed
   proposal. Do not queue invocations or spend their costs yet.
2. Resolve ordering before revealing choices or dice for those reactions. Use
   a game-defined rule when available. For the [pass example](resolution.md#worked-example-two-defenders-one-parry)
   assume the game designates the GM to order otherwise competing candidates.
   Record that decision. Do not ask for an order with only one candidate.
3. Immediately before each offer, confirm the original proposal still stands.
   Recheck the instance, its condition and its resources against current working
   state. Skip a stale candidate without a prompt or spend. Stop the list if the
   proposal itself is no longer possible. A newly eligible owner waits for a new
   phase; a removed instance cannot be replaced by a lookalike in this one.
4. Resolve the chosen reaction and its nested consequences to completion before
   continuing. Each candidate is visited at most once for that occurrence. A new
   trigger occurrence has its own candidates and shares the root's limits.

This differs from [simultaneous collection](resolution.md#simultaneous-outcomes):
the second intercept depends on the first result, while Tor's initial save
should not lose Bless because Mira's damage was processed first. It also differs
from combining independent numeric modifiers. Do not silently break a tie between
incompatible modifiers by asking who reacts first.

**Open policy.** A ruleset may use initiative, a designated actor's choice or
another explicit ordering. A mandatory GM prompt would make GM-less games
impossible; sorting by ID would let a rename decide whether the runner lives.
Prefer an explicit game policy and diagnose missing precedence for contested
reactions rather than inventing one. How to declare that policy, identify
contested groups and handle hidden candidates remains unresolved.

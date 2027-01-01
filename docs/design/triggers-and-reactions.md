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

## Agreed verification: transfer the defender feature

[User decision](https://github.com/dilling/dragonblood/issues/10#issuecomment-8273086167).
Run separate YAML variants with the same Move definition and route. Remove
the guard's feature: no offer. Give it instead to another eligible defender:
the new owner receives the choice and pays on acceptance, not the guard or mover.
Use distinguishable bonuses or resources to expose an incorrect actor binding.
Both ordinary Attack and the reaction must [delegate](commands.md) to the
same Strike definition. Verify its identity, not merely equal damage.
Direct issuance without a grant fails without spending or publishing facts.
The variants require no live definition editing.

**Additional proposed checks.**
Rename an observed event without changing its subscribers: reject the definition.
Replay the facts: no reaction fires a second time.

**Open.** How to resolve competing noncommuting reactions and which proposed event
fields, if any, may be prevented or altered. Stable ID ordering is suitable for
independent effects, not a substitute for game-specific precedence.

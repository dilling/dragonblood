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

## Competing reactions

**[Agreed default](https://github.com/dilling/dragonblood/issues/18#issuecomment-8273367580).**
For simultaneous effects on a turn, the person controlling **that turn**
decides their order. If the computer makes that decision, use the established
initiative order of the participating actors. This is a ruleset policy, not a
requirement that every game have turns or initiative. Apply specific timing
rules first. Neither player-owned reactions nor the first network reply
automatically take precedence.

The [2024 simultaneous effects rule](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#SimultaneousEffects)
assigns the ordering decision to the person whose turn it is. The
[opportunity attack rule](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#OpportunityAttacks)
places the attack immediately before leaving reach. Here both defenders lose
reach on the **same** crossing. Exits on different crossings are already ordered.
The [initiative tie rule](https://www.dndbeyond.com/sources/dnd/br-2024/playing-the-game#Initiative)
instead establishes turn order: players decide among tied characters, the DM
among tied monsters or in a mixed tie. Our use of that established order for
automation is a Dragonblood default, not a further D&D rule.

An ordering prompt asks **which goes first**, not **which may happen**.
Each defender still controls its own optional reaction. A nested strike changes
the acting entity but not whose turn it is. Movement during someone else's turn
does not transfer ordering authority to the mover.

**Proposal: fix the candidates, not the outcomes.** For sequential reactions:

1. At phase entry capture the identities of matching instances and the observed
   proposal. Do not queue invocations or spend their costs yet.
2. For the [pass example](resolution.md#worked-example-two-defenders-one-parry),
   order eligible offers before revealing answers or rolling. Record the selected
   order and the authority used. Do not ask with fewer than two candidates.
   This avoids charging for an attack that becomes impossible. The published
   rule does not prescribe this prompt protocol; ordering already-declared
   reactions instead would require rules for withdrawn or invalidated commitments.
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

**Open.** How to declare overrides, order hidden candidates, resolve off-turn
groups with no active turn, or break a remaining tie (e.g. two effects owned by
one automated actor). Do not let an ID rename decide combat. A missing controller
or disconnected player is not permission to switch to automation.

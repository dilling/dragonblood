# Items and equipment

**Agreed direction.** [Ordinary possessions need no invented aliases](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270811234).
An instance retains a [live reference to its shared definition](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270120877).
Ownership, equipment and temporary state are distinct.

```yaml
inventory: [greatsword, flail]
equipped: {main_hand: greatsword}
```

**Proposed binding.** Each inventory occurrence creates one owned instance at
initialization. An equipment entry selects an owned instance, never a new copy.
For interchangeable duplicates bind the first unused occurrence, processing slots
in sorted order. Record assigned IDs and bindings once. Thereafter all transfers,
effects, prompts and grants refer to IDs, not list indexes or display names.
Reject an unknown definition, nonexistent copy or conflicting slot assignment.

| Branna's hand | Weapon command | Intrinsic command |
|---|---|---|
| Greatsword | Greatsword Attack, bound to her sword | Unarmed Attack |
| Empty | None | Unarmed Attack |
| Flail | Flail Attack, bound to her flail | Unarmed Attack |

Possession alone does not confer the equipped grant. `with: {weapon: source}`
binds the granting item; the caller cannot supply the guard's sword. An old grant
becomes stale when the item is stowed. A [subsequent attack](commands.md#extra-attack-is-a-separate-issuance)
uses a fresh grant, not arguments retained from a prior attack. The game decides when
changing equipment is legal and what it costs.

**Verification.** In [change_weapon](../decisions/resolution/turn-cases.yaml),
undoing the flail hit leaves the flail equipped. Undoing the swap restores
the sword without reversing the earlier sword hit. In a separate
case, change shared greatsword damage from 2d6 to 2d8. Both owners' next attacks
use 2d8; prior rolls, ownership and instance effects remain unchanged. Undoing
the [definition edit](definition-editing.md) restores the old rule.

## Beyond a weapon swap

**Proposed probes** from the [historical item comparison](../decisions/resolution/evidence.md#capability-audit).
These are different reasons an item might matter:

* A carried potion can supply a use without being equipped. Start with two;
  one successful use leaves another. Using the last removes that source's
  grant. A failed target check consumes neither the item nor its action cost.
* A shield can change a derived defense without supplying an attack. Remove
  the shield while a second, independent +2 bonus is active. Only the shield's
  contribution should disappear. Undo should not attach two copies.
* A full slot can prevent equipping another item without revoking ownership.
  A rule allowing replacement must specify its costs and whether it is one
  atomic transaction or two independent issuances.

**Open.** Stack representation and splitting, when a spent item is destroyed,
how to author one pre-enchanted copy among duplicates, explicitly
detach an instance from a shared definition, and represent multi-slot equipment.

# Entities, traits and progression

**Agreed.** [Character YAML is authored input](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270745957),
not a dump of resolved commands. [Levels belong to the ruleset](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270869438).
An entity needs only the fields its role requires. A GM need not have a square;
a plate may have a position and feature but no HP, controller or direct commands.

## Field types and command inputs

**[Agreed direction](https://github.com/dilling/dragonblood/issues/1#issuecomment-8274558566).**
Declare each stored field once in the game definition. Validate
the values an entity supplies and the capabilities it selects. Do not require
a template per kind of entity or infer the schema from the first character.

```yaml
fields:
  hp: counter
  max_hp: counter
  supplies: counter
traits:
  medic:
    grants:
      - command: treat
        with: {amount: 1}
```

In [Triage](../decisions/resolution/triage.yaml), `treat` accepts an entity
with the `living` trait as `patient` and a counter as `amount`. The medic
grant fixes `amount`; discovery asks only for `patient`. A medic need not
have HP and a patient need not have supplies. See [the tool projection](commands.md#named-arguments-for-people-and-agents).

| Question | Where to answer it |
|---|---|
| What can be stored? | `fields`: a `counter` is a nonnegative whole number. An `integer` can be negative. Neither implies a maximum, refill rule or default. |
| What can be calculated? | `derived`: infer the type from declared operands and operations. A formula such as `floor((self.strength - 10) / 2)` yields an integer. Reject cycles, duplicate names and direct writes. |
| What does a command accept? | `inputs`: the same types for grants, calls and caller selections. Validate the combined bindings once; reject missing required names, extras and attempts to replace a bound argument. |
| Which values are legal now? | `requires` and other ruleset predicates. `amount: 0` is a valid counter but not valid for this treatment. An entity reference is not proof of eligibility. |

The [expression vocabulary](expressions.md#authoring-and-bindings) also includes
booleans, text, dice and references. A `dice` value such as `2d6` is a plan,
not a draw. An `item` identifies a particular copy, not its definition. A
grant can bind both [source and dice](commands.md#extra-attack-is-a-separate-issuance).
Only invocation labels propagate automatically; ordinary values are passed by
name. No general item property schema is needed for this binding alone.

### Missing values and diagnostics

* **Unknown name:** reject `has(patient.hip)` even with no patients loaded.
  Check all expression branches against declarations, not just live values.
* **Broken owner:** removing `supplies` from the medic breaks an unconditional
  dependency. Reject the binding before activation. Identify the entity,
  missing field, trait and command that require it. Reject `-1` and quoted
  `"2"` as invalid counter values. Zero is valid and disables treatment.
* **Unsuitable candidate:** even a damaged door with both HP fields is not
  living. It is never a `patient`. Cedar is living but not hurt enough. In
  [Station](../decisions/resolution/percentile.yaml), the crew similarly
  lacks pressure. Only Coolant is offered while its pressure is positive.
* **Conditional use:** `has` and lazy branches do not make every mentioned
  field mandatory. Do not require a guard's `fixed_proficiency` on a Fighter
  using `fighter_level`. An unguarded absent read reached at runtime is a
  rules error, not zero or an ordinary failed prerequisite.

**Verification.** Bind `amount: 2` instead of `1` on the medic grant. Treat
Birch at 2/5: HP becomes 4, one supply is spent and the caller still chooses
only the patient. With a larger amount, cap at 5. Reject a caller-supplied
amount before spending. A second trait can reuse the same command with a
different amount on a different actor. A single actor receiving conflicting
intrinsic bindings remains subject to the composition rules below.

**Tradeoff.** Inferring from examples cannot distinguish a balance of `2`
from a signed modifier of `2`, and risks accepting a typo as a new field.
Mandatory templates make omissions easier to spot but duplicate requirements
as capabilities mix. If a trait needs a field independently of any command,
it can say `requires: has(self.hp)`. **Open:** how far to check conditional
dependencies before activation, and whether repeated field groups justify
named schemas. The proposal does not require proving arbitrary predicates.

## Trait composition

**Proposed composition.** Use the actor's explicit trait set, fields, individual
choices and bindings. Traits contribute capabilities without parent chains or
last-writer-wins overrides. A `requires` on a trait validates a selection.
Each matching `provides` adds contributions. A `requires` on a command tests
whether a granted command can run **now**.

```yaml
fighter:
  grants: [use_second_wind]
  features: [martial_training]
  provides:
    - when: self.fighter_level >= 2
      grants: [action_surge]
      features: [tactical_mind, recover_surge]
    - when: self.fighter_level >= 5
      features: [extra_attack, tactical_shift]
```

Condensed from [Gatehouse](../decisions/resolution/encounter.yaml), which also
validates the modeled range and resource cap. `fighter_level` is as ordinary as
`repair` in the [technician example](../decisions/resolution/percentile.yaml).
Champion is selected, not implied. Selecting it at Fighter 2 is invalid. Action
Surge is absent at 1, present at 2, and present but disabled after use. A change
to maximum Second Wind uses does not refill the remaining balance.

Validate the complete selection independent of order. Predicates may read selected
traits, authored state and pure derived fields, never the resulting grants. Reject
unknown or repeated trait IDs and contradictory bindings. Deduplicate identical
intrinsic capabilities while retaining all contributing sources; removing one
source leaves the others. Independent effect instances remain independent.
Recompute after changes, edits and history navigation. Never persist a second
authoritative list of effective capabilities.

**Checks and open questions.** Reverse the trait list; the catalog and sources
must agree. Test the [progression matrix](../decisions/resolution/progression.md)
including the level-free threshold 49 → 50 → 49. Multiclassing, advancement
choices and full character-build legality are not specified.

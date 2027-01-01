# Entities, traits and progression

**Agreed.** [Character YAML is authored input](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270745957),
not a dump of resolved commands. [Levels belong to the ruleset](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270869438).
An entity needs only the fields its role requires. A GM need not have a square;
a plate may have a position and feature but no HP, controller or direct commands.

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

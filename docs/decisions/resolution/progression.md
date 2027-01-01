# What changes when a fighter gains a level?

Draft 9 · 2026-12-31 · [#1](https://github.com/dilling/dragonblood/issues/1) · Proposed authoring contract. The user confirmed that levels belong to the ruleset, not the engine.

In [the D&D example](encounter.yaml), **Fighter 2 gains Action Surge, not a second copy of Second Wind**. The author writes Second Wind once and adds the new capabilities at their thresholds:

```yaml
fighter:
  requires: >
    self.fighter_level >= 1 and self.fighter_level <= 5
    and self.second_wind <= self.second_wind_max
  grants: [use_second_wind]
  features: [martial_training]
  provides:
    - when: self.fighter_level >= 2
      grants: [action_surge]
      features: [tactical_mind, recover_surge]
    - when: self.fighter_level >= 5
      features: [extra_attack, tactical_shift]
```

This is a trait definition, not an actor or a sequence to execute on level-up. The upper bound rejects builds beyond the modeled slice instead of silently giving a high-level character incomplete abilities.

## Three questions with different answers

| Question | Example | Failure or false result |
|---|---|---|
| Is this selection valid? | `champion` requires Fighter 3 or higher. | Reject the proposed build, pointing to the selection and failed prerequisite. Don't silently remove it. |
| Does the actor have this capability? | `fighter.provides` includes Action Surge from Fighter 2. | No grant from this source. The global command still exists. |
| Can the actor use it now? | `action_surge.requires` checks turn, HP, remaining use and outstanding credit. | Keep the grant with a disabled reason. Do not spend anything. |

The same distinction applies to a [Pathfinder fighter](pathfinder.yaml). Reactive Strike comes from Fighter. Sword mastery is a **choice** gated by level, not something every Fighter automatically selects. Vicious Swing is another independent selection. The [station](percentile.yaml) instead grants Seal Leak to a technician with repair 50 or higher. No level, class, XP or turn fields are needed. That threshold is an invented rule for testing, not a tabletop citation.

## Resolution boundary

1. Resolve explicit traits and typed fields, then evaluate the needed pure derived values. Trait predicates may read the owner's fields, selected traits and derived values based on those inputs. They cannot inspect the resulting catalog, active feature list or grants. No writes, rolls, prompt responses or recursive trait acquisition.
2. Validate prerequisites against the complete selection, independently of YAML order. Validate references and expression types even in inactive branches. A missing required field is a diagnostic, not level zero. Conditional fields may be guarded with `has` or lazy `if`. Validate required command/feature bindings when they become active.
3. Combine unconditional contributions with every true `provides` entry and resolve duplicate sources as in [the catalog contract](README.md#traits-and-inventory). Explain each result by actor, definition revision, trait, source path, observed inputs and predicate outcome. Example: `branna → fighter → provides/0 → 5 >= 2 → action_surge`. A command's disabled reason is separate from this explanation.
4. Recompute from the resulting state at load, after relevant changes, and on restore. No automatic `LevelUp` event, resource reset, bonus award or prompt. A legal change comes through ordinary authorized state changes or definition activation. Persist actual selected values, balances and changes; never persist an expanded list as a second authority.
5. Evaluate edits to selections, values and required resource state together. If a new capability needs a missing balance, require an explicit initial value. Reject an inconsistent edit atomically. If it loses eligibility, remove only that contribution and invalidate stale grants. Already committed effects are not retroactively erased. This draft keeps build changes outside suspended resolutions.

**Capacity is not balance.** A Fighter 3 with one Second Wind remaining who becomes Fighter 4 now has a maximum of three. Re-evaluating the catalog leaves one remaining. If a game awards a use on advancement, it must record that change explicitly. Short Rest restores one up to the current cap; Long Rest restores the cap. No refresh merely because a game was loaded. Downward changes that would leave a balance above its new maximum need an explicit adjustment in the same edit; the fixture demonstrates recovery math, not a general capacity validator.

## Verification matrix — expected, not run against an engine

Use a single-class fighter with normal resource bindings and no subclass below level three. Vary only the fields needed for each comparison. These are feature tests, not five fully legal character sheets.

| Fighter level | Direct class commands | Other automatic contributions | Second Wind cap / healing | Proficiency |
|---|---|---|---|---|
| 1 | Second Wind | Martial training | 2 / d10+1 | +2 |
| 2 | Second Wind, Action Surge | Also Tactical Mind and Surge recovery | 2 / d10+2 | +2 |
| 3 | Same | Champion only if selected | 2 / d10+3 | +2 |
| 4 | Same | No extra Strike yet | 3 / d10+4 | +2 |
| 5 | Same | Also Extra Attack and Tactical Shift | 3 / d10+5 | +3 |

* Set `surge` to zero at level two. The command remains granted but unavailable. A rest restores it. At level one with no `surge` field, a rest must not create it. An invalid Champion selection at level two must leave the prior revision unchanged.
* Compare Fighter 5 with and without Champion: the same action cost and number of strikes, different critical thresholds. The D&D proficiency formula here assumes one class; do not generalize class level to character level for multiclass builds.
* Pathfinder Fighter 4: sword proficiency +8; selecting sword mastery is invalid. Fighter 5 with the sword group selected: sword +11, unarmed +9. Without that selection the sword remains +9. Removing Vicious Swing must not remove ordinary Strike or Reactive Strike.
* Technician repair 49 → 50 → 49: the grant appears, then disappears. At 50 with a depressurized tank the grant still exists but that target fails the command prerequisite. Undo and redo must restore the same grants, reasons and resource values without granting anything twice.

Sources: [D&D 2024 Fighter table and features](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#FighterClassFeatures), [Pathfinder Remaster Fighter](https://2e.aonprd.com/Classes.aspx?ID=35), [Vicious Swing](https://2e.aonprd.com/Feats.aspx?ID=4775). Not covered: advancement UI, complete legal build validation, HP rolls, multiclassing, all proficiencies or feat selection budgets.

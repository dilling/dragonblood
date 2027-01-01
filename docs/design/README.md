# Dragonblood design specification

Dragonblood resolves a tabletop game from its authored rules, the actors' commands
and recorded outcomes. **Commands say what someone wants to do. Events say what
happened. State is what those events mean so far.**

This is the maintained product design, independent of delivery order. It is neither
an inventory of working code nor a request to implement every example. Start with
[architecture](architecture.md) or follow a single [worked resolution](events.md).

| Question | Specification |
|---|---|
| What belongs to Blood, the game definition or the host? | [Architecture](architecture.md) · [Actor authority](actor-authority.md) |
| How does intent become a sequence of facts? | [Commands](commands.md) · [Resolution](resolution.md) · [Events](events.md) |
| What survives undo, a reload or a rules change? | [State and history](state-and-history.md) · [Definition editing](definition-editing.md) |
| What can an author write? | [Rulesets](rulesets.md) · [Field types and command inputs](entities-and-traits.md#field-types-and-command-inputs) · [Expressions](expressions.md) |
| Why can this actor do that? | [Entities and traits](entities-and-traits.md) · [Items and equipment](items-and-equipment.md) |
| How do independent rules interact? | [Triggers and reactions](triggers-and-reactions.md) · [Effects and modifiers](effects-and-modifiers.md) |
| How do dice and the board work? | [Dice and rolls](dice-and-rolls.md) · [Movement and geometry](movement-and-geometry.md) |

## Reading decisions

The [Rust capability audit](../decisions/resolution/evidence.md#capability-audit)
distinguishes working native behavior, design coverage and unresolved gaps.
See [what survives the restart](../decisions/resolution/evidence.md#what-survives-the-restart)
and the [discovery round trip](commands.md#discovery-round-trip) for a concrete
example of a gap a successful combat test can miss.

**Agreed** identifies user decisions or directions, with links to their sources.
**Proposed** identifies a concrete way to realize them, including all example syntax,
wire shapes and verification vectors unless explicitly agreed. **Open** marks an
unresolved tradeoff. A worked example is not proof of execution or approval.

The [decision index](../decisions/README.md) records provenance. The
[authoring reference](../decisions/resolution/README.md) preserves detailed examples
from the design exploration. Where an older example differs from an agreed rule,
the explicit decision governs. Update the affected topic and examples together
when a decision changes; preserve the reason and the superseded decision's source.

## Read the YAML

* [Mountain pass](../decisions/resolution/pass.yaml): two defenders, one parry.
  Follow the [nested command tree and linear history](resolution.md#worked-example-two-defenders-one-parry).
* [Station](../decisions/resolution/percentile.yaml): the smallest complete example.
  No initiative, class, level, HP, grid use or d20. Try its [live edit](../decisions/resolution/edit.yaml).
* [Gatehouse](../decisions/resolution/encounter.yaml): traits, item-bound attacks,
  optional features and reactions. [Turn cases](../decisions/resolution/turn-cases.yaml)
  include expected choices, rolls and undo boundaries.
* [Courtyard](../decisions/resolution/magic.yaml): Bless and Fireball. Compare the
  [Pathfinder ruleset](../decisions/resolution/pathfinder.yaml) for different costs,
  movement triggers, saving throws and degrees of success.
* [Equipment and a maintenance valve](../decisions/resolution/discovery-cases.yaml):
  worked cases for the agreed consumer trial, not another definition language.
* [Triage](../decisions/resolution/triage.yaml): [why zero is not missing](expressions.md#worked-example-triage)
  and when rounding changes who can be selected.

These files are design examples. The [native test fixture](../../packages/ruleset/gatehouse.yaml)
is a separate, reduced dialect. Its capabilities do not define the design.

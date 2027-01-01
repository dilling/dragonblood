# Effects and modifiers

**Agreed direction.** Use the same [feature timing](triggers-and-reactions.md)
for independently authored mechanics. [Spells are game-defined commands](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271079247),
not a privileged engine category.

**Proposed distinctions.** A feature is a reusable rule. An effect is an active
instance with identity, owner, source and optional captured values. A modifier
is one contribution to the current invocation, not an enduring mutation of the
definition. Keep the source of every contribution.

| Operation | Meaning in the proposed examples |
|---|---|
| `add` | Sum numeric contributions, such as proficiency. |
| `at_least` / `at_most` | Highest lower bound / lowest upper bound, such as strike count or critical threshold. |
| `enable` | Set a flag; duplicate sources do not multiply the flag. |
| `attach` / `detach` | Create or remove a specific instance and record its identity. |

Do not mix incompatible adjustment modes on one field without an explicit
combination rule. A feature can observe its own earlier adjustment. For Tactical
Mind the additional die improves a failed check before testing whether to spend
a use. It does not rewrite the original draw.

**Lifetimes.** A consumed effect is removed after accepting its contribution,
before nested work can reuse it. Decline or an unrelated trigger does not consume
it. Independent expiry can remove an unused instance. Removal is recorded once.
Two instances of Sap in the [fighter example](../decisions/resolution/encounter.yaml)
can both contribute disadvantage to the same strike and both be consumed. Undo
restores the same two IDs, not newly generated equivalents.

**Linked effects.** [Bless](../decisions/resolution/magic.yaml) captures recipients
on one caster-owned instance. Ending it removes the benefit for every recipient.
A named exclusive slot prevents a second occupant; the game decides when to
remove the old one. An old expiry must never remove a newer occupant. An aura
could instead test current position. Pathfinder's Concentrate trait implies none
of this behavior.

**Open.** Overlapping Bless sources, mutually dependent modifiers, interrupted
casting and exact duration outside regular turns. See [spell evidence](../decisions/resolution/spells.md);
the courtyard and fighter fixtures are not yet one composed ruleset.

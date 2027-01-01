# Dice and rolls

**Agreed direction.** The game defines what a roll means. A die's recorded
outcome survives redo; an intentional reroll is a new fact. Control draws in
[ruleset integration tests](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271452293).
Neither a d20 nor a critical-hit rule is universal.

**Proposed roll plan.** Bind typed inputs and evaluate the dice, number of copies,
selection rule and named bonuses once. A plan is pure configuration, not a
command. No spending, prompting or calls inside it. Literal `roll: d100` remains
valid. [Gatehouse](../decisions/resolution/encounter.yaml) defines:

```yaml
d20_test:
  inputs: {advantage: boolean, disadvantage: boolean}
  dice: d20
  copies: "if(advantage == disadvantage, 1, 2)"
  keep: "if(disadvantage, 'lowest', 'highest')"
```

1. Record the roller, roll ID and ordered dice with stable IDs, sides and faces.
   Reject out-of-range draws. The roller can differ from the command issuer.
2. `after: dice_rolled` may offer replacement of a particular die before selection.
   Validate the chosen ID against that pending draw. Record both IDs and both
   faces. Never mutate the original or trigger an unbounded replacement chain.
3. Use the effective dice even when worse. Select high/low with first-on-tie or
   sum as specified. Add named bonuses once. Expose a single `face` only for a
   single selected die. Record selection, contributions and total.
4. Distinguish several copies in one roll from choosing between complete rolls.
   Savage Attacker chooses an entire alternative by roll ID, not the best dice
   from both. Preserve alternatives and the chosen ID even on a tie.

**Checks.** With disadvantage, `[8,17]` and a replacement of 8 by 2 result in
`[2,17]` and a total of 9 with +7. Replacing a foreign die fails before spending.
Reloading a pending selection must not draw again. Advantage and disadvantage
together yield one die. Critical weapon dice can double without doubling bonuses.
Compare [turn cases](../decisions/resolution/turn-cases.yaml) and the
[fighter audit](../decisions/resolution/level-five.md).

**Open.** Competing replacements, secret rolls and human-supplied physical dice.
The example limit of one replacement per draw is proposed, not a universal rule.

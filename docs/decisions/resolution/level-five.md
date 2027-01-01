# Level-five fighters: where the model holds and where it breaks

Draft 9 · 2026-12-31 · [#1](https://github.com/dilling/dragonblood/issues/1) · design evidence, not system certification or agreed release scope.

[Progression cases](progression.md) distinguish automatic gains from build choices and current resource balances.

Read [Branna](encounter.yaml) and [the sentry](pathfinder.yaml) side by side. Both swing greatswords. Compare **two separately issued attacks for one action**, **one attack for two actions**, or **one attack for a reaction**. Counting command calls cannot determine costs, number of rolls or how many attacks count toward a penalty. Each ruleset makes those decisions at the call site. The engine supplies neither an Attack action nor a d20 success rule.

## Why bring back named rolls?

In `~/repos/chatdnd` at `463445c`, [rolls.yml](https://github.com/dilling/chatdnd/blob/463445c/rolls.yml) repeats the advantage expression, and [merge_roll_definition](https://github.com/dilling/chatdnd/blob/463445c/packages/chatdnd_engine/src/command_runtime.rs#L4139) combines lists but allows an expression replacement. The user’s iCloud `ChatDND/Roll Primitive.md` and `Interrupts.md` (historical, consulted 2026-12-31) call for one understandable roll after collecting modifiers and for choosing between weapon rolls. Draft 4 lost that reuse by putting the dice directly in each command.

**Proposal:** keep named and inline rolls. Give a named plan typed inputs rather than access to a parent's local variable named `attack`. A preview should explain the plan before drawing; a receipt should show the sources and individual results afterward.

| Decision | Example | Not equivalent to |
|---|---|---|
| Select a die | Advantage plus disadvantage yields one d20. Advantage alone keeps the higher of two. | Rolling twice and summing |
| Change dice count | Branna's critical rolls two copies of `2d6`, then adds Strength once. | Doubling the total |
| Choose a complete roll | Savage Attacker offers either whole weapon-dice result, even the lower. | Taking the highest individual dice |
| Interpret a roll | Pathfinder first compares total to DC, then shifts one degree on natural 1 or 20. | Natural 20 always wins |
| Modify a provisional outcome | Tactical Mind adds a new die to the check, preserving the first roll. | Rerolling the first die |

The old arbitrary expression override is intentionally absent. Heroic Inspiration uses an individual die ID and a replacement fact instead. With disadvantage `[8,17]` rerolling the 8 into a 2 **lowers** the selected face to 2. It does not preserve the 8 or replace both dice. See [D20 Tests](https://www.dndbeyond.com/sources/dnd/br-2024/playing-the-game#AdvantageDisadvantage) and [the test vectors](turn-cases.yaml).

## D&D 2024 — Champion 5

[Historical Branna](https://github.com/dilling/chatdnd/blob/463445c/docs/example-level-5-fighter.md) is a build choice, not the rule source. The fixture now uses her **AC 17**, not draft 4's unexplained 19. HP 49 and AC are inputs; it does not derive them from build choices. The guard and scout are test opponents. “Shown” means written in YAML, not executed.

| Rule evidence | Shown | Remaining boundary |
|---|---|---|
| [Fighter](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#FighterClassFeatures), [Attack](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#AttackAction) | Pay once, optionally stow, move, choose a fresh target and draw. Surge funds another Attack but grants no Bonus Action. | Two weapon attacks starting armed. No general hand occupancy, dropped items or unrestricted interleaving. Magic is a payment test only. |
| [Second Wind, Tactical Mind, Tactical Shift](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#FighterClassFeatures) | Three shared uses. Bonus Action heals d10+5, capped; optional 15 ft protected movement. Failed check can improve without triggering healing or movement. Short Rest restores one use, Long Rest all. | `rest` covers only Surge and Second Wind. No complete rest or hit-dice system. |
| [Champion](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#Champion) | Critical threshold 19 on weapons and unarmed strikes. The historical sheet omitted optional half-Speed movement after scoring a critical. It can happen outside the fighter's turn. | No Initiative or Athletics advantage. A generic Strength check must not automatically get that advantage. |
| [Masteries](https://www.dndbeyond.com/sources/dnd/br-2024/equipment#MasteryProperties) | Greatsword Graze on miss for 4 without damage dice. Flail Sap on hit attaches disadvantage to the target's next Strike, expiring at the source's next turn. | Two of four selected weapon kinds. All fixture attacks use Strike; future spell attacks must also consume Sap. Slow needs a capped speed reduction, Vex a specific attacker-target pair with a next-turn deadline. No mastery swapping or ranged ammunition. |
| [Soldier](https://www.dndbeyond.com/sources/dnd/br-2024/character-origins#Soldier), [Savage Attacker](https://www.dndbeyond.com/sources/dnd/br-2024/feats#SavageAttacker), [damage](https://www.dndbeyond.com/sources/dnd/br-2024/playing-the-game#DamageRolls) | Optional once per **turn**, not once per own turn. Compare two sets of weapon dice; add Strength once. | Draft interpretation: on a critical compare two critical-sized sets. No explicit combined example found. No rider dice. |
| [Human](https://www.dndbeyond.com/sources/dnd/br-2024/character-origins#HumanTraits), [Heroic Inspiration](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#HeroicInspiration) | Long Rest grants one if absent. A chosen die is replaced before selection and bonuses. | The option to pass a duplicate grant to another eligible character isn't modeled. No simultaneous reroll arbitration. |

**Timing assumptions to test:** `critical_hit` is recorded before weapon damage. Movement does not undo the confirmed hit; the next attack checks reach again. A 19 meeting the Champion threshold is treated as a hit even below AC; keep that interpretation visible until adjudicated. Neither interpretation belongs in engine code.

## Pathfinder 2e Remaster — Fighter 5

This is a contrasting fixture, not a complete PC. Assume sword group mastery, Strength +4, ordinary unruned greatsword, no additional adjustments, Vicious Swing **chosen**. [Fighter](https://2e.aonprd.com/Classes.aspx?ID=35) plus [proficiency](https://2e.aonprd.com/Rules.aspx?ID=2279) gives level 5 + master 6 = +11. [Greatsword](https://2e.aonprd.com/Weapons.aspx?ID=379) is non-agile, 1d12. First attack is +15. No level-seven specialization damage.

| Rule evidence | Shown | Remaining boundary |
|---|---|---|
| [Strike](https://2e.aonprd.com/Actions.aspx?ID=2306), [multiple attack penalty](https://2e.aonprd.com/Rules.aspx?ID=2289), [Vicious Swing](https://2e.aonprd.com/Feats.aspx?ID=4775), [subordinate actions](https://2e.aonprd.com/Rules.aspx?ID=2335) | Current penalty uses the previous count. Swing costs two actions and one flourish per round, makes one roll, adds one die and advances count by two even on a miss. | Only these attacks update the counter. A full pack must include other attack-trait checks, agile weapons and the penalty captured by Ready. GM declares round and turn boundaries. |
| [Checks](https://2e.aonprd.com/Rules.aspx?ID=2278), [doubling](https://2e.aonprd.com/Rules.aspx?ID=2307) | Four degrees; natural shift after comparison; double normal damage including Strength. | Further degree adjustments, critical-only benefits, resistances and weaknesses excluded. |
| [Sword](https://2e.aonprd.com/WeaponGroups.aspx), [off-guard](https://2e.aonprd.com/Conditions.aspx?ID=58) | Optional sword critical specialization creates a sourced effect. Multiple instances do not sum. Expires at start of source's next turn. | Both demonstrated Strikes use the penalty; not a complete derived defense or typed stacking system. |
| [Reactive Strike](https://2e.aonprd.com/Actions.aspx?ID=2256), [movement triggers](https://2e.aonprd.com/Rules.aspx?ID=2355), [encounters](https://2e.aonprd.com/Rules.aspx?ID=2421) | A movement reaction consumes neither actions nor attack count and ignores existing penalty. A critical does not itself disrupt Stride. | Assume reaction already available. Manipulate disruption, ranged triggers, and move actions that leave no square are not covered. Zero HP stops walking here; neither fixture models dying. |

## Deterministic examples for the builder

Use fresh setups unless a sequence is specified. Decline unrelated options. These are expected comparisons, not a record of runtime tests.

| Sequence | Required observations |
|---|---|
| Branna hits normally, elects Savage Attacker, rolls `[6,5]` and `[1,2]`, picks second | Damage 7, not 15 or 18. No second offer on the next hit that turn. Resume between roll and selection without drawing again. |
| Branna misses on natural 1; accept Graze | Guard 30 → 26. No damage roll, no Savage Attacker prompt. Same miss by guard: no Graze. |
| Branna at 40 HP, bonus healing face 3; move three squares | 48 HP, two uses, zero Bonus Actions, ordinary movement unchanged. No Opportunity Attack; still resolve a plate crossing. Compare Tactical Mind +3 rescuing total 12 vs DC 15: same resource cost, no heal or move. |
| Two attacks, Surge, two attacks, no movement | Four rolls possible over three issued commands. Undo last Attack restores that action, not Surge. Undo Surge restores Surge. |
| Sentry begins turn, swings at runner AC 23 with face 7, then Strikes with face 17 | First total 22 fails. Second total 22 also fails (+15−10). No damage; actions 0, attacks 3, flourish 0. |
| Fresh sentry turn, Vicious Swing face 18, damage `[5,7]`, accept specialization | Total 33, critical. Damage `(5+7+4)×2 = 32`; runner 65 → 33, effective AC 21. Follow-up face 16 now hits at 21. Effect survives runner's turn and expires on sentry's next turn. |
| Starting runner Strides from `[1,0]` to `[1,1]`; accept reaction, face 8, damage 6 | Hit at 23 despite sentry's two prior attacks. Runner 55 HP; sentry retains attacks 2 and actions 0, loses reaction. Undo Stride restores the whole sequence. |
| Degree subcommand: total 25 vs DC 40 on natural 20; total 31 vs DC 20 on natural 1 | Critical failure improves only to failure; critical success falls only to success. Neither face hardcodes a result. |

## What the second pass changed

**Interleaving:** compare [the first two turn cases](turn-cases.yaml). Each attack, Swap and Move is [independently issued](../../design/commands.md#extra-attack-is-a-separate-issuance). The simplified swap permits one exchange after an armed attack with a follow-up available. It approximates stowing after one attack and drawing before another. **Open:** the 2024 rule allows one equip or unequip per attack; this probe does not enforce exact timing if Branna swaps and never attacks again. Do not infer unrestricted swaps or require the second attack to complete the first.

**Intrinsic versus equipped commands:** the `character` trait grants Unarmed Attack at all times, not only after a weapon disappears. Equipping a greatsword adds Greatsword Attack. Drawing for the first weapon attack remains a separate equipment question, not a prerequisite for an unarmed strike.

* [D&D Unarmed Strike](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#UnarmedStrike): damage option only. Branna attacks at +7, deals 5 without rolling weapon dice and can use Extra Attack. No Graze or Savage Attacker. Try an independently issued unarmed follow-up with the sword still equipped. Grapple and Shove remain outside this example.
* [PF unarmed attacks](https://2e.aonprd.com/Rules.aspx?ID=2191) use [fist statistics](https://2e.aonprd.com/Weapons.aspx?ID=356) for a kick here. The level-five sentry is expert with unarmed attacks (+9), not master from sword proficiency. After a sword Strike, an unarmed Strike uses +4 Strength +9 proficiency −4 agile penalty = +9. Against AC 23, face 14 hits for d4+4. A third greatsword Strike uses −10. No sword specialization on an unarmed critical. Nonlethal knockout, Dexterity selection and unarmed reaction choices aren't modeled.

**Sap:** after `change_weapon`, begin the guard's turn and strike Branna. On faces `[18,4]`, keep 4, add 4 and miss AC 17. The next Strike has no Sap. Instead, begin Branna's turn before the guard attacks: the effect expires unused. A check against the guard, a miss with the flail or a different actor's attack must not consume or create Sap. Undo the triggering command to restore the exact instance.

**Restricted payment:** keep `surge_action` distinct from the ordinary `action`. Prefer it for Attack when both are present; only the ordinary counter funds `magic_probe`. This preserves the option to use Magic later. The fixture assumes actions are only spendable on the actor's turn and clears unused credit on next turn entry. `begin_turn` cannot create credit. This approach is deliberately local: do not add a general payment solver until more overlapping restrictions justify it. `magic_probe` is a test-only command, not a spell or an assertion that Branna can cast one.

**Verification:** `turn-cases.yaml` contains hand-authored expected observations, not a second rules language. `given` overrides initial values, `probe` adds a test definition and grant. Command and item names select the unique matching grant or instance in these examples; send resolved IDs to the engine. `die_index` names a die by displayed position only for the test. `main_hand` abbreviates the equipped slot. Replay every case with a reload at each prompt, then undo and redo. Compare the exact final states, grant sources, prompt order and dice histories; redo must request no new input.

These examples do not establish full game support. In particular, spells, sustained effects, multi-target responses, build validation, simultaneous choices and non-fighter class interactions remain untested. No new implementation scope is implied.

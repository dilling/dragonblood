# Level-five fighters: where the model holds and where it breaks

Draft 5 · 2026-12-31 · [#1](https://github.com/dilling/dragonblood/issues/1) · design evidence, not system certification or agreed release scope.

Read [Branna](encounter.yaml) and [the sentry](pathfinder.yaml) side by side. Both swing greatswords. One command can buy **two attacks for one action**, **one attack for two actions**, or **one attack for a reaction**. Counting command calls cannot determine costs, number of rolls or how many attacks count toward a penalty. Each ruleset makes those decisions at the call site. The engine supplies neither an Attack action nor a d20 success rule.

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

The old arbitrary expression override is intentionally absent. Before adding it back, try replacing a specific die after a roll (Heroic Inspiration). The current plan cannot express that cleanly. This is a genuine gap, not an invitation to embed scripts.

## D&D 2024 — Champion 5

[Historical Branna](https://github.com/dilling/chatdnd/blob/463445c/docs/example-level-5-fighter.md) is a build choice, not the rule source. The fixture now uses her **AC 17**, not draft 4's unexplained 19. HP 49 and AC are inputs; it does not derive them from build choices. The guard and scout are test opponents. “Shown” means written in YAML, not executed.

| Rule evidence | Shown | Remaining boundary |
|---|---|---|
| [Fighter](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#FighterClassFeatures), [Attack](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#AttackAction) | Pay once, choose targets independently, stop after one. Surge can fund another Attack but grants no Bonus Action. | A plain action counter cannot exclude Magic from Surge once Magic exists. No ordinary move or weapon swap between attacks. |
| [Second Wind, Tactical Mind, Tactical Shift](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#FighterClassFeatures) | Three shared uses. Bonus Action heals d10+5, capped; optional 15 ft protected movement. Failed check can improve without triggering healing or movement. Short Rest restores one use, Long Rest all. | `rest` covers only Surge and Second Wind. No complete rest or hit-dice system. |
| [Champion](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#Champion) | Critical threshold 19 on weapon attacks. The historical sheet omitted optional half-Speed movement after scoring a critical. It can happen outside the fighter's turn. | No unarmed strikes, Initiative or Athletics advantage. A generic Strength check must not automatically get that advantage. |
| [Masteries](https://www.dndbeyond.com/sources/dnd/br-2024/equipment#MasteryProperties) | Branna, not every greatsword user, may Graze on a miss for 4 without damage dice. | Four selected weapon kinds at this level. Sap needs next-attack consumption, Slow a capped speed reduction, Vex a specific attacker-target pair with a next-turn deadline. No mastery swapping or ranged ammunition. |
| [Soldier](https://www.dndbeyond.com/sources/dnd/br-2024/character-origins#Soldier), [Savage Attacker](https://www.dndbeyond.com/sources/dnd/br-2024/feats#SavageAttacker), [damage](https://www.dndbeyond.com/sources/dnd/br-2024/playing-the-game#DamageRolls) | Optional once per **turn**, not once per own turn. Compare two sets of weapon dice; add Strength once. | Draft interpretation: on a critical compare two critical-sized sets. No explicit combined example found. No rider dice. |
| [Human](https://www.dndbeyond.com/sources/dnd/br-2024/character-origins#HumanTraits), [Heroic Inspiration](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#HeroicInspiration) | Not modeled. | Long Rest grant and immediate forced replacement of one chosen die require die identity, not just `total`. |

**Timing assumptions to test:** `critical_hit` is recorded before weapon damage. Movement does not undo the confirmed hit; the next attack checks reach again. A 19 meeting the Champion threshold is treated as a hit even below AC; keep that interpretation visible until adjudicated. Neither interpretation belongs in engine code.

## Pathfinder 2e Remaster — Fighter 5

This is a contrasting fixture, not a complete PC. Assume sword group mastery, Strength +4, ordinary unruned greatsword, no additional adjustments, Vicious Swing **chosen**. [Fighter](https://2e.aonprd.com/Classes.aspx?ID=35) plus [proficiency](https://2e.aonprd.com/Rules.aspx?ID=2279) gives level 5 + master 6 = +11. [Greatsword](https://2e.aonprd.com/Weapons.aspx?ID=379) is non-agile, 1d12. First attack is +15. No level-seven specialization damage.

| Rule evidence | Shown | Remaining boundary |
|---|---|---|
| [Strike](https://2e.aonprd.com/Actions.aspx?ID=2306), [multiple attack penalty](https://2e.aonprd.com/Rules.aspx?ID=2289), [Vicious Swing](https://2e.aonprd.com/Feats.aspx?ID=4775), [subordinate actions](https://2e.aonprd.com/Rules.aspx?ID=2335) | Current penalty uses the previous count. Swing costs two actions and one flourish per round, makes one roll, adds one die and advances count by two even on a miss. | Only these attacks update the counter. A full pack must include other attack-trait checks, agile weapons and the penalty captured by Ready. GM declares round and turn boundaries. |
| [Checks](https://2e.aonprd.com/Rules.aspx?ID=2278), [doubling](https://2e.aonprd.com/Rules.aspx?ID=2307) | Four degrees; natural shift after comparison; double normal damage including Strength. | Further degree adjustments, critical-only benefits, resistances and weaknesses excluded. |
| [Sword](https://2e.aonprd.com/WeaponGroups.aspx), [off-guard](https://2e.aonprd.com/Conditions.aspx?ID=58) | Optional critical specialization creates a sourced effect. Multiple instances do not sum. Expires at start of source's next turn. | Applies only to the demonstrated sword check, not a complete derived defense or typed stacking system. |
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

## Design consequence

The next hard case is **interleaving**, not another bonus formula. A second target prompt cannot represent “hit, walk around a corner, switch weapons, strike again.” Prefer keeping the attack allowance inside the root command and offering bounded calls to already-granted moves between strikes. Test this against cancellation, stale equipment and command undo before making it part of the language. The alternative, a persisted remaining-attack grant across independent commands, makes the intervening movement separately undoable. That is a product tradeoff, not an established rule of this engine.

These examples do not establish full game support. In particular, spells, sustained effects, multi-target responses, build validation, simultaneous choices and non-fighter class interactions remain untested. No new implementation scope is implied.

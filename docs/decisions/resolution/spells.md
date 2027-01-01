# What does the engine need to know about a spell?

Draft 10 · 2026-12-31 · [Discovery #1](https://github.com/dilling/dragonblood/issues/1) · proposed design, not implementation or a complete spell system.

**Give the actor a command named for the spell.** Open [the courtyard](magic.yaml) at `commands.fireball`, then compare [the Pathfinder sentry encounter](pathfinder.yaml) at the same key. The caller selects an origin and, where allowed, a slot. The definition determines the cost, affected creatures, dice and outcomes. The caller cannot supply a damage formula, saving throw DC or arbitrary list of Fireball victims.

| Actor-facing command | What the caller chooses | What the rules supply |
|---|---|---|
| Vale: `fireball(center, slot)` | A cell and a legal slot, 3 or 4 here | One action, one slot, one slot expenditure permitted this turn; 8d6 or 9d6, Dexterity saves |
| Mira: `bless(targets)` | One to three distinct creatures | One action, first-level slot, one continuing effect linked to all recipients |
| Pathfinder mage: `fireball(origin)` | A corner | Two actions, one prepared rank-3 use, 6d6 and a basic Reflex save using the fighter's existing `degree` command |

There is no universal `cast(spell_id, …)` in the engine. A ruleset may later factor out common casting steps or bind a prepared variant through an ordinary grant. Avoid dispatching to arbitrary command names supplied as input. Preparation is a source of authority; payment is a prerequisite. The fixtures grant already-prepared spells directly and do not yet model preparation changes.

## The decisive case: Bless and Fireball

Mira blesses herself and Tor. Vale catches both in Fireball. If the engine applies damage to Mira immediately after her save, she could lose concentration **before Tor makes a simultaneous save**. Reversing the order of entities could then change Tor's survival. That's a modeling bug.

The command instead rolls damage once, collects all initial saves and amounts, then applies those amounts. The concentration check is a **new** save caused by taking damage. It does not retroactively alter any collected result. The ruleset decides where collection ends; the engine need not recognize simultaneous saves.

This reuses a good idea from the old [initiative command](https://github.com/dilling/chatdnd/blob/463445c/commands.yml#L1-L26). The historical user-supplied iCloud note `ChatDND/Interrupts.md` (consulted 2026-12-31) also anticipated multiple saving throws. Unlike initiative's actor switch, the caster stays the commanding actor. Each `roller` identifies the creature making that roll. Serialized prompts are sufficient here; concurrent replies are unproven.

### Small additions to the command language

* `entities` as an input type is a bounded list of distinct existing entity references. Reject duplicates rather than silently spending fewer selections. `all(list, predicate)` binds `candidate`, reads only, and is true for an empty list; Bless separately enforces its minimum. `string` is a literal data type, not executable text. `kind` is a ruleset value.
* `for_each` evaluates the input collection and `where` membership once from the current working state. `entities` as a collection enumerates the board's entities by stable ID. Ordered inputs retain order. Charge inspected entries against the root budget. Each iteration binds `as` in a fresh scope, retaining the parent actor and immutable outer locals. No hidden actor or permission changes.
* Optional `collect` emits one immutable record per completed iteration using that iteration's locals. Bind the ordered list in the parent only after all iterations succeed. The list captures amounts by value and entities by ID. In these examples the first pass rolls and records outcomes but never applies damage. The second pass does not test range again. General loops are sequential, **not** automatically simultaneous.
* A pause retains the chosen membership, current index, collected rows, issued dice IDs and pending response. An invalid answer leaves the prompt intact. A missing referenced entity or exceeded limit aborts the staged root, never a partial cast. No legal targets inside a valid Fireball area is different from invalid input: the cast still spends its cost.
* `attach` may name one exclusive `slot` on its owner and capture typed `data` on the effect instance. `occupied(owner, 'name')` tests it. `detach` removes exactly the current instance from that owner's slot; empty is a no-op. Reject attachment into an occupied slot. Do not replace implicitly: a rule may end its previous effect at a different time from starting its successor. Each removal records the removed ID. Expiration must never remove a newer occupant by mistake.
* Here `blessed` is **one instance on Mira**, not three independent copies. Its `effect.recipients` and `effect.expires_at` are fixed at attachment. `args.subject` identifies each beneficiary. Leaving casting range does not drop an existing recipient. Validate captured names and types at definition activation. The same pattern can represent an aura's source, but an aura would normally check current distance rather than capture recipients.
* `concentration` is a ruleset-chosen exclusive slot. It is unrelated to expendable spell slots. Recasting Bless first validates targets and payment, then ends the prior link at casting start. On a successful cast, attach a fresh instance. An invalid request cannot end concentration. An **interrupted but legally started** cast is a distinct game outcome, not a validation error; neither example yet implements counterspelling.

### Board assumptions

Use the clear square board, five feet per cell, one cell per creature. In the courtyard a `cell` is the selected center. Use the existing maximum-axis distance; the radius-four footprint is a **fixture approximation**, not a general sphere template. `has(hp)` distinguishes creatures from the statue here, not generally.

Pathfinder uses a `corner` at a grid intersection. For this fixture, cell `[x,y]` spans `[x,x+1] × [y,y+1]`. For each axis take the larger absolute distance to the two cell edges from the corner. For resulting spans `a,b`, `distance(..., 'alternating')` uses `max(a,b) + floor(min(a,b)/2)`. The geometry is an explicit test convention; do not assume the far-edge convention is authoritative for casting range or all boundary squares. The test creatures are clearly inside or outside. No terrain, line of effect, cover, elevations or multi-cell tokens.

## Worked checks, not runtime evidence

Use fresh fixtures. Faces below are keyed to the roller, not to arrival order.

1. **Legality.** Mira's `bless([mira, tor])` leaves one first-level slot, zero actions, zero slot allowance and one effect. Reject repeated IDs, the statue, missing or out-of-range recipients and a fourth target before spending. If another action is supplied on the same turn the exhausted slot allowance still blocks recasting.
2. **Simultaneous saves.** GM begins Vale's turn. `fireball([0,0], 3)` draws `[4,4,4,4,3,3,3,2]` **once** for 27. Mira's save is `8 + 2 + 2 = 12`, a failure. Tor's is `11 + 1 + 3 = 15`, passing only with Bless. Freeze 27 and 13 damage. Neither Vale nor the statue rolls.
3. **Concentration.** Mira takes 27. DC is 13. Bless still applies to her own Constitution save: `7 + 3 + 2 = 12`, so the effect ends. Mira ends at 13 HP, Tor at 27. Repeat with reversed processing order and the same per-roller inputs: identical HP and no remaining Bless. With a Constitution face of 8 instead, the effect survives. No check for zero damage.
4. **History.** Undo Vale's command: both targets return to 40 HP, the original linked effect is back, Vale has two third-level slots and one action. The preceding turn change and Bless remain. Redo needs no dice or new decisions. Recover mid-save without repeating earlier rolls or consuming another slot.
5. **Duration and replacement.** In a separate run, end concentration voluntarily with no action cost, or start a legal second Bless on Mira's next turn selecting only Tor. Old recipients lose the old link. With uninterrupted duration, the fixture expires it after Mira starts ten more turns. This assumes regular six-second rounds; skipped turns and real time are not modeled.
6. **Different system.** In Pathfinder begin the mage's turn and choose corner `[1,0]`. One 6d6 roll totaling 21, e.g. `[1,2,3,4,5,6]`. Runner rolls `11+10=21` against DC 21: 10 damage. Sentry rolls `1+11=12`: failure worsened to critical failure, 42 damage. Final HP 55 and 18; mage has one action and no prepared Fireball. No attack penalty advances. Test critical success separately: sentry `20+11=31` takes zero.

## Evidence and boundaries

* D&D 2024 [Fireball](https://www.dndbeyond.com/sources/dnd/br-2024/spell-descriptions#Fireball), [Bless](https://www.dndbeyond.com/sources/dnd/br-2024/spell-descriptions#Bless), [one damage roll and half damage](https://www.dndbeyond.com/sources/dnd/br-2024/playing-the-game#DamageRolls), [one slot per turn](https://www.dndbeyond.com/sources/dnd/br-2024/spells), [Concentration](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary#Concentration). The damage DC uses `min(30, max(10, floor(damage/2)))`. Assume components available. No resistance, temporary HP, independently caused incapacitation, ignition or reaction casting. Zero HP stands in for incapacitation. The Bless attack predicate is present but this fixture only exercises saves. Two different casters blessing the same target would require a non-stacking rule before combining their bonuses.
* Pathfinder Remaster [Fireball](https://2e.aonprd.com/Spells.aspx?ID=1530), [basic saves](https://2e.aonprd.com/Rules.aspx?ID=2297), [damage](https://2e.aonprd.com/Rules.aspx?ID=2307), [areas](https://2e.aonprd.com/Rules.aspx?ID=2384), [diagonals](https://2e.aonprd.com/Rules.aspx?ID=2355). The shared damage draw is the fixture's resolution choice. No heightening, special defenses, or disruption of a manipulate action. The mage starts outside the sentry's reach. Pathfinder's Concentrate trait is not D&D's ongoing concentration.

**Next pressure test:** reuse Bless in the fighter encounter. `strike` currently rolls directly rather than delegating to the courtyard's test command. Establish a shared roll path for attacks and saves before claiming the bonus naturally composes. Separately, try two simultaneous sources of the same effect. Neither gap calls for a privileged spell interpreter.

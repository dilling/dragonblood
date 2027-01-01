# Mixed Gatehouse: one public caller, one Strike

## Player trace

Branna starts at `[1,0]`, with 49 HP, 2 attacks and 30 movement. Guard starts
at `[0,0]`, with 30 HP, defense 15, reach 1 and one reaction. Branna owns the
greatsword in hand (`branna:0`) and a flail (`branna:1`). Guard has a different
greatsword (`guard:0`), which Branna can neither equip nor attack with.

| Branna's hand | What discovery shows |
| --- | --- |
| Greatsword `branna:0` | Actor grants **Attack** and **Move**; intrinsic **Unarmed Attack**, **Equip** (disabled: hand occupied), **Stow**; **Greatsword Attack** from `branna:0`. Flail Attack is absent. |
| Empty after Stow | Attack, Move and intrinsic Unarmed remain. Equip offers exactly Branna's two owned copies. Stow is disabled (empty hand); neither weapon attack is granted. |
| Flail `branna:1` after Equip | **Flail Attack** from `branna:1` replaces Greatsword Attack. Attack, Move and intrinsic Unarmed remain. Stow is usable; Equip is disabled again. |

The targeted choices in this trial are Branna, Guard and Scout. Move is
different: it explicitly asks for an ordered list of destination squares, not
an empty choice list. Supply the destinations without the starting square;
the engine checks the whole route's contiguity and starting movement balance
before crossing or prompting.

| Issuance | Choice, cost and observed result |
| --- | --- |
| **1. Greatsword Attack** | Branna chooses Guard from discovery. Spend one attack (2 → 1). `branna:0` is bound by its grant, not the player. The receipt records Branna calling `strike` on Guard. d20 face 8 + 7 = 15 hits; d12 face 9 + 4 = 13 damage. Guard HP 30 → **17**. |
| **2. Stow** | Branna stows `branna:0`; no draw or resource spend. |
| **3. Equip** | Branna chooses Flail `branna:1` from her owned picks, equipping it in `main_hand`; no draw or resource spend. |
| **4. Flail Attack** | Branna chooses Guard. Spend the remaining attack (1 → 0). `branna:1` is bound. Branna calls `strike` on Guard, again hits with 15, and deals d8 face 5 + 4 = 9. Guard HP 17 → **8**. Attack, Flail Attack and Unarmed are now disabled for cost, not absent; Move is still usable. |
| **5. Move** | Branna chooses `[1,1] → [2,1] → [3,1]`. Pay 5 movement per completed crossing (30 → 15). Before the second crossing, Guard accepts the opportunity attack. Guard's existing feature spends his reaction (1 → 0) and calls **the same** `strike` on Branna. d20 face 13 + 4 = 17 hits; d6 face 5 + 2 = 7 damage. Branna HP 49 → **42**. This feature uses Guard's native die, not Guard's held sword, and spends no regular attack. |

**Undo once:** Branna returns to `[1,0]`, 49 HP and 30 movement; Guard gets
his reaction back. Guard stays at 8 HP, Branna's flail stays equipped, and
both attacks stay spent. The reaction and all crossings were one Move
issuance; the other four roots remain. Redo reproduces the recorded events
without another prompt or draw. Neither actor discovers a Strike grant;
trying to issue Strike by its identifier is rejected.

From the same Gatehouse starting state, the same consumer also issues the
original **Attack** (9 damage) and then trait-granted **Unarmed Attack** (d4
face 3 for 3 damage). Both spend an attack; the greatsword stays equipped and
doesn't supply either die.

### Edit one definition, repeat the same choices

The edit probe loads a new game from a disposable copy of the YAML text
with only Strike's damage roll changed from `bonus: self.damage_bonus` to
`bonus: 0`. Everything else, including the input selections and die faces,
is the same. Both equipped attacks and the nested defender reaction change:

| Observable | Before | After the one edit |
| --- | ---: | ---: |
| Greatsword damage / Guard HP | 13 / 17 | 9 / 21 |
| Flail damage / Guard HP | 9 / 8 | 5 / 16 |
| Guard's reaction damage / Branna HP | 7 / 42 | 5 / 44 |

The hit rolls, route and all costs are unchanged. This is a fresh YAML load,
not a live definition edit or a rewrite of prior facts.

## Reproduce on the candidate

From the root of a clean checkout at the candidate SHA, with
[Blood 0.0.30](../../README.md#native-blood-workspace) on `PATH`:

```sh
blood --version
blood pkg graph
blood check
blood lint
git diff --check
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native .)
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native . -k 'mixed Gatehouse')
(cd packages/ruleset && BLOOD_NO_VERDICT_CACHE=1 blood test --engine native . -k 'one Strike edit' --show-output)
```

Expect 32/32 overall, 8/8 mixed, and 1/1 with ordered receipt facts, catalogs,
HP, uses, coordinates and hand for the baseline/edit trace. The
[mixed probes](mixed_gatehouse_tests.blood) can be selected individually:

| `-k` substring | What it isolates |
| --- | --- |
| `baseline outcomes and fresh prefix replay` | One live encounter and semantic catalogs for three actors. Fresh load/replay of each of six boundaries, full undo/redo, slot facts, and baseline HP. Deliberately insensitive to which command ID performed an otherwise equivalent Strike. |
| `invoke the same Strike` | Both Branna weapon receipts record `Called(strike)`; Move records Guard's `Called(strike)` after the choice and reaction debit, before the exit crossing. |
| `one Strike edit` | Re-run the same choices and faces after editing only Strike; compare damage and actual HP on both sides. |
| `original Attack and ordinary Unarmed` | Catalog coverage, route metadata, and real submissions of the original Attack and ordinary trait grant with a sword still held. |
| `display labels do not select` | Rename Attack, remove Move's label, add a label to the called Strike and rename the route argument. The same caller submits and gets identical receipts. |
| `malformed noncontiguous and unaffordable routes` | Wrong name/type, missing argument, empty path, invalid tail and over-budget contiguous path rejected before callbacks; preserve projection, prefix, revision and redo. |
| `direct ungranted Strike` | Knowing the command identifier does not grant direct issuance; no changes or loss of redo. |
| `restored staleness and current exact-copy authority` | A current request from the stowed copy fails even with the flail equipped. An old request then fails by revision when the exact sword returns. A foreign grant, forged weapon argument and unknown target fail; no draw or history changes, and redo survives. |

The [generic request builder](discovery_consumer_tests.blood) has no definition
access or fixture constants. The test observer supplies user selections
(including destination squares), face values and choice responses. It doesn't
use a positional or weapon-specific issuance API. The same builder is used in
the [equipment and maintenance regressions](README.md#run-the-discovery-round-trip),
including the maintenance command **and** argument rename.

## Run the negative controls

Requires Python 3 with the standard library, git, tar, and the same Blood
toolchain. The [runner](verify-mixed-controls.py) archives the specified commit
into a separate temporary directory per mutation, changes only the documented
site(s), runs `blood check` and runs uncached native tests there. It never
modifies the checkout. The optional `--logs` directory receives each command's
actual output. Each fault must yield an executed failing probe, not a refused,
uncompiled, skipped or missing test.

```sh
sha=$(git rev-parse HEAD)
python3 packages/ruleset/verify-mixed-controls.py --logs /path/to/evidence "$sha"
# Or run just the disconnected control:
python3 packages/ruleset/verify-mixed-controls.py "$sha" copy-strike
```

| Control | Mutation and expected discriminator |
| --- | --- |
| `omit-attack`, `omit-move`, `omit-trait` | Suppress only the Attack, Move or Unarmed discovery row, respectively; live grant authorization is unchanged. Catalog probe fails on the missing option. |
| `hide-route`, `finite-route` | Drop the route input or describe it as a finite empty list. Catalog probe fails on the required destination-square input schema. |
| `reject-equipped-resolve`, `reject-trait-resolve` | Refuse ordinary named-target resolve bodies for one grant source at load. Runtime definition load in the catalog probe fails; compiler check passes. |
| `label-mode` | A `Shared ` display label selects the wrong parser. Label probe fails only when the label is added to Strike in the second load. |
| `copy-strike` | Add identical `weapon_strike` and point only the two equipment commands to the copy. M1 and #30 remain 24/24; mixed baseline HP and all mixed replay/navigation checks remain green. The call-identity probe fails on `weapon_strike`, and the single-edit probe fails: Guard still ends at 8 HP while Branna changes to 44 HP. |
| `hardcode-argument` | Force the caller to send `tank`. The original maintenance load accepts it, the renamed `vessel` load rejects it. |
| `allow-direct-strike` | Remove the actor grant check in the positional adapter. Direct ungranted Strike succeeds and the rejection probe fails. |
| `allow-stale`, `ignore-current-source`, `ignore-handle-actor` | Lose freshness, exact live source or handle actor validation, respectively. The matching authority probes detect forbidden draw/issuance, with staleness independently tested after restoring the same copy. |
| `allow-foreign-item`, `allow-extra-argument`, `ignore-disabled` | Admit a foreign item, accept a surplus argument or ignore a blocked grant. Matching probes fail on changed projection, unexpected draw or committed prefix. |
| `early-draw`, `erase-redo` | Draw on a stale request or truncate redo before rejecting. The restored-sword probe catches the draw or missing redo. |
| `skip-equip-fact`, `wrong-owned-copy` | Skip the equipment state change during replay or report the first identical copy instead of the bound one. Prefix replay or exact-copy checks fail. |

## Limits

This is one in-memory encounter with a clear grid, one hand and one existing
synchronous defender offer. There is no board query, route enumeration, new
targeting policy, reaction-grant selection, broader resources/context, UI or
persistence. Catalog checks are bounded: ordinary entity choices are the
roster, and dynamic checks are made by the resolver. Replaying ordered facts
does not recreate authority from a cached catalog or recalculate prior rolls.

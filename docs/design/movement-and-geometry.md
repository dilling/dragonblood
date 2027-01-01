# Movement and geometry

**Agreed.** Use a [square grid](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266740784).
The engine resolves a [path one crossing at a time](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269627214),
independent of animation. Games define movement commands, prices, eligibility
and reactions. Distinct commands can produce the same displacement.

**Proposed traversal.** A route is a nonempty ordered list of destination cells
excluding the starting cell. Validate shape, bounds where defined, contiguous
neighbors and known constraints before starting. The clear-board fixtures use
eight neighbors and maximum-axis distance in cells; five feet per square is a
game convention, not an engine unit.

1. Check continuing eligibility and affordability **before offering** a crossing.
   Bind current position as origin. Construct the next `entity_moved` proposal
   with mover, origin, destination and ruleset tags.
2. Resolve [before-features](triggers-and-reactions.md) against that crossing.
3. Recheck origin, continuing eligibility and resources after each reaction
   before any subsequent offer and again before applying the crossing.
   If no longer legal, stop normally. Never teleport from a stale origin.
4. Charge any per-crossing cost and apply movement together. Only an applied
   crossing triggers arrival effects. Resolve them before considering the next
   cell. A cost paid up front by the command is separate.

**Proposed distinction: entry versus continuation.** `requires` admits the
command once. `walk.while` governs each crossing. Reusing the entire original
entry check at every step would test a full route against a shrinking balance.
For example, two steps costing 5 each are affordable with 10 movement. After
the first step, 5 suffices for the remaining step, not for the original route.

The [custom minimum reported in #18](https://github.com/dilling/dragonblood/issues/18)
illustrates the ambiguity. With 30 movement, a minimum of 26 only at entry
permits both steps and a second-step offer. Put the same minimum in `while`
and the first step leaves 25: no second proposal, prompt, payment or roll.
If an accepted reaction instead drops the balance below a continuing minimum,
keep the reaction but do not pay for the prevented crossing. This proposal
does not decide compatibility for the native fixture's reduced syntax.

**Discriminating case.** Defender at `[0,0]`, mover at `[1,0]`, reach one.
Travel via `[1,1]` to `[2,1]`:

| Ruleset command | First crossing | Second crossing |
|---|---|---|
| [D&D Move](../decisions/resolution/encounter.yaml) | Still in reach; no offer. | Leaving reach; offer before departure. |
| [Pathfinder Stride](../decisions/resolution/pathfinder.yaml) | Leaves a threatened square; offer. | No repeat for this feature's `once_per_walk` limit, even if declined. |
| Pathfinder Step | `careful` is not `exposed`; no offer. | A two-cell Step would have been rejected at entry. |

If the guard incapacitates the mover, [no exit is recorded](events.md). If the
mover instead reaches the Gatehouse pressure plate, the after-feature can stop
the *following* crossing, not undo arrival. Neither rule belongs in grid code.

**Open.** Forced movement, terrain costs, occupied cells, large tokens, diagonal
measurement and exact area templates. The [spell geometry examples](../decisions/resolution/spells.md)
use explicit approximations; do not generalize them to all games.

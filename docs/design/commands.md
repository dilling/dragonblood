# Commands

**Agreed.** A [command expresses intent](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269704924).
A definition describes how to resolve it; an issuance binds an actor and inputs;
a call is one invocation inside that resolution. Only the issued root creates an
ordinary undo boundary. A game-specific action is a resource, not another engine
unit. There is [one definition catalog](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270312590),
not public and internal command languages.

**Proposed invocation rules:**

| Entry | Authority | Context |
|---|---|---|
| `issue` | Current grant of the selected actor | Bind trusted source arguments; validate the remaining submitted inputs. |
| `call` | Fixed reference written by the ruleset | No additional grant. Validate the callee's inputs, prerequisites, triggers and costs. Return its result to the caller. |
| `offer` | Prompt to exercise an existing grant inside the root | Re-evaluate eligible sources. Decline or invoke once. Never confer a missing ability. |

An ungranted command is not secret. Knowing its name never grants direct access.
No `issuer` or `internal` marker is needed. Names are not executable values.

```yaml
greatsword_attack:
  label: Greatsword Attack
  inputs: {weapon: item}
  resolve:
    - call: attack
      with: {weapon: weapon}
```

In [Gatehouse](../decisions/resolution/encounter.yaml) the equipped item supplies
`weapon`. The actor sees `greatsword_attack()`; the caller cannot substitute another
weapon. `attack` manages target selection and costs, `strike` resolves an attempt,
and `damage` can also be granted directly to the GM. Composition is delegation,
not inheritance. Optional `weapon` on `attack` allows a deliberate unarmed attack.

**Boundary example.** Attack → Move → Attack issued separately means three undo
units, [as explicitly distinguished here](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271634479).
A guard's triggered strike remains nested under Move.

## Extra Attack is a separate issuance

**[Agreed](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273913651).**
Greatsword Attack → Swap Weapon → Flail Attack are three roots. The first
attack finishes even if Branna never issues another command. Nothing waits
for a second target. Each attack selects its own grant, source, arguments
and target against current state. The sword's dice never need to become the
flail's dice inside a running command.

**Proposed cost example.** In [Gatehouse](../decisions/resolution/encounter.yaml),
spending an Action on an attack with Extra Attack leaves one attack-only
credit, hit or miss. A subsequent attack spends that credit first and cannot
generate another from it. It buys neither Magic nor movement. An opportunity
attack uses a reaction instead and touches neither balance. The credit is usable
only on that turn; clear it on next turn entry. Replay restores the balance
from facts, not a pending command or the number of prior strikes.

In the [turn cases](../decisions/resolution/turn-cases.yaml), undo Flail Attack:
restore the credit and remove Sap, leaving the flail equipped. Undo Swap:
restore the sword, not the guard's lost HP. Undo Greatsword Attack: restore HP
and the Action. A rejected second attack must leave both earlier roots intact.
The limited swap rule is illustrative, not a universal free equipment change.

**Argument-passing alternative under investigation.** Instead of reading
`weapon.damage` in the shared roll, an equipped grant could bind both the
source and the dice for just this invocation:

```yaml
grants:
  - command: greatsword_attack
    with: {weapon: source, damage: 2d6}
```

Forward the typed dice value through the calls that need it. Neither argument
is supplied by the player. A later flail grant binds `1d8` independently.
The [reaction offer](triggers-and-reactions.md#choosing-an-attack-for-a-reaction)
selects that same grant, so there is no need to define the dice again for
reactions. Gatehouse retains the earlier lookup for comparison; this is not
a decision to require item schemas.

**Failure checks.** Reject direct `strike`, forged defaults, extra or missing
inputs, a stale item grant and recursive definitions. Revalidate delegated calls
even when discovery could not predict a dynamic prerequisite. See [resolution](resolution.md).

**Open.** Presentation of several grants with indistinguishable labels and different
sources. Source identity cannot be discarded to resolve that ambiguity.

## Invocation context and costs

**[Agreed direction](https://github.com/dilling/dragonblood/issues/1#issuecomment-8274075836).**
Describe what happened and resolve its implications where they matter.
`opportunity` describes why this attack is happening. It does not name a
resource or instruct the engine to substitute one cost for another. A rule
can use the same fact to determine costs, advantage or other consequences.
In [Gatehouse](../decisions/resolution/encounter.yaml)
the named attacks already converge there. `strike` resolves the attempt. It
does not decide whether the actor was entitled to make one.

**Proposed notation.** `command.tags` describes the definition (e.g. melee);
`context.labels` describes this invocation (e.g. opportunity). Neither is the
display `label`. Use the ordinary expression language to test membership.
Factor the existing turn check and spends into `use_turn_attack`.
Keep its priority (follow-up, Surge, ordinary Action) and create follow-up
credit only when starting a qualifying Attack action. The alternative below
uses the same command primitives. This is a sketch of the relevant branches,
not a replacement fixture.

```yaml
attack:
  requires: self.hp > 0 and adjacent(self, target)
  resolve:
    - if: "'opportunity' in context.labels"
      then:
        - spend: self.reactions
          amount: 1
      else:
        - call: use_turn_attack
          with: {extra: extra}
    - call: strike
      with: {target: target, weapon: weapon}
```

Shown for an armed attack. Retain source and target checks; unarmed omits
`weapon`. Resolve target choice before spending. The ordinary turn restriction
belongs to `use_turn_attack`, not the wrapper or the shared legality check.
Keep `extra` as the feature-adjusted default on `attack`. No reaction can
generate or consume that credit. A miss still consumes the resource.

### Label propagation

**[Agreed](https://github.com/dilling/dragonblood/issues/1#issuecomment-8274394795).**
Each direct `call` automatically inherits the caller's invocation labels.
Returning restores the caller's context. Independent issuances and `before`
or `after` handlers for commands or events start fresh, even for the same actor.
This rule applies to labels, not arguments, local variables, tags or grants.

The [offer](triggers-and-reactions.md#choosing-an-attack-for-a-reaction)
supplies `opportunity` and fixes the mover as target. The chosen grant retains
its own source and dice. Greatsword Attack → Attack → Strike → Damage all see
`opportunity` without a `with` entry for it. A [handler can observe the labels without inheriting them](triggers-and-reactions.md#observing-a-command-is-not-calling-it).
A client cannot add labels to change eligibility.

**Check:** From a Strike handler start a counterattack labeled `counterattack`.
Its delegated Strike sees `counterattack` but not `opportunity`. Resume the
original attack: its Damage sees `opportunity` but not `counterattack`. Move
resumes with neither. Undo Move still reverses both attacks.

**Discriminating check.** Give a defender a trait that waives the reaction
cost of an opportunity attack. The attack is still an opportunity attack.
Conversely, a different reaction that spends the same resource must not
trigger an opportunity-only bonus. For the waiver, change both the offer's
affordability check and the spend, preferably using one shared expression.
Never infer the circumstance from a debit.

| Case | What must happen |
|---|---|
| Hypothetical charged blade costs one charge per attempt | Put the charge outside the action/reaction branch. A reaction still needs a charge. With none, exclude the blade but retain a legal unarmed choice. |
| A special grant permits an attempt without an Action | Its explicitly authorized branch can omit a spend. It does not erase the blade charge. A truly costless command needs no cost branch at all. |
| [Fireball](../decisions/resolution/magic.yaml) | An alternative to spending the Action would not waive either the spell slot or per-turn slot allowance. Waiving either needs its own explicit rule. |
| [Vicious Swing](../decisions/resolution/pathfinder.yaml) | Sharing `strike` does not opt this two-action, one-flourish activity into an offer for a single Strike. Do not discover attacks by walking descendants. |

**Discovery and failure.** Check the selected branch and common requirements
against the same working state. For known costs on the same balance, check
their combined demand before drawing. Never execute arbitrary effects to
populate a menu. If a later choice determines a cost, surface the unresolved
condition. Revalidate before commitment; a failed spend cannot leave a partial
debit. A declined offer spends nothing. Trace which branch ran; replay the
concrete debits, not the branch. Undoing Move restores the reaction and any
charge together.

**Open.** Whether distinct attacks need separate command identities or can
use several named grants of `attack`. Neither requires manual label forwarding.

## Can a caller use what it discovers?

**[Agreed direction](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273653605).** A catalog should let a generic caller
construct a request without reading the YAML, inspecting private entity state
or maintaining a parallel table of command names and argument conventions.
The [Rust comparison](../decisions/resolution/evidence.md#capability-audit)
shows why a command name and type alone are insufficient.

**Proposed contract.** For each unbound input distinguish its **type**, a way to **find values**, and
whether those values are **currently legal**. A visible entity is not necessarily
a legal target. A finite equipment choice can supply exact candidate references;
a route may require a board query and validation instead of an enumeration.
An unresolved constraint is not an empty choice list. Never expose a hidden
entity simply to explain why it is ineligible. Visibility policy remains open.

Illustrative **discovery output**, not authored YAML or persisted state:

```yaml
actor: branna
revision: 41
grants:
  - id: g17
    command: equip
    source: character
    inputs:
      item:
        type: item
        candidates:
          - {id: i7, label: Greatsword}
          - {id: i9, label: Flail}
```

Here the hand is empty and the example's Equip command fixes the slot. Selecting
Flail submits `item: i9` under grant `g17` at revision 41. After equipping,
rediscover the flail attack: its source is `i9`, but `weapon` is **not** a caller
input. A ruleset may request a target up front or make target selection a later
prompt. Discovery must describe the actual declaration, not invent `target` for
every attack.

**Verification.** Give a test consumer only the public interface, an actor and
the desired choices. Keep fixture-specific assertions separate from request
construction. Rename the supplied item IDs and change declaration order; the
consumer still selects the owned copy. Submit a different actor's copy or
override the bound weapon: reject without facts or cost. Stow and re-equip the
same copy, then retry the old request with a different request ID: its revision
is stale even though the hand looks identical. After undo, compare capabilities
and bound identities, not freshness tokens. See [history](state-and-history.md).

**Open.** Inline choices versus a separate query, dependent inputs, permission
filtering and how to distinguish two copies with the same visible label. The
host may render a menu or agent tool but must not become the rules interpreter.

## Named arguments for people and agents

**[User priority](https://github.com/dilling/dragonblood/issues/1#issuecomment-8274469781),
[qualified by the bow example](https://github.com/dilling/dragonblood/issues/1#issuecomment-8274500443).**
Help an agent express the player's actual intent. Do not offer every entity
for every argument. Do not silently replace a requested target with one that
happens to be in range, either.

**[Agreed direction](https://github.com/dilling/dragonblood/issues/1#issuecomment-8274558566).**
Separate *what can be named here* from *what can succeed now*.
The author chooses which conditions define the argument and which block execution.
This is not a static versus dynamic distinction: ownership can change too.
Use the same expressions in both places. Illustrative command excerpt for a
game where bows can target creatures and the grant binds `reach: 6`:

```yaml
shoot:
  inputs:
    reach: counter
    target:
      type: entity
      where: "'creature' in candidate.traits and candidate != self"
  requires:
    - check: distance(self, target) <= reach
      message: That target is beyond your bow's range.
      argument: target
      details: {distance: "distance(self, target)", maximum: reach, unit: "'cells'"}
```

`where` refines the `entity` shorthand, not a new engine type. Only consider
references the actor may know about. `requires` can still be a bare expression;
the expanded form illustrates a message and safe values for a failed check.
All creatures in this example have positions. Another game may allow shooting
objects. An enemy identity, a range rule and a unit are not engine conventions.

| Visible subject | Can fill `target`? | Current result |
|---|---|---|
| Scout, 6 cells away | Yes | Ready |
| Raider, 9 cells away | Yes | Blocked: 3 cells beyond maximum |
| Door with HP, 2 cells away | No | Outside this command's domain |

Discovery returns the named input, display labels, references and known
blockers **per candidate**. A blocked reference is not an executable option.
A UI can show the reason before selection. If the player asks to shoot the
Raider anyway, return the same reason on submission before consuming an arrow,
spending an action, rolling or committing history. This is neither a miss nor
a malformed request. An example result, rendered by the host:

```yaml
blocked:
  argument: target
  reference: raider
  message: That target is beyond your bow's range.
  details: {distance: 9, maximum: 6, unit: cells}
```

The host can display the message immediately and optionally show the distance
and maximum alongside it. No model call or expression interpretation is needed.
Only disclose permitted details. If all choices are blocked, preserve their
explanations but mark the grant unavailable. An unresolved check is neither
ready nor blocked. Recheck on issue; after movement rediscover at the new
revision. Do not execute an old request just because it now looks possible.

### From discovery to a tool

The [Rust adapter](../decisions/resolution/evidence.md#agent-tool-selection)
generated strict tools. Preserve named arguments and the ability to decline
ambiguous intent. The proposed engine returns provider-independent data; the
host maps a tool to one grant, actor and revision. No game-specific filtering
in the host. For a player-directed **intent** tool, the parameter schema is:

```json
{
  "type": "object",
  "properties": {"target": {"type": "string", "enum": ["scout", "raider"]}},
  "required": ["target"],
  "additionalProperties": false
}
```

Give the model the visible names and readiness alongside the schema. The enum
alone cannot express which option is blocked. For autonomous selection of an
executable action, project only ready choices (`scout`), omitting the tool if
none remain. Neither projection exposes the door, hidden entities, bound
arguments or arbitrary strings as a fallback. Unknown or ambiguous player
intent calls for clarification, not substitution.

**Verification.** Inspect the generated tool **before** any model response.
Rename `target` to `quarry` throughout the declaration: only `quarry` is
accepted. Change the Raider's distance to 6: both projections now allow both
creatures. For [Triage](../decisions/resolution/triage.yaml), expose `patient`
but not the grant-bound `amount`. Never infer a patient from HP alone.

**Open:** exact spelling, [how to present multiple reasons](#explaining-a-blocked-command), and how to narrow
dependent arguments. If `target` depends on a selected `weapon`, independent
enums can admit impossible pairs. Prefer staged choices or valid combinations,
not a claim that the Cartesian product is ready. This is product design,
not an additional requirement for the reduced native demonstration.

## Explaining a blocked command

**[Agreed direction](https://github.com/dilling/dragonblood/issues/1#issuecomment-8274621872).**
A literal `message` is enough to explain a failed prerequisite. The host can
display it directly, even when the request came from an LLM. The result kind
`blocked` tells software what happened; do not parse the prose to decide what
to do. Defer custom reason codes until a consumer needs to distinguish causes
independently of wording.

**Proposed notation.** Keep `requires` as a single boolean expression when a generic
explanation suffices. If authors need distinct explanations, allow an ordered
list. Each entry is either a boolean expression or a `check` with optional
`message`, `argument` and `details`. The list
means short-circuit `and`, not a new expression language.

```yaml
requires: self == turn
```

```yaml
requires:
  - check: self.arrows > 0
    message: You have no arrows left.
  - check: distance(self, target) <= reach
    argument: target
    message: That target is beyond your bow's range.
    details: {distance: "distance(self, target)", maximum: reach, unit: "'cells'"}
```

Here the bow grant binds `reach: 6`. The same value drives the comparison
and explanation. `argument` names a declared input; the engine supplies its
bound reference. Omit it for a command-wide blocker such as missing arrows.
`message` is text, not an interpolated formula. `details` values use ordinary
expressions. Without a safe message the host can say “Shoot is unavailable.”
Neither host nor model should infer a cause by parsing the predicate.

**Proposed: first failure wins.** Check the actor's authority, revision and argument
domain before explaining a specific submission. For a valid selection, use
the same pure checks in discovery and issuance. Stop at the first false check
and evaluate only its details. If a required binding is not yet known during
discovery, leave the dependent result unresolved rather than claiming success.
For a delegated prerequisite, preserve the actual failing reason; do not
require a second copy of its predicate on the wrapper.

| Situation | Expected observation |
|---|---|
| No arrows, Raider 9 cells away | Show “You have no arrows left.” without a model call or range calculation. |
| One arrow, same Raider | Show the range message for `target: raider`, distance 9, maximum 6. The arrow remains. |
| One arrow, Scout at 6 | Ready. Discovery neither spends nor rolls. |
| Stale selection, unknown or undisclosed target | Reject the request without revealing a target-specific blocker. |
| Broken expression or invalid detail binding | A rules error, not a player mistake. Reject invalid declarations before activation; abort staged work on runtime failure. |

This also matters for [Triage](expressions.md#worked-example-triage):

```yaml
requires:
  - self.supplies > 0 and amount > 0
  - check: has(patient.hp) and has(patient.max_hp)
    message: This patient has no complete health record.
  - check: patient.hp < patient.max_hp / 2
    message: This treatment is only for patients below half health.
```

The dummy lacks `max_hp`. Reporting every failing expression would try to
read the very field the guard found missing. A separate list of independent
advisories could be useful later, but must not change prerequisite semantics.
Check names and types even in skipped branches. A blocked attempt consumes
nothing and creates no gameplay facts or undo boundary. Only expose details
safe for the recipient; if the cause is private, give a generic explanation
instead of forwarding internal diagnostics.

## Discovery round trip

**[Agreed native demonstration](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273716622).**
One public consumer, two independent games. Keep existing native encounter
checks passing. The observable behavior is agreed; API spelling and example
values remain illustrative.
See [test data and expected observations](../decisions/resolution/discovery-cases.yaml).
This exercises one slot and finite choices. It does not require a full expression
language, a browser, an agent, a durable store or a complete character builder.

1. **Discover.** Given the selected actor, obtain a revision and that actor's
   grants. Each grant has an actor-scoped handle, label, source identity, named
   unbound inputs with types, and any known blocking reason. A source may be
   displayed but cannot be resubmitted as a bound argument. A hand occupied by
   a weapon disables Equip; an empty hand disables Stow. An absent weapon
   grant is different from a disabled intrinsic grant.
2. **Select.** For this trial return finite, labeled eligible references for
   each required input, inline or through a public query at the same revision.
   `item` selects a particular owned copy; `entity` selects a valid subject.
   An empty required set prevents issuance. Selection uses the returned reference,
   never the label or list index. No hidden information in these test games.
3. **Issue.** Submit the actor, observed revision, selected grant and only
   the requested typed arguments. Recheck freshness, actor, source, ownership,
   bindings, names, types, candidates, prerequisites and costs against current
   state. A catalog is not authorization. Reject mismatches before a draw, spend
   or committed fact. Preserve the existing redo path on rejection.
4. **Observe.** Record equipment changes by stable instance and slot, not by
   current inventory order. After each issuance, undo and redo, discover again.
   Given the same definition and initial identities, replay each committed prefix
   and derive the same capabilities, sources, available values and disabled
   reasons. No new draws or copied catalog snapshots. Compare semantic identity,
   not revision numbers, presentation order or ephemeral request handles.

**Test boundary.** The harness loads YAML, supplies controlled draws and plays
the user by selecting displayed options. It may know expected results. The
request builder can use only public discovery responses and those selections:
no parsing YAML, private state, switch on command names or assumption of a
`target` field. Have the harness rename both the maintenance command and its
argument in a second load. The same consumer must construct the new request.
Dispatching to a separate weapon-specific API or using a fallback positional
target fails this check even if the HP assertions pass.

**Distinguish stale from unauthorized.** Test an obsolete revision with the
original sword restored, then test an invalid source at the *current* revision.
Otherwise one freshness check can mask missing authority checks. In another
run give the guard an identical sword. Branna may not select that copy or
invoke the guard's grant. Submit an extra `weapon` input, a missing target,
a wrong type and an unknown reference separately. None advances history.

## Discovery must compose with existing commands

**[Agreed correction](https://github.com/dilling/dragonblood/issues/29#issuecomment-8274168591).**
Discovery describes the actor's grants from the same catalog used for resolution.
It is not a second kind of command. A display label must not select an interpreter.
An extension must show the old and new behavior working together, not just
pass their test suites separately.

**Gatehouse proof.** Discover the original actor's Attack and Move. For a
route, describe the required input even if no finite list can enumerate it.
In the same encounter, grant ordinary composable commands through a trait
and equipped weapons. Use the generic consumer to attack, stow, equip and
attack again. Show the changed source and the intrinsic unarmed option.
Provoke the defender's reaction during movement. Both the discovered weapon
attack and reaction must call the same authored Strike through ordinary
resolution. Strike remains unavailable for direct issue without a grant.

**Evidence a player can check.** Show the options before and after the swap,
the acting character, source, costs, rolls and consequences of each command,
and what one undo reverses. Change Strike once in YAML and show the change
in both paths with controlled rolls. An omitted grant, copied attack logic
or a special consumer dispatch must fail even if final HP happens to match.
Retain the maintenance rename, authorization, replay and navigation checks.
This does not require a UI or the full proposed reaction and expression syntax.

**Observed at [b3c47e9](https://github.com/dilling/dragonblood/issues/29#issuecomment-8274143344).**
The two native paths shared history but not command resolution. The original
catalog returned no grants for Branna, and a sword could not grant a command
delegating to Strike. Passing the isolated round trip did not establish this
cross-command behavior.

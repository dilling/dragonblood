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
weapon. `attack` manages target selection and payment, `strike` resolves an attempt,
and `damage` can also be granted directly to the GM. Composition is delegation,
not inheritance. Optional `weapon` on `attack` allows a deliberate unarmed attack.

**Boundary example.** Attack → Move → Attack issued separately means three undo
units, [as explicitly distinguished here](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271634479).
An Attack that offers Move between strikes in the [alternate turn cases](../decisions/resolution/turn-cases.yaml)
is one unit. In both, a guard's triggered strike is nested. The command tree, not
the number of actor changes or dice rolls, determines grouping.

**Failure checks.** Reject direct `strike`, forged defaults, extra or missing
inputs, a stale item grant and recursive definitions. Revalidate delegated calls
even when discovery could not predict a dynamic prerequisite. See [resolution](resolution.md).

**Open.** Presentation of several grants with indistinguishable labels and different
sources. Source identity cannot be discarded to resolve that ambiguity.

## Can a caller use what it discovers?

**Proposal, not an API commitment.** A catalog should let a generic caller
construct a request without reading the YAML, inspecting private entity state
or maintaining a parallel table of command names and argument conventions.
The [Rust comparison](../decisions/resolution/evidence.md#capability-audit)
shows why a command name and type alone are insufficient.

For each unbound input distinguish its **type**, a way to **find values**, and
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

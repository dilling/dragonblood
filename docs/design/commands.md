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

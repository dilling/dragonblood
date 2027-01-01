# Expressions

**Agreed direction.** [Constrained expressions](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266740784)
compute values. Commands and effects, not expressions, perform changes, rolls,
questions and calls.

## One expression language

**[Agreed](https://github.com/dilling/dragonblood/issues/1#issuecomment-8273811094).**
Authors learn one syntax and one set of evaluation rules. Discovery, command
prerequisites, candidate filters, derived fields, trait and feature conditions,
roll modifiers, costs, state updates and expiry all use that language. A context
may supply different names or require a particular result type. It cannot change
operator meanings, conversions, rounding, presence tests or error semantics.
In particular:

* `has(path)` tests presence. A field containing `0` or `false` is present.
  Ask `self.uses > 0` to check a balance, not `has(self.uses)`.
* Division preserves the exact quotient until explicitly rounded. A destination
  requiring an integer rejects a fractional result rather than rounding for the
  author. `floor(-1 / 2)` is −1.

**Consistency check.** With the same subject and state, evaluate
`self.hp < self.max_hp / 2` as a derived boolean, a command prerequisite and
a feature condition. All three must be true at 2/5 and false at 2/4. Discovery
and issuance must agree at the same revision. A roll bonus and an integer field
must both reject `5 / 2` and accept `floor(5 / 2)` as 2. An expiry predicate
can observe a later state; that changes its inputs, not the language.

## Authoring and bindings

**Proposed notation.** A declaration key, command reference or label is literal.
`requires`, `when`, input bindings, formulas and right-hand values contain
expressions. YAML quotes protect syntax; quotes *inside* an expression denote
string data. No template interpolation.

```yaml
requires: self == turn and self.hp > 0 and not self.immobilized
when: "has(args.weapon) and 'martial' in args.weapon.tags"
value: min(self.max_hp, self.hp + healing.total)
```

| Binding | Meaning |
|---|---|
| `self` | Current command actor or current feature owner |
| `command.actor`, `args`, `result` | Observed invocation, its effective arguments and its provisional output where available |
| `event`, `effect`, `source` | Proposed/applied event, current effect data, or granting source in the corresponding scope |
| Named input or local | Typed value bound in this invocation; not an implicit lookup in the caller |

Use signed 32-bit integers and nonnegative counters in the examples. Other values
include booleans, strings, entity and item references, cells, routes, dice and
typed collections. Missing is not zero. `has` tests presence without dereferencing
an absent value. `and`, `or` and `if` evaluate only needed branches. Check names
and types in all branches at validation. Derived fields are read-only; reject
dependency cycles and ambiguous shadowing.

Arithmetic precedes comparisons, then boolean composition. Division stays exact
until explicitly rounded; `floor(-1 / 2)` is −1. Reject overflow, zero divisors
and implicit fractional narrowing. Permit bounded pure functions such as `min`,
`max`, `length`, membership, `distance` and `adjacent`. No user-defined loops,
randomness, IO or arbitrary function dispatch. Collection scans count against the
[resolution budget](resolution.md).

**Checks.** An omitted optional weapon safely fails the guarded predicate above.
An unknown weapon property is a validation error, not false. A valid expression
whose runtime divisor becomes zero aborts the root without a partial commit.

## Worked example: triage

**Worked example.** In [this original ruleset](../decisions/resolution/triage.yaml)
a medic can spend one supply to restore [the grant's bound amount](entities-and-traits.md#field-types-and-command-inputs)
(here 1 HP) to a patient with the `living` trait strictly below half
their maximum. Zero HP is a valid treatment target here. This is not a ruling
on death or healing in another game.

```yaml
requires: >
  self.supplies > 0 and amount > 0
  and has(patient.hp) and has(patient.max_hp)
  and patient.hp < patient.max_hp / 2
```

The field declarations say what a field means **when present**, not that every
entity has it. `has(patient.hp)` asks about presence, `patient.hp > 0` about
value. Neither decides what being alive means. A correctly declared field may
be absent on a particular entity. A misspelling such as `has(patient.hip)` is
an invalid definition even in a branch that never runs.

| Candidate | HP / maximum | Eligible at setup? | Why |
|---|---|---|---|
| Ash | 0 / 5 | Yes | Zero is a present counter. |
| Birch | 2 / 5 | Yes | 2 is strictly less than 2½. |
| Cedar | 2 / 4 | No | Exactly half does not qualify. |
| Dummy | 0 / absent | No | The second guard fails before division. |
| Door | 1 / 5 | No | Not a patient despite passing the numerical test. |
| Crate or medic | absent / absent | No | Neither has the `living` trait in this fixture. |

Treat Birch. Record supplies 2 → 1 and HP 2 → 3 under one command.
Rediscovery now offers only Ash. Treat Ash; supplies reach zero. The grant
still exists but the actor cannot pay. Undo twice and rediscover both patients.
Replay the recorded changes, **not** the treatment formula.

### When to reject, exclude or defer

| Situation | Proposed behavior |
|---|---|
| Unknown name, wrong operand type, derived cycle, or writing a derived field | Reject the definition or edit before activation. Check both branches of `if` even though only one executes. |
| Required actor field missing from an initial grant | Reject the binding. Do not invent a zero balance or hide a broken command. |
| Discovery lacks a caller input | Do not treat it as an absent field on a real entity. Bind each candidate for a finite choice; otherwise report the outstanding constraint. |
| A bound candidate fails a predicate | Exclude references outside the [argument domain](commands.md#named-arguments-for-people-and-agents). A situational blocker can remain visible with a reason. If none are ready, retain the grant with a disabled reason. |
| Evaluated path dereferences an absent field without a guard, divides by zero or overflows | Report a rules error, not a false predicate. During discovery do not present a partial candidate set as complete. During resolution abort the staged root. |
| Caller supplies an unknown or ineligible reference | Reject before spending or drawing. A reference is a value, never executable expression text. |

Use the same pure predicate with the same field and argument bindings in
[discovery and issuance](commands.md#discovery-round-trip). Do not spend, draw,
simulate future choices or run triggers just to populate a menu. An operation
inside a command reads the current working projection; don't reuse a derived
value computed before its dependencies changed. A diagnostic should identify
the definition, operation or expression path, failing binding and reason.

### Where rounding belongs

Keep comparison and assignment distinct. With maximum HP 5, the expression
`hp < floor(max_hp / 2)` deliberately excludes Birch. Without `floor`, the
comparison uses the exact ratio. An author may instead write `2 * hp < max_hp`
for these small inputs, but multiplication can overflow for larger values.
`floor((9 - 10) / 2)` is −1, not zero. `floor(27 / 2)` is 13. Writing 13½
to a counter without rounding is invalid. `hp - damage` may be negative even
when both operands are counters; the rule chooses `max(0, hp - damage)` when
it wants a floor of zero. A resource spend instead fails on insufficient funds.

The [Rust comparison](../decisions/resolution/evidence.md#expression-compatibility)
explains why old formulas need semantic review. Retaining fractions is more
expressive than integer-only division but requires bounded intermediate values
and deterministic overflow behavior. Requiring separate ratio comparisons was
rejected in favor of using the ordinary division operator consistently.

**Open.** Concrete numeric representation, intermediate limits, full grammar,
supported collection types and how much optional-field safety to prove before
execution. These examples do not require a general theorem prover.

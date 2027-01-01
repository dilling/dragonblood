# Expressions

**Agreed direction.** [Constrained expressions](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266740784)
compute values. Commands and effects, not expressions, perform changes, rolls,
questions and calls.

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

**Open.** Concrete numeric representation, full grammar, supported collection
types and static proof of optional-field safety.

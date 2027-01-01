# Rulesets and the authoring boundary

**Agreed.** The [complete game definition is editable data](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266740784).
Favor readable YAML and constrained expressions over a programming language.
No Blood scripting is required to author a game. System examples are probes of
expressiveness, not engine modes.

**Proposed document model.** A game has an immutable starting definition revision
and a current revision. A definition names a format, stable ID, fields, formulas,
commands and any required traits, items, rolls and features. `example` supplies an
initial state, not a template to reapply after every edit. A small game omits
unused concepts. A component reference names a declaration in the active game,
not a path to host code.

```yaml
seal_leak:
  label: Seal leak
  inputs: {tank: entity}
  requires: tank.pressure > 0
  resolve:
    - roll: d100
      as: test
    - if: test.face <= self.repair
      then:
        - set: tank.pressure
          value: 0
      else:
        - record: leak_persists
          values: {tank: tank}
```

[Complete station definition](../decisions/resolution/percentile.yaml). The game
chooses roll-under, not the engine. The command describes behavior, the technician
trait grants it, and a tank with no pressure fails its prerequisite.

**Validation.** Parse data without code-loading tags, interpolation, aliases or
implicit includes. Reject duplicate or unknown keys. Resolve references and
check signatures, scope, derived dependencies and trigger phases. Check required
bindings against actual entities before use. Report source pointer, bad value,
expected type or reference and reason. Never activate a partially valid game.
Map order does not decide priority; sequences express ordered operations.

**Open.** External format standardization, authoring across files and forward
compatibility. The [format 1 reference](../decisions/resolution/README.md) is
proposed syntax, not a frozen interchange schema.

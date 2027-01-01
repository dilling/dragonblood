# Game definitions as editable history

**Agreed.** Persist the [complete per-game definition](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266740784),
including its field schema. Human and agent edits travel through the same
validated event boundary. A shared definition change affects future use by
[existing references](items-and-equipment.md), not historical facts. Editing
the original file on disk cannot silently change a running game.

**Proposed activation contract.** An authorized request identifies a game, expected
revision, definition, replacement or targeted changes and any state initialization.
Resolve paths against precisely that revision. In [the station edit](../decisions/resolution/edit.yaml):

```yaml
changes:
  - replace: /commands/seal_leak/resolve/1/if
    value: test.face <= self.repair + 5
  - add: /fields/leaks
    value: counter
initialize:
  coolant: {leaks: 1}
```

1. Check authorization and freshness. `replace` needs an existing target; `add`
   needs an absent key. Preserve unrelated author text on a targeted edit.
2. Validate the whole candidate definition, all references (including triggers),
   current entities, pending instance bindings and effects against the new schema.
   Initialize only absent fields. Never silently discard state, coerce incompatible
   values, replenish balances or reapply starting examples.
3. Commit the immutable resulting definition and concrete migrations together,
   or reject both. Recompute derived values and grants. A filename or patch alone
   is insufficient for recovery.

**Replay check.** With repair 63 and pressure 3, face 65 fails. Activate the
change. The same face now succeeds and pressure becomes 0. Undo the success:
pressure 3, new formula and `leaks: 1` remain. Undo the edit: restore the original
formula and remove the new field. Redo both without rerolling. A stale base, an
invalid reference or negative initial counter must leave both revisions intact.

**Open.** Destructive migrations, schema compatibility across format revisions,
conflict presentation and edits to instances with active effects. A reviewed
replacement state is an alternative to migration scripts. The [pause proposal](state-and-history.md)
does not permit activation mid-command.

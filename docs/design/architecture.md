# Architecture

**Agreed direction.** A reusable [native Blood engine](https://github.com/dilling/dragonblood/issues/1#issuecomment-8271406859)
interprets [game-specific declarative definitions](https://github.com/dilling/dragonblood/issues/1#issuecomment-8266740784).
An engine cannot import a particular ruleset. A ruleset package may consist entirely
of definitions and behavioral tests against the public engine. Neither a human UI
nor an agent is an alternate rules interpreter.

| Owner | Owns | Does not decide |
|---|---|---|
| Engine | Typed bindings, command composition, event application, history boundaries, grid transitions, bounded resolution | What a Fighter is, when a turn ends, whether leaving reach provokes |
| Ruleset | Entity fields, formulas, grants, costs, action economy, features, target eligibility, roll interpretation | Who controls an actor, how data is transported |
| Host | People and permissions, storage and randomness adapters, presentation, routing prompts | Whether a grant is valid, how much damage occurred |

**Proposed execution contract.** Hold the active definition and state at a known
revision. Resolve an authorized request by producing facts and applying them to a
private working projection. Subsequent steps see prior facts. Wait for choices if
needed. Commit one ordered batch or reject without publishing working state.
The public projection at that boundary must also be obtainable by applying the
committed facts without invoking the resolver.

```text
definition + projected state + intent + choices/draws
    → resolve → ordered facts under one root → commit → publish
initial definition + initial state + committed facts through a boundary
    → project → equivalent definition, state and available commands
```

This distinction allows replay after a rule changes. It also means the engine can
explain *which* rule produced an outcome without requiring that rule to run again.
See [event semantics](events.md), [history](state-and-history.md) and the
[host interface](actor-authority.md).

**Verification.** Run the same engine against a square-grid encounter and a
[percentile repair check](../decisions/resolution/percentile.yaml). Changing the
repair rule must not require a new engine binary. Compare projections at every
boundary, not just final HP. Native and any future browser host should agree given
the same definition, choices and draws.

**Open.** Deployment, storage backend, binary interface and cross-version event
encoding. Portability is desirable; a browser runtime is not assumed.

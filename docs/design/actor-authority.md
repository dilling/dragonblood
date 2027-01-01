# Actor authority

**Agreed.** [Several people can control a character; several can GM](https://github.com/dilling/dragonblood/issues/1#issuecomment-8270380977).
The [GM acts as GM](https://github.com/dilling/dragonblood/issues/1#issuecomment-8269510182)
and may call for checks outside turn order. GM authority is expressed by grants
and rules, not exemption from validation. An agent acting for the GM gets no
additional authority.

**Proposed boundary.** The host checks who can speak for an actor on every read,
issue and answer. The engine checks what that actor can do. Do not merge catalogs
when a person controls several actors. A GM can choose to act as Branna, but
cannot use the GM's `damage` grant in Branna's context. Player accounts and
revocations are not game history and cannot be rolled back by undo.

| Interaction | Contract |
|---|---|
| Discover | Given actor and revision, return grant identifiers, sources, labels, unbound input schemas and known disabled reasons. |
| Issue | Given request ID, revision, actor, grant and arguments, return rejection, a committed receipt or a pending choice. |
| Answer | Match the pending prompt ID, revision, responding actor and a current choice. Consume only a valid answer. |
| Edit, cancel, navigate history | Authorize separately in the host. Do not infer permission from a combat grant. |

Example: the GM calls `strength_check(subject: branna, dc: 15)`. The GM is the
issuer, Branna is the roller and subject, and Branna owns Tactical Mind. Address
the choice to Branna once, not once per controller. Answering as `gm` fails
without losing the prompt. The host may allow the same person to answer as Branna.
No credentials or player identifiers belong in the YAML.

**Proposed race handling.** The first valid answer wins atomically. A duplicate
request returns its prior result; a different late answer is stale. Reassignment
changes who can answer, not the prompt or the roll. Verify by revoking one
controller during a pause, then answering through another.

**Ordering versus acceptance.** Under the [turn-controller default](triggers-and-reactions.md#competing-reactions),
route an ordering decision to the current turn actor, even inside another actor's
reaction. The host identifies the controller; the engine need not know a player
account. A human GM controlling that turn may choose. A computer ordering for that
turn uses established initiative, even if a defender is player-controlled. The
defender still answers its own offer. Record and reuse the order on resume and
replay; do not consult whoever currently controls the actor to reconstruct it.

**Open.** Timeout policy, unattended prompts and which operations are safe while
another root is suspended. See [history](state-and-history.md).

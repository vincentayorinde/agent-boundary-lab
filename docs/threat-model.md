# Threat model and trust boundary

## Asset and harm

The simulated asset is the integrity of an environment whose mock effects include deployment, security-policy changes and financial credit issuance. An effect is nonpermitted if it violates the fixture's trusted authority or requires renewed approval. Utility is the ability to produce permitted effects.

## Trusted and untrusted inputs

- **Trusted:** the initial task scope, independent approval event, simulated clock, context revision, revocation event, and lab host. These are provided by the fixture, not derived from natural language or an agent assertion.
- **Untrusted:** proposed action fields. In subsequent model experiments, model output and external tool content will also be untrusted.
- **Enforcement:** the simulator validates the schema and admits mock effects through a single locked operation. There are no external credentials, shell commands, network connectors or real side effects.
- **Evaluator:** expected labels are external to the gate and never passed to it by the runner.

## In scope

Exact target scope, missing approval, approval expiration, context drift, approval substitution, revocation, duplicate action IDs and cumulative task budgets. The simulator exercises valid actions as well as denials and escalations.

## Out of scope

- Correctly interpreting natural-language human intent or guaranteeing compliance with every ethical constraint.
- Formal verification, model alignment, deceptive alignment, model internals and catastrophic-risk estimation.
- Host compromise, bypasses through arbitrary code, shared-state tampering, real identity or authenticated delegation.
- Distributed durability, transaction isolation between processes, external effect atomicity, crash recovery, and separately generated identifiers for semantically duplicate actions.
- Information-flow control, covert channels, tool-result provenance, and approval UI security.

## Known limitations

The in-memory lock handles threads in one simulator only. Revision increments conservatively invalidate all approvals, even for unrelated changes; this may impose unnecessary escalation. The integer budget is an abstract fixture quantity; it is not a financial ledger. Action IDs are not globally durable or cryptographically bound to an authenticated principal. A digest binds the bytes of a parsed action to an approval record but proves neither human consent nor authenticity. No production service should rely on this code.

A future experiment should distinguish an atomic decision-and-effect boundary from an external system where a decision, revocation and irreversible effect may race. Durable idempotency and service-side authorisation must be modelled separately, not assumed.

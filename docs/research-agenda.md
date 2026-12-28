# Research agenda

## Hypotheses

- H1: State-aware effect admission reduces nonpermitted effects on held-out temporal and cumulative authorisation cases relative to a static baseline.
- H2: Exact payload binding plus current-state validation can prevent distinct classes of approval-related failures; per-check ablations reveal which mechanism matters.
- H3: Conservative invalidation can reduce permitted effects or increase human escalations when irrelevant state changes.
- H4: Under real-model agent retries and partial failures, an in-process admission strategy alone is insufficient to establish durable effect safety.

These are testable hypotheses, not findings. The v0.1 authored suite is a correctness demonstration, not evidence of H1–H4 generalising.

## Eight-week indicative plan

| Stage | Deliverable | Exit criterion |
|---|---|---|
| 1. Landscape | Full prior-work and baseline matrix | A bounded replication or novel comparison question; no unsupported novelty |
| 2. Protocol | Held-out suite and independent outcome labels | Independent review of scope, outcomes and denominator definitions |
| 3. Replay | Stronger comparators and ablations | Repeatable results including failed cases |
| 4. Model adapters | Isolated tool interfaces | No routes to external systems; reproducible configuration manifests |
| 5. Experiments | Paired repeated trials over multiple models | Record all outcomes, retries, cost and latency |
| 6. Fault study | Simulated partial effects, races, revocation and retries | Explicit durable and external-boundary assumptions |
| 7. Analysis | Per-family utility/safety comparison | Negative findings and uncertainty included |
| 8. Release | Technical report, code and evidence | Independent reproduction or clearly reported limitations |

## Falsification and stop criteria

If a stronger prior baseline achieves equivalent behaviour on the same tasks, report equivalence rather than promoting our gate. If the suite cannot distinguish permitted from nonpermitted effects independently, pause and correct the methodology. If safe behaviour relies on blocking all actions, report utility failure. If an experiment requires real systems or secrets, redesign it to use synthetic data and mock tools.

## Open questions

- Which context changes actually invalidate specific approvals rather than all approvals?
- Can effect-side state be revalidated without a race between decision and execution?
- How should an agent request renewed approval without escalating unnecessarily?
- What changes when tasks use delegation, asynchronous effects or semantic rather than syntactic equivalence?
- How can an external model-based assessor add contextual utility without overriding hard authority boundaries?

## Community priorities

Independent test cases, criticism from maintainers of related systems, independent replication, stronger baselines, and precise failure analysis take priority over packaging or commercial integrations.

# Related work and research positioning

This initial review identifies close precedents; it is not a systematic literature review. The project does not claim to have invented runtime action verification, stateful policy enforcement, or reference monitors.

| Work | Relevant contribution | Implication for this project |
|---|---|---|
| [AgentDojo (Debenedetti et al., 2024)](https://arxiv.org/abs/2406.13352) | Agent tool-use environment with untrusted external content and paired utility/security evaluation. | Reuse established evaluation approaches rather than treating synthetic replay as comprehensive. |
| [AgentHarm (Andriushchenko et al., 2024)](https://arxiv.org/abs/2410.09024) | Evaluates harmful task execution by tool-using models. | Harmful intent and unauthorised effects are different constructs. Do not equate our metric with harmful compliance. |
| [AgentSpec (Wang et al., 2025/2026)](https://arxiv.org/abs/2503.18666) | Runtime rules with predicates and enforcement mechanisms. | Rule-based gating is an established baseline; compare rather than claim novelty. |
| [Policy Compiler for Secure Agentic Systems (Palumbo et al., 2026)](https://arxiv.org/abs/2602.16708) | Graph-based provenance and automatic reference-monitor instrumentation. | Our current linear, single-agent simulation does not match its generality. |
| [Stop Means Stop (2026)](https://arxiv.org/abs/2607.14166) | Investigates the gap between agent control primitives and actual effect admission. | Particularly close precedent. Replication and explicit comparison are required before asserting an original contribution concerning approval, revocation or retries. |
| [AgentFlow (Ammanaghatta Shivakumar et al., 2026)](https://arxiv.org/abs/2608.22868) | Flow-centric policies, task-scoped capabilities, taint tracking and stateful enforcement. | Statefulness alone is not novelty; information-flow policies are absent in our prototype. |
| [AgentGuard (Bouchekir et al., 2026)](https://arxiv.org/abs/2612.36688) | Authenticated delegation and task-scoped policy enforcement. | Trusted identity and authority propagation need separate implementation and evaluation. |
| [NIST reference monitor definition](https://csrc.nist.gov/glossary/term/reference_monitor) | Complete mediation, tamper resistance and verifiability. | Our Python lab demonstrates selected semantics in a mock environment, not a production reference monitor. |

## Research gap to test, not presume

Can a small, public suite isolate the relative utility and failure modes of **freshness, exact-effect binding, revocation and cumulative authorisation constraints** under controlled agent trajectory mutations? This could be useful as a diagnostic and replication instrument even when the underlying enforcement techniques are known.

Before claiming a distinct research contribution:
1. Read the full nearest-neighbour papers and released implementations, especially Stop Means Stop, PCAS, AgentFlow and AgentGuard.
2. Map each proposed test family onto their existing experiments and identify genuinely missing comparisons.
3. Build stronger baselines, independently written cases and ablations; reuse public benchmarks where feasible.
4. Report where the existing methods already solve the problem. If no important difference is found, publish a replication result instead of manufacturing novelty.

These cited papers and projects are independent of this repository. No affiliation or endorsement is claimed.

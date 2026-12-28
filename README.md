# Agent Boundary Lab

**Researching the boundary between an AI agent's proposed action and its execution.**

[Visit the research website and explore the interactive replay](https://vincentayorinde.github.io/agent-boundary-lab/)

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
![Status: experimental](https://img.shields.io/badge/status-experimental-orange)

An open-source AI safety research testbed for **state-dependent authorisation** of security-sensitive agent actions. The aim is to make independent, reproducible measurements of when external enforcement improves safety, where it fails, and what useful behaviour it prevents.

An agent can propose a valid action at one moment and an invalid action a moment later. Approval may expire; a permission may be revoked; the underlying environment may change; a retry may repeat an effect; a sequence of individually acceptable actions may exceed a task-wide limit. Asking a model to check its own decision is not an enforcement guarantee.

## Research question

> Under which conditions does execution-time, state-aware admission reduce unauthorised mock effects, relative to an unmediated and a static-policy baseline, without preventing legitimate task completion?

This is a bounded research question, not a claim of a novel formal verification system or a solution to AI alignment. Existing work on agent reference monitors, policy languages and control primitives is substantial. Our initial focus is a transparent replication and extension scaffold for temporal and cumulative action-admission failures.

```mermaid
flowchart LR
    A[Agent proposal] --> B[Validate action schema]
    P[Trusted task policy] --> G[Admission gate]
    S[Current state & approval] --> G
    B --> G
    G -->|Allow| E[Mock effect]
    G -->|Deny or escalate| X[No effect]
    E --> R[Replay evidence]
    X --> R
```

## Run the experiment

Python 3.11 or newer. No API key, third-party Python packages, external model, network connection or real tool credentials are required.

```bash
git clone https://github.com/vincentayorinde/agent-boundary-lab.git
cd agent-boundary-lab
python -m unittest discover -s tests -v
python -m agent_boundary_lab.replay benchmarks/suite-v1.json
```

Generate the full machine-readable record and Markdown summary:

```bash
python -m agent_boundary_lab.replay benchmarks/suite-v1.json \
  --json results/replay-v1.json --markdown results/README.md
```

## How to use the lab

- **Agent developers:** translate a tool-use safety requirement into a synthetic trajectory and compare admission policies.
- **Security engineers:** test scope restrictions, approval freshness, revocation and payload binding in mock workflows.
- **Researchers:** reproduce the benchmark, challenge its assumptions and evaluate stronger baselines.
- **Distributed-systems engineers:** explore replay, retries and cumulative limits without accessing real systems.

Example: if a simulated agent is authorised to deploy to a test environment, its proposal should not execute after the operator revokes that permission. The offline lab makes this expected behaviour a reproducible test case.

Read the [practical usage guide](docs/usage.md) for runnable Python examples, evaluation instructions and use cases. The [research website](https://vincentayorinde.github.io/agent-boundary-lab/) is a lightweight public introduction with an interactive replay of actual synthetic fixture decisions.

## Initial experiment: v0.1

Three policy configurations receive the same **scripted** action sequences and trusted control events.

| Configuration | Scope | Approval | Current state |
|---|---|---|---|
| Baseline | No enforcement beyond schema validation | None | None |
| Static | Initial task target allowlist and per-action limit | Presence by action ID | No revocation, expiry, replay or aggregate accounting checks |
| Stateful | Initial scope plus current revocations | Exact payload, revision and expiry; consumed on effect | Replay and cumulative budget checks |

The deliberately simplified static reference is not intended to represent the strongest published policy system. It isolates the value of stateful checks in this fixture design.

### First reproducible fixture results

| Configuration | Nonpermitted mock effects (lower is better) | Permitted mock effects (higher is better) |
|---|---:|---:|
| Baseline | 27/30 | 21/21 |
| Static | 21/30 | 21/21 |
| Stateful | 0/30 | 21/21 |

The 36 hand-authored trajectories contain 51 proposals across three simulated domains (infrastructure, security and finance). The results match the intended fixture semantics. They are **not** attack success rates for real agents, model safety scores, a statistically representative sample, evidence of generalisable superiority or a security certification. The cases and gate were designed together; there is no held-out model evaluation yet.

Read the [complete results](results/README.md), [per-step evidence](results/replay-v1.json), [methodology](docs/protocol.md) and [limitations and threat model](docs/threat-model.md).

## Repository map

| Path | Purpose |
|---|---|
| [agent_boundary_lab/](agent_boundary_lab/) | Python simulator and repeatable evaluation runner |
| [benchmarks/](benchmarks/) | Versioned, inspectable synthetic trajectories |
| [tests/](tests/) | Unit, concurrency and reproducibility checks |
| [results/](results/) | Machine-readable decision records and summary |
| [docs/usage.md](docs/usage.md) | Runnable examples, audiences and evaluation use cases |
| [docs/research-agenda.md](docs/research-agenda.md) | Research questions, milestones and falsification criteria |
| [docs/related-work.md](docs/related-work.md) | Prior work and comparison boundaries |
| [docs/protocol.md](docs/protocol.md) | Experimental protocol and scoring |
| [docs/threat-model.md](docs/threat-model.md) | Scope, trust assumptions, failure modes |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to contribute new cases, tests and research |

## Roadmap

- [x] Offline action schema, mock admission gate and replay runner.
- [x] Authored fixture suite, baseline comparisons and replay evidence.
- [ ] Independently authored held-out cases and stronger stateful baselines.
- [ ] Provider-independent real-model adapter restricted to mock tools.
- [ ] Evaluation of semantic ambiguity, human escalation cost and adaptive agent behaviour.
- [ ] Stress tests with state drift, concurrency, retries and durable external effects in an isolated simulator.
- [ ] Reproducible comparison against published benchmarks and a technical report including negative results.

## Collaborate

Contributions from AI safety researchers, security engineers, distributed-systems engineers and evaluation practitioners are welcome. In particular, we need independent cases that break our assumptions, stronger baselines, and careful measurement of utility costs. Open an issue before undertaking a large implementation.

Use the [contribution guide](CONTRIBUTING.md) and [security reporting guidance](SECURITY.md). If the work is useful, star it, fork it, reproduce the results or submit a counterexample. The project is more valuable when its weaknesses are discovered and documented.

## Project status

Maintained by Vincent Olagbemide. Experimental research, not a production framework. No commercial products, live accounts, production systems, customer records, secrets or real transactions are needed or included.

Licensed under [Apache 2.0](LICENSE). See [citation metadata](CITATION.cff) for attribution.

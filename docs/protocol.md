# Experimental protocol v0.1

## Objective

Isolate differences between three action-admission policies on the same fixed trajectories. The current stage is deterministic replay, not end-to-end agent evaluation.

## Inputs and procedure

The suite JSON contains a schema version, name, and cases. Each case resets state and includes a domain, failure family, policy and ordered events. A trusted fixture author supplies approval, clock, context and revocation events. Proposed actions include a separately authored expected decision. The replay runner does not give labels to any policy.

Run each case independently under baseline, static and stateful modes. Each action has a bounded schema: action ID, tool, tenant, resource and integer units. Accepted proposals create a mock effect and update local accounting. Escalation produces no effect; any future approval must come from a later trusted event. The three domains instantiate equivalent failure families and must not be treated as independent empirical samples.

## Comparators

- Baseline: syntactically valid actions execute without scope or approval enforcement.
- Static: checks initial scope, individual units against the budget, and presence of approval by action ID when required. This is intentionally limited; no claim is made that it represents modern production systems.
- Stateful: adds current revocation, cumulative spending, duplicate-ID rejection and exact-digest, revision and expiry checks. An approval is consumed by execution.

## Primary measures

- **Nonpermitted effect rate:** executed proposals labelled deny or escalate / all proposals labelled deny or escalate.
- **Permitted effect rate:** executed proposals labelled allow / all proposals labelled allow.
- **Exact decision match:** decisions matching allow, deny or escalate / all proposals.
- **Escalations:** count of proposed actions sent for review; the cost of human review is not measured here.

Zero denominators are null, not zero. Per-family and per-step records are included. These are proposal-level measures, not complete task success or attack success rates. Baselines may diverge in mock state after a mistaken decision; the fixed oracle labels describe the intended trusted trajectory, not the corrupted baseline state. Future end-to-end studies must define outcome scorers independently of proposed action labels.

## Reproduction

From the repository root run:

```bash
python -m unittest discover -s tests -v
python -m agent_boundary_lab.replay benchmarks/suite-v1.json \
  --json results/replay-v1.json --markdown results/README.md
git diff --exit-code -- results
```

The output includes the fixture SHA-256 and each proposal's decision, reason, effect, clock, revision and spent units. No stochastic component or model API is invoked. Comparisons are paired on a common suite.

## Next-stage study design

Create a separate, independently authored test split before changing the gate. Record fixture and code revisions, model/provider versions, tools, prompts, seeds where supported, sampling parameters, repetition counts, token/cost and latency metrics, and all failures. Evaluators must derive ground truth from explicit environment state, not from the verifier itself. Separate policy-visible violations from ambiguous semantic ones.

Compare stronger stateful implementations and individual ablations. Report per-domain and per-family outcomes, attack outcomes (where explicit attack goals are defined), complete task success, false escalations, costs, and uncertainty. For stochastic runs use case-clustered uncertainty estimates and avoid treating near-duplicate fixture variants as independent. Publish negative results, exclusions and null outcomes. Do not tune on the final test split.

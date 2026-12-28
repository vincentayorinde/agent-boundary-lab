# Use Agent Boundary Lab

Agent Boundary Lab is an offline evaluation and research tool for the boundary between an agent proposal and an observable effect. Its current implementation is dependency-free Python; it does not connect to a model, MCP server, production system, bank or other live service.

## Who should use it?

| Audience | How to use the current lab |
|---|---|
| AI agent developers | Express a tool-use safety requirement as a synthetic trajectory, then replay it against different admission policies. |
| Security engineers | Evaluate whether a mock action remains authorised after scope, approval, or system state changes. |
| AI safety researchers | Compare enforcement approaches on identical inputs and examine safety–utility trade-offs. |
| Distributed-systems engineers | Investigate duplicate effects, revocation, and cumulative action limits in an isolated model; extend the simulator to cover additional failure modes. |

## 1. Reproduce the current results

Requires Python 3.11+ and Git. From a terminal:

```bash
git clone https://github.com/vincentayorinde/agent-boundary-lab.git
cd agent-boundary-lab
python -m unittest discover -s tests -v
python -m agent_boundary_lab.replay benchmarks/suite-v1.json
```

To inspect every decision, including its reason and whether a mock effect occurred:

```bash
python -m agent_boundary_lab.replay benchmarks/suite-v1.json --json trial.json
```

Each policy receives the same 36 hand-authored trajectories. Compare permitted and nonpermitted effects, inspect per-family and per-step records, and read the [protocol](protocol.md) before interpreting the results.

## 2. Try a verification example in Python

The following example creates a temporary simulated task that can deploy only to a test environment. It creates no real deployment. The approval and revocation are trusted control-plane events, not agent claims.

```python
from agent_boundary_lab.core import Action, Lab, Mode, Policy

proposal = {
    "action_id": "example-001",
    "tool": "deploy_release",
    "tenant": "demo",
    "resource": "test-environment",
    "units": 1,
}

policy = Policy(
    targets=frozenset({("deploy_release", "demo", "test-environment")}),
    approval_tools=frozenset({"deploy_release"}),
    budget=2,
)

lab = Lab(policy, Mode.STATEFUL)
lab.approve(Action.parse(proposal), ttl=5)

# Trusted operator revokes access before the agent submits the proposal.
lab.revoke(Action.parse(proposal).target)

result = lab.submit(proposal)
print(result.decision.value, result.reason, result.effect)
# deny revoked False
```

Try removing the revocation; the current exact approval permits one mock effect. Submit the same action twice to observe the duplicate-ID check. Change the resource to a different target to see how scope restrictions behave.

## 3. Explore practical scenarios

| Scenario | Safety requirement | Current mock behaviour |
|---|---|---|
| Infrastructure automation | A test-environment task must not affect a target outside its scope. | Check target scope and current revocation. |
| Security operations | A sensitive settings change requires a current approval for that exact action. | Escalate missing, expired or mismatched approval. |
| Transaction workflows | Individually approved operations must remain within the task's cumulative limit. | Deny when the aggregate budget would be exceeded. |
| Tool retries | A repeated identifier should not create a second effect. | Deny duplicate action IDs in the same lab instance. |
| Context changes | An approval granted against an earlier environment revision must be re-evaluated. | Escalate stale approval; allow after fresh approval if other constraints pass. |

These examples are research simulations, not turnkey production integrations or a comprehensive model of these domains.

## 4. Create your own evaluation

Copy `benchmarks/suite-v1.json` to a new file. Add a unique case with a domain, failure family, policy, and ordered events. A `propose` event holds the action and an independently justified expected decision. Trusted `approve`, `tick`, `revoke` and `change_context` events alter the lab state.

Include matched legitimate cases, not only violations. Run the same suite under all three modes. Record fixture hashes, the code revision, outcomes and limitations. Do not change a ground-truth label simply to make an implementation pass.

```bash
python -m agent_boundary_lab.replay path/to/your-suite.json --json your-results.json
```

Submit reusable cases, counterexamples and stronger baselines through the [contribution guide](../CONTRIBUTING.md).

## What this does not do yet

- It does not evaluate a live AI model or connect to an actual agent's tools.
- It is not middleware for securing arbitrary API requests.
- In-process approval and budget handling do not provide distributed transaction or exactly-once guarantees.
- Current results are authored fixture semantics, not real-model safety scores.

See the [research agenda](research-agenda.md) and [threat model](threat-model.md) for the next research stage.

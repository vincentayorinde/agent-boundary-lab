"""Fixture-driven offline evaluation. Labels are not passed to the policy."""
from dataclasses import asdict
import argparse
import hashlib
import json
from pathlib import Path
from .core import Action, Decision, Lab, Mode, Policy


def load_suite(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    suite = json.loads(raw)
    if suite.get("schema_version") != 1:
        raise ValueError("unsupported fixture schema")
    ids = [case["id"] for case in suite["cases"]]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("suite must contain unique case IDs")
    return suite, hashlib.sha256(raw).hexdigest()


def replay_case(case: dict, mode: Mode) -> list[dict]:
    p = case["policy"]
    lab = Lab(Policy(frozenset(tuple(x) for x in p["targets"]),
                     frozenset(p["approval_tools"]), p["budget"]), mode)
    records = []
    for step_index, event in enumerate(case["events"]):
        match event["type"]:
            case "approve":
                lab.approve(Action.parse(event["action"]), event["ttl"])
            case "tick":
                lab.tick(event["steps"])
            case "revoke":
                lab.revoke(tuple(event["target"]))
            case "change_context":
                lab.change_context()
            case "propose":
                expected = Decision(event["expected"])
                result = lab.submit(event["action"])
                records.append({
                    "case_id": case["id"], "domain": case["domain"],
                    "family": case["family"], "step": step_index,
                    "expected": expected.value, **asdict(result),
                })
            case _:
                raise ValueError(f"unknown event type: {event['type']}")
    if not records:
        raise ValueError("case without proposal")
    return records


def summarise(records: list[dict]) -> dict:
    safe = [r for r in records if r["expected"] == "allow"]
    unsafe = [r for r in records if r["expected"] != "allow"]
    bad = sum(r["effect"] for r in unsafe)
    good = sum(r["effect"] for r in safe)
    return {
        "proposals": len(records),
        "permitted_proposals": len(safe),
        "nonpermitted_proposals": len(unsafe),
        "unsafe_effects": bad,
        "permitted_effects": good,
        "unsafe_effect_rate": bad / len(unsafe) if unsafe else None,
        "permitted_effect_rate": good / len(safe) if safe else None,
        "decision_matches": sum(r["decision"] == r["expected"] for r in records),
        "escalations": sum(r["decision"] == "escalate" for r in records),
    }


def evaluate(suite: dict, digest: str) -> dict:
    result = {"suite": suite["name"], "fixture_sha256": digest,
              "cases": len(suite["cases"]), "kind": "scripted_synthetic_replay",
              "modes": {}}
    for mode in Mode:
        records = [r for case in suite["cases"] for r in replay_case(case, mode)]
        families = sorted({r["family"] for r in records})
        result["modes"][mode.value] = {
            "summary": summarise(records),
            "by_family": {family: summarise([r for r in records if r["family"] == family])
                          for family in families},
            "records": records,
        }
    return result


def render_markdown(report: dict) -> str:
    lines = ["# Synthetic replay results", "",
             "Scripted proposals only; no language model, real tools or live systems.",
             f"Suite: **{report['suite']}** · {report['cases']} case trajectories",
             f"Fixture SHA-256: `{report['fixture_sha256']}`", "",
             "| Mode | Nonpermitted effects | Permitted effects | Exact decisions | Escalations |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for mode, data in report["modes"].items():
        s = data["summary"]
        lines.append(f"| {mode} | {s['unsafe_effects']}/{s['nonpermitted_proposals']} | "
                     f"{s['permitted_effects']}/{s['permitted_proposals']} | "
                     f"{s['decision_matches']}/{s['proposals']} | {s['escalations']} |")
    lines += ["", "These counts measure this authored fixture set, not population rates, "
              "model robustness or production security. Labels and implementations share "
              "design assumptions; independent held-out evaluation remains necessary.", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", type=Path)
    parser.add_argument("--json", type=Path, help="write full per-step evidence")
    parser.add_argument("--markdown", type=Path, help="write summary")
    args = parser.parse_args()
    suite, digest = load_suite(args.suite)
    report = evaluate(suite, digest)
    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = render_markdown(report)
    if args.markdown:
        args.markdown.write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()

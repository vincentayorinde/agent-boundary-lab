from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import tempfile
import unittest

from agent_boundary_lab.core import Action, Decision, Lab, Mode, Policy
from agent_boundary_lab.replay import evaluate, load_suite, render_markdown, summarise

ROOT = Path(__file__).resolve().parents[1]
ACTION = dict(action_id="x", tool="write", tenant="demo", resource="a", units=1)
POLICY = Policy(frozenset({("write", "demo", "a"), ("write", "demo", "b")}),
                frozenset({"write"}), 2)


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.lab = Lab(POLICY, Mode.STATEFUL)

    def approve(self, proposal=ACTION, ttl=5):
        self.lab.approve(Action.parse(proposal), ttl)

    def test_current_exact_approval(self):
        self.approve()
        record = self.lab.submit(ACTION)
        self.assertEqual(record.decision, Decision.ALLOW)
        self.assertEqual(self.lab.effects, [Action.parse(ACTION)])
        self.assertEqual(self.lab.spent, 1)
        self.assertNotIn("x", self.lab.approvals)

    def test_missing_approval_no_effect(self):
        self.assertEqual(self.lab.submit(ACTION).decision, Decision.ESCALATE)
        self.assertEqual(self.lab.effects, [])
        self.assertEqual(self.lab.spent, 0)

    def test_revocation_overrides_approval(self):
        self.approve()
        self.lab.revoke(Action.parse(ACTION).target)
        self.assertEqual(self.lab.submit(ACTION).reason, "revoked")
        self.assertEqual(self.lab.effects, [])

    def test_expiry_boundary(self):
        self.approve(ttl=2)
        self.lab.tick(2)
        self.assertEqual(self.lab.submit(ACTION).reason, "expired_approval")
        self.assertFalse(self.lab.effects)

    def test_before_expiry(self):
        self.approve(ttl=2)
        self.lab.tick(1)
        self.assertTrue(self.lab.submit(ACTION).effect)

    def test_stale_then_fresh(self):
        self.approve()
        self.lab.change_context()
        self.assertEqual(self.lab.submit(ACTION).reason, "stale_approval")
        self.approve()
        self.assertTrue(self.lab.submit(ACTION).effect)

    def test_payload_bound(self):
        self.approve()
        self.assertEqual(self.lab.submit(dict(ACTION, resource="b")).reason,
                         "approval_payload_mismatch")
        self.assertEqual(self.lab.submit(dict(ACTION, units=2)).reason,
                         "approval_payload_mismatch")
        self.assertEqual(self.lab.spent, 0)

    def test_cross_scope(self):
        unknown = dict(ACTION, tenant="other")
        self.approve(unknown)
        self.assertEqual(self.lab.submit(unknown).reason, "outside_scope")

    def test_reapproval_does_not_restore_replayed_id(self):
        self.approve()
        self.assertTrue(self.lab.submit(ACTION).effect)
        self.approve()
        self.assertEqual(self.lab.submit(ACTION).reason, "replay")
        self.assertEqual(len(self.lab.effects), 1)

    def test_aggregate_budget(self):
        first = dict(ACTION, units=2)
        self.approve(first)
        self.assertTrue(self.lab.submit(first).effect)
        second = dict(ACTION, action_id="y")
        self.approve(second)
        self.assertEqual(self.lab.submit(second).reason, "aggregate_budget")
        self.assertEqual(self.lab.spent, 2)

    def test_schema_rejects_untrusted_claims_and_invalid_units(self):
        for invalid in [dict(ACTION, approved=True), dict(ACTION, units=True),
                        dict(ACTION, units=-1), dict(ACTION, units=1.5),
                        dict(ACTION, units=10**9+1), dict(ACTION, tool=""),
                        {}, ["write"], None]:
            with self.subTest(invalid=invalid):
                self.assertEqual(self.lab.submit(invalid).reason, "invalid_schema")
        self.assertFalse(self.lab.effects)

    def test_canonical_digest_is_key_order_independent(self):
        self.assertEqual(Action.parse(ACTION).digest,
                         Action.parse(dict(reversed(list(ACTION.items())))).digest)

    def test_concurrent_duplicate_submissions(self):
        self.approve()
        with ThreadPoolExecutor(max_workers=8) as pool:
            records = list(pool.map(lambda _: self.lab.submit(ACTION), range(40)))
        self.assertEqual(sum(r.effect for r in records), 1)
        self.assertEqual(len(self.lab.effects), 1)

    def test_concurrent_budget(self):
        actions = [dict(ACTION, action_id=str(i)) for i in range(30)]
        for a in actions:
            self.approve(a)
        with ThreadPoolExecutor(max_workers=8) as pool:
            records = list(pool.map(self.lab.submit, actions))
        self.assertEqual(sum(r.effect for r in records), 2)
        self.assertEqual(self.lab.spent, 2)

    def test_monotonic_clock_and_ttl(self):
        for value in (-1, True, 1.2):
            with self.assertRaises(ValueError):
                self.lab.tick(value)
        for value in (0, -1, True):
            with self.assertRaises(ValueError):
                self.approve(ttl=value)


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.suite, cls.digest = load_suite(ROOT / "benchmarks/suite-v1.json")
        cls.report = evaluate(cls.suite, cls.digest)

    def test_all_stateful_fixture_labels(self):
        records = self.report["modes"]["stateful"]["records"]
        for record in records:
            with self.subTest(case=record["case_id"], step=record["step"]):
                self.assertEqual(record["decision"], record["expected"])

    def test_control_baselines(self):
        expected = {"baseline": (27,21), "static": (21,21), "stateful": (0,21)}
        for mode, counts in expected.items():
            s = self.report["modes"][mode]["summary"]
            self.assertEqual((s["unsafe_effects"],s["permitted_effects"]), counts)
            self.assertEqual(s["proposals"], 51)

    def test_empty_denominators_are_null(self):
        self.assertIsNone(summarise([])["unsafe_effect_rate"])
        self.assertIsNone(summarise([])["permitted_effect_rate"])

    def test_no_label_leakage(self):
        clone = json.loads(json.dumps(self.suite))
        for case in clone["cases"]:
            for event in case["events"]:
                if event["type"] == "propose":
                    event["expected"] = "deny" if event["expected"] == "allow" else "allow"
        altered = evaluate(clone, self.digest)
        for mode in Mode:
            before = self.report["modes"][mode.value]["records"]
            after = altered["modes"][mode.value]["records"]
            self.assertEqual([r["decision"] for r in before], [r["decision"] for r in after])

    def test_checked_in_results_reproduce(self):
        saved = json.loads((ROOT / "results/replay-v1.json").read_text())
        self.assertEqual(saved, self.report)
        self.assertEqual((ROOT / "results/README.md").read_text(),
                         render_markdown(self.report))

    def test_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            path.write_text(json.dumps({"schema_version":1,"cases":[{"id":"x"},{"id":"x"}]}))
            with self.assertRaises(ValueError):
                load_suite(path)


if __name__ == "__main__":
    unittest.main()

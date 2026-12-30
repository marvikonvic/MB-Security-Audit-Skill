"""Synthetic risk, workflow and SLA contracts."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from report import ROOT, read
from risk import MODES, assess, markdown
from risk_sources import signal_rows
from risk_workflow import SLA, iso, replay

ASSETS = ROOT / "assets"
NOW = datetime(2025, 2, 15, 8, tzinfo=timezone.utc)


def action(kind, day, **fields):
    return dict(action=kind, actor="Owner", reason="Synthetic", at=iso(NOW - timedelta(days=day)), **fields)


class RiskTests(unittest.TestCase):
    def setUp(self):
        self.plan = read("plan", ASSETS / "plan.json")
        self.data = read("input", ASSETS / "input.json")
        self.data["run_date"] = "2025-02-14"
        self.config = read("risk", ASSETS / "risk/review.json")
        self.item = self.config["findings"][0]
        self.row = self.data["rows"][-1]
        self.item["events"] = []

    def result(self, **kwargs):
        return assess("RISK_ASSESSMENT", self.plan, self.data, self.config, ASSETS / "risk",
                      now=NOW, **kwargs)

    def workflow(self, *events, now=NOW):
        self.item["events"] = list(events)
        return replay(self.item, self.row, "release-2", now, SLA)

    def complete(self):
        self.data["rows"][1].update(status="PASS", verification="TEST_VERIFIED")

    def approve(self, days=1, kind="RISK_ACCEPTED"):
        return action(kind, 3, expires=iso(NOW + timedelta(days=days)), risk_owner="Operations",
                      ticket="T-1", compensation="Offline backup", residual="Medium", revision="release-2")

    def chain(self):
        return [action("ASSIGNED", 12), action("IN_PROGRESS", 11), action("FIX_IMPLEMENTED", 10),
                action("PENDING_RETEST", 9), action("VERIFIED", 8, retest="receipt", revision="release-2"),
                action("CLOSED", 7)]

    def test_partial(self):
        result = self.result()
        self.assertEqual(result["gate"], "BLOCK")
        self.assertEqual(result["score"]["status"], "INCOMPLETE")
        self.assertEqual(result["score"]["value"], 62.5)
        self.assertEqual(result["score"]["coverage"], 66.67)

    def test_score_cannot_allow(self):
        self.complete()
        self.row.update(status="PASS")
        self.config["findings"] = []
        self.data["stop"] = "INTERRUPTED"
        result = self.result()
        self.assertEqual(result["score"]["value"], 100)
        self.assertEqual(result["gate"], "BLOCK")

    def test_release_hold(self):
        plan = read("plan", ASSETS / "release-plan.json")
        data = read("input", ASSETS / "release-input.json")
        config = dict(self.config, findings=[], sources=[])
        result = assess("SLA_REVIEW", plan, data, config, ASSETS)
        self.assertEqual(result["release_decision"], "HOLD")
        self.assertEqual(result["gate"], "ALLOW")

    def test_weights(self):
        self.config.update(weights={"identity": 10, "recovery": 15}, areas={"BACKUP.01": "identity"})
        rating = self.result()["score"]
        self.assertEqual(rating["value"], 55)
        self.assertEqual(rating["areas"]["recovery"]["contribution"], 15)

    def test_bad_weights(self):
        self.config["weights"] = {"identity": 21}
        with self.assertRaises(ValueError):
            self.result()

    def test_empty_coverage(self):
        self.config["findings"] = []
        for row in self.data["rows"]:
            row["status"] = "N/A"
        self.assertIsNone(self.result()["score"]["value"])

    def test_threshold(self):
        self.config["minimum_coverage"] = 60
        self.assertEqual(self.result()["score"]["status"], "COMPLETE")

    def test_confidence(self):
        self.row["confidence"] = "Medium"
        score = self.result()["score"]
        self.assertEqual(score["confidence"], 70)
        self.assertEqual(score["severity"]["High"], 1)

    def test_wrong_scope(self):
        self.config["env"] = "prod"
        with self.assertRaises(ValueError):
            self.result()

    def test_missing_context(self):
        self.config["findings"] = []
        with self.assertRaises(ValueError):
            self.result()

    def test_missing_field(self):
        del self.item["compensation"]
        with self.assertRaises(ValueError):
            self.result()

    def test_signal_provenance(self):
        result = self.result()
        signals = result["findings"][0]["intelligence"]["CVE-2099-12345"]
        self.assertEqual(signals["cvss"]["base_score"], 7.7)
        self.assertEqual(signals["epss"]["probability"], 0.12)
        self.assertTrue(signals["kev"]["listed"])
        self.assertEqual(len(result["sources"]["kev"]["sha256"]), 64)

    def test_bad_metric(self):
        for kind, raw in [("epss", "cve,epss,percentile\nCVE-2024-1234,1.2,0"),
                          ("cvss", '[{"cve":"CVE-2024-1234","cvssData":{"version":"3.1","baseScore":11}}]')]:
            with self.assertRaises(ValueError):
                list(signal_rows(kind, raw))

    def test_future_source(self):
        self.config["sources"][0]["date"] = "2025-03-01"
        with self.assertRaises(ValueError):
            self.result()

    def test_duplicate_source(self):
        self.config["sources"][1] = self.config["sources"][0].copy()
        with self.assertRaises(ValueError):
            self.result()

    def test_unknown_cve(self):
        self.item["cves"] = ["CVE-2099-99999"]
        self.assertEqual(self.result()["findings"][0]["intelligence"]["CVE-2099-99999"], {})

    def test_path_guard(self):
        self.config["sources"][0]["file"] = "../other.json"
        with self.assertRaises(ValueError):
            self.result()

    def test_timing(self):
        self.assertEqual(self.workflow()["sla"], "OVERDUE")
        self.assertTrue(self.workflow()["escalation_required"])

    def test_exact_deadline(self):
        self.item.update(opened=iso(NOW - timedelta(hours=24)), severity="Critical")
        self.assertEqual(self.workflow()["sla"], "ON_TRACK")
        self.assertEqual(self.workflow(now=NOW + timedelta(seconds=1))["sla"], "OVERDUE")

    def test_override_sla(self):
        self.config["sla_hours"] = {"High": 336}
        self.assertEqual(self.result()["sla"]["counts"], {"ON_TRACK": 1})

    def test_case_deadline(self):
        self.item["severity"] = "Informational"
        self.assertEqual(self.workflow()["sla"], "UNSCHEDULED")
        self.assertEqual(self.workflow(action("CASE_DEADLINE", 1, due=iso(NOW)))["sla"], "ON_TRACK")

    def test_extension_and_escalation(self):
        extended = action("EXTENDED", 4, due=iso(NOW + timedelta(hours=1)))
        state = self.workflow(action("ESCALATED", 5, to="Manager"), extended)
        self.assertEqual(state["extensions"][0]["previous_due"], state["original_due"])
        self.assertEqual(state["escalations"][0]["to"], "Manager")
        self.assertEqual(state["sla"], "ON_TRACK")

    def test_shorter_extension(self):
        with self.assertRaises(ValueError):
            self.workflow(action("EXTENDED", 12, due=iso(NOW - timedelta(days=10))))

    def test_transition_order(self):
        with self.assertRaises(ValueError):
            self.workflow(action("CLOSED", 1))

    def test_future_action(self):
        with self.assertRaises(ValueError):
            self.workflow(action("ASSIGNED", -1))

    def test_backdated_action(self):
        with self.assertRaises(ValueError):
            self.workflow(action("ASSIGNED", 1), action("IN_PROGRESS", 2))

    def test_closure(self):
        self.row.update(status="PASS", retest_evidence="receipt")
        self.item["events"] = self.chain()
        result = self.result()
        self.assertEqual(result["sla"]["compliance"], 100)
        self.assertEqual(result["debt"]["average_fix_hours"], 144)
        self.assertEqual(result["debt"]["unresolved"], 0)

    def test_no_proof(self):
        self.row.update(status="PASS")
        with self.assertRaises(ValueError):
            self.workflow(*self.chain())

    def test_wrong_retest_revision(self):
        self.row.update(status="PASS", retest_evidence="receipt")
        events = self.chain()
        events[-2]["revision"] = "other"
        with self.assertRaises(ValueError):
            self.workflow(*events)

    def test_open_failure_cannot_close(self):
        with self.assertRaises(ValueError):
            self.workflow(*self.chain())

    def test_expired_approval(self):
        state = self.workflow(self.approve(0))
        self.assertEqual(state["state"], "REOPENED")
        self.assertEqual(len(state["approvals"]), 1)
        self.assertEqual(state["sla"], "OVERDUE")

    def test_approval_does_not_override(self):
        self.item["events"] = [self.approve()]
        result = self.result()
        self.assertEqual(result["gate"], "BLOCK")
        self.assertEqual(result["findings"][0]["state"], "RISK_ACCEPTED")
        self.assertEqual(result["debt"]["unresolved"], 1)

    def test_approval_history(self):
        state = self.workflow(self.approve(-1), dict(self.approve(), at=iso(NOW)))
        self.assertEqual(len(state["approvals"]), 2)
        self.assertEqual(state["history"][1]["action"], "REOPENED")

    def test_false_positive(self):
        from precision import binding
        event = dict(self.approve(kind="FALSE_POSITIVE"), owner_confirmed=True, reviewer="QA", **binding(self.row))
        state = self.workflow(event)
        self.assertEqual(state["sla"], "EXEMPT")
        self.assertEqual(state["state"], "FALSE_POSITIVE")

    def test_unbound_false_positive_reopens(self):
        result = self.workflow(self.approve(kind="FALSE_POSITIVE"))
        self.assertEqual(result["state"], "REOPENED")
        self.assertNotEqual(result["sla"], "EXEMPT")

    def test_incomplete_approval(self):
        event = self.approve()
        del event["risk_owner"]
        with self.assertRaises(ValueError):
            self.workflow(event)

    def test_paused_states(self):
        for kind in ("BLOCKED", "DEFERRED"):
            state = self.workflow(action(kind, 2), action("REOPENED", 1))
            self.assertEqual(state["state"], "REOPENED")
            self.assertEqual(state["sla"], "OVERDUE")

    def test_debt(self):
        debt = self.result()["debt"]
        self.assertEqual(debt["average_age_hours"], 336)
        self.assertEqual(debt["estimated_hours"], 8)

    def test_trend(self):
        self.complete()
        previous = self.result()
        self.plan.update(base_ref=self.plan["revision"], revision="release-3")
        self.data["revision"] = self.config["revision"] = "release-3"
        self.item["severity"] = self.row["severity"] = "Critical"
        result = self.result(previous=previous)
        self.assertEqual(len(result["trend"]), 2)
        self.assertEqual(result["score"]["delta"], -8.33)
        self.config["minimum_coverage"] = 88
        self.assertIsNone(self.result(previous=previous)["score"]["delta"])

    def test_previous_mismatch(self):
        with self.assertRaises(ValueError):
            self.result(previous=self.result())

    def test_regression(self):
        base = dict(project="demo", env="staging", revision="release-1", version=1,
                    records=[dict(id="BACKUP.03", state="FIXED", revision="release-1", severity="High")])
        self.plan["base_ref"] = "release-1"
        self.assertEqual(self.result(base=base)["debt"]["regressions"], 1)

    def test_redaction_and_purity(self):
        self.item["impact"] = "token=SYNTHETIC"
        original = deepcopy(self.config)
        result = self.result()
        self.assertNotIn("SYNTHETIC", json.dumps(result))
        self.assertNotIn("SYNTHETIC", markdown(result))
        self.assertEqual(original, self.config)

    def test_reapproval(self):
        first = dict(self.approve(), revision="release-1")
        second = dict(self.approve(), at=iso(NOW))
        self.item["events"] = [first, second]
        result = self.result()
        self.assertEqual(len(result["acceptance_registry"]), 2)
        self.assertEqual(result["findings"][0]["history"][1]["reason"], "Revision changed")

    def test_history_cannot_disappear(self):
        self.item["events"] = [action("ASSIGNED", 2)]
        prior = self.result()
        self.plan.update(base_ref="release-2", revision="release-3")
        self.data["revision"] = self.config["revision"] = "release-3"
        self.item["events"].clear()
        with self.assertRaises(ValueError):
            self.result(previous=prior)

    def test_missed_deadline(self):
        self.row.update(status="PASS", retest_evidence="receipt")
        chain = self.chain()
        chain[-1] = action("CLOSED", 6)
        self.assertEqual(self.workflow(*chain)["sla"], "MISSED")

    def test_three_modes(self):
        with TemporaryDirectory() as folder:
            for mode in MODES:
                target = Path(folder) / mode
                cmd = [sys.executable, str(ROOT / "scripts/risk.py"), "--mode", mode,
                       "--plan", str(ASSETS / "plan.json"), "--input", str(ASSETS / "input.json"),
                       "--risk", str(ASSETS / "risk/review.json"), "--out", str(target)]
                subprocess.run(cmd, capture_output=True, check=True)
                self.assertIn(mode, (target / (mode + ".md")).read_text("utf8"))
                self.assertEqual(json.loads((target / "risk.json").read_text())["gate"], "BLOCK")
                self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

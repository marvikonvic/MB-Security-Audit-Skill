import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from release_review import AREAS, READY, prepare
from report import ROOT, evaluate, read, write_reports


class ReleaseReviewTests(unittest.TestCase):
    def setUp(self):
        self.plan = read("plan", ROOT / "assets/release-plan.json")
        self.data = read("input", ROOT / "assets/release-input.json")
        self.release = self.data["release"]
        self.areas = self.release["areas"]
        self.areas["rollback"].update(status="PASS", evidence="DEMO-R1", observed_on="2025-05-10",
                                      reason="Potvrđena proba")

    def result(self):
        return evaluate(self.plan, self.data)[0]

    def decision(self):
        return self.result()["release_review"]["decision"]

    def test_manual_only(self):
        review = self.result()["release_review"]
        self.assertEqual(review["decision"], READY)
        self.assertTrue(review["manual_approval_required"])

    def test_all_nine_failures_block(self):
        self.assertEqual(len(AREAS), 9)
        for key in AREAS:
            with self.subTest(area=key):
                original = self.areas[key]["status"]
                self.areas[key]["status"] = "FAIL"
                self.assertEqual(self.decision(), "BLOCK")
                self.areas[key]["status"] = original

    def test_template_pending(self):
        self.data["release"] = prepare(self.plan["revision"])
        self.assertEqual(self.decision(), "HOLD")

    def test_pending_approver(self):
        self.release["approver"] = "Dopuniti"
        self.assertEqual(self.decision(), "HOLD")

    def test_scope_mismatch(self):
        self.release["revision"] = "older"
        with self.assertRaises(ValueError):
            self.result()

    def test_marketplace_only(self):
        self.areas["deployment"]["status"] = "N/A"
        with self.assertRaises(ValueError):
            self.result()

    def test_no_silent_omission(self):
        del self.areas["tests"]
        with self.assertRaises(ValueError):
            self.result()

    def test_future_evidence(self):
        self.areas["backup"]["observed_on"] = "2025-05-12"
        with self.assertRaises(ValueError):
            self.result()

    def test_missing_proof_or_owner(self):
        for field in ("evidence", "owner", "condition", "reason", "observed_on"):
            with self.subTest(field=field):
                value = self.areas["tests"].pop(field)
                with self.assertRaises(ValueError):
                    self.result()
                self.areas["tests"][field] = value

    def test_block_overrides_release(self):
        self.data["stop"] = "INTERRUPTED"
        self.assertEqual(self.decision(), "BLOCK")

    def test_missing_control(self):
        self.data["rows"][1].update(status="MANUAL", verification="UNVERIFIED")
        self.assertEqual(self.decision(), "HOLD")
        self.data["rows"][0].update(status="MANUAL", verification="UNVERIFIED")
        self.assertEqual(self.decision(), "BLOCK")

    def test_mode_contract(self):
        self.plan["mode"] = "FULL"
        with self.assertRaises(ValueError):
            self.result()
        self.plan["mode"] = "RELEASE_REVIEW"
        del self.data["release"]
        with self.assertRaises(ValueError):
            self.result()

    def test_unknown_control(self):
        self.plan["controls"][1] = "BACKUP.99"
        self.data["rows"][1]["id"] = "BACKUP.99"
        with self.assertRaisesRegex(ValueError, "Unknown release control"):
            self.result()

    def test_exports(self):
        self.areas["tests"]["evidence"] = "token=DEMOSECRET"
        result, baseline = evaluate(self.plan, self.data)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "review"
            write_reports(out, result, baseline, {})
            for path in out.iterdir():
                self.assertNotIn("DEMOSECRET", path.read_text("utf8"))
            for name in ("RELEASE-REVIEW.md", "FINAL-REPORT.md", "EXECUTIVE-SUMMARY.md", "report.html"):
                self.assertIn(READY, (out / name).read_text("utf8"))
            packet = json.loads((out / "release-review.json").read_text("utf8"))
            self.assertEqual(len(packet["areas"]), 9)
            self.assertEqual(packet["approver"], self.release["approver"])

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "case.json"
            for status, code in (("PASS", 0), ("PENDING", 2), ("FAIL", 1)):
                self.areas["tests"]["status"] = status
                source.write_text(json.dumps(self.data), "utf8")
                command = [sys.executable, str(ROOT / "scripts/report.py"), "--ci",
                           "--plan", str(ROOT / "assets/release-plan.json"), "--input", str(source),
                           "--out", str(Path(folder) / status)]
                run = subprocess.run(command, capture_output=True)
                self.assertEqual(run.returncode, code, run.stderr)

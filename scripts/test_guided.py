"""Synthetic operator walkthrough. Never load the project described in the task."""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import date, timedelta
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import mb_audit
import guided
from core.records import verify


def invoke(*args):
    with redirect_stdout(StringIO()) as output:
        code = mb_audit.run([str(arg) for arg in args])
    if code:
        raise AssertionError(code)
    return output.getvalue().strip()


def profiles(task):
    return guided.propose(task)["profiles"]


class ProposalTests(unittest.TestCase):
    def test_magento_extension(self):
        for task in ("Review a Magento 2 extension", "Proveri Magento 2 ekstenziju", "Adobe Commerce module"):
            self.assertIn("MEX", profiles(task))
            self.assertNotIn("MAG", profiles(task))

    def test_magento_store(self):
        self.assertIn("MAG", profiles("Review Magento 2 store"))

    def test_services(self):
        selected = profiles("Review Hyvä REST GraphQL email in production")
        self.assertTrue({"HYVA", "REST", "GQL", "EMAIL", "WEB"} <= set(selected))

    def test_wordpress_plugin(self):
        self.assertIn("WPL", profiles("WordPress plugin"))
        self.assertNotIn("WP", profiles("WordPress plugin"))

    def test_framework(self):
        self.assertIn("LAR", profiles("Laravel PHP site"))

    def test_uncertain(self):
        for task in ("Review my site", "Magento and WordPress", "notphp"):
            self.assertEqual(profiles(task), [])

    def test_no_task(self):
        with self.assertRaises(ValueError):
            profiles("  ")

    def test_no_implicit_confirmation(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "review"
            with self.assertRaisesRegex(ValueError, "Confirm authorized"):
                invoke("guide", "Magento", "--out", dest)
            self.assertFalse(dest.exists())

    def test_incomplete_confirmation(self):
        with self.assertRaisesRegex(ValueError, "approved profiles"):
            invoke("guide", "Magento", "--confirm-scope")


class GuidedReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.plan = cls.root / "plan"
        with patch("subprocess.Popen", side_effect=AssertionError), patch("os.system", side_effect=AssertionError):
            text = invoke("guide", "Review a Magento extension", "--confirm-scope", "--profiles", "APP", "MEX",
                          "--project", "demo", "--env", "stage", "--revision", "r1", "--scope", "module only",
                          "--owner", "Platform", "--reviewer", "QA", "--required", "APP.29", "--out", cls.plan)
        cls.plan_anchor = text.split("TRAIL ")[-1]
        data = json.loads((cls.plan / "input.json").read_bytes())
        cls.row = next(row for row in data["rows"] if row["id"] == "APP.29")
        cls.row.update(status="MANUAL", verification="CONDITIONAL", condition="missing:backup-encryption",
                       evidence="Primary storage record A7. No backup evidence supplied.", owner="Storage")
        data["stop"] = "NONE"
        cls.reports = []
        for name in ("R1", "R2"):
            path = cls.root / (name + ".json")
            path.write_text(json.dumps(data), "utf8")
            out = cls.root / name
            text = invoke("report", "--plan", cls.plan / "plan.json", "--input", path,
                          "--reviewer", "QA", "--out", out)
            cls.reports.append((out, text.split("TRAIL ")[-1]))
            cls.row["evidence"] = "Updated primary record A8. Backup evidence still absent."
        cls.before, cls.after = [guided.snapshot(*run) for run in cls.reports]

    def view(self, command, *args):
        folder, anchor = self.reports[0]
        return json.loads(invoke(command, *args, "--folder", folder, "--anchor", anchor))

    def test_confirmed_plan(self):
        self.assertEqual(verify(self.plan, self.plan_anchor), self.plan_anchor)
        items = json.loads((self.plan / "missing-evidence.json").read_bytes())
        self.assertEqual((items[0]["id"], items[0]["owner"]), ("APP.29", "Platform"))
        self.assertTrue(any(item["id"].startswith("MEX.") for item in items))

    def test_checklist(self):
        output = self.view("checklist", "--owner", "Team")
        item = output["items"][0]
        self.assertEqual((item["id"], item["priority"], item["owner"]), ("APP.29", "high", "Storage"))
        self.assertEqual(output["items"][1]["owner"], "Team")
        self.assertEqual(output["summary"]["gate"], "BLOCK")

    def test_explain_encryption(self):
        item = self.view("explain", "APP.29")
        self.assertEqual(item["status"], "MANUAL")
        self.assertEqual(item["missing"][0]["kind"], "backup-encryption")
        self.assertIn("backup", item["reason"])
        self.assertIn("key access", item["missing"][0]["proof"])
        self.assertIn("reassess", item["next_step"])
        self.assertTrue(item["references"][0].endswith("/evidence"))
        self.assertNotIn("Primary storage record A7", str(item))

    def test_outside_plan(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            self.view("explain", "MAG.01")

    def test_gap_categories(self):
        row = dict(self.row, condition="missing:policy,deployment,independent")
        self.assertEqual(guided.gaps(row), ["policy", "deployment", "independent"])

    def test_dispute(self):
        row = dict(self.row, review="DISPUTED")
        self.assertIn("independent", guided.gaps(row))

    def test_invalid_gap(self):
        with self.assertRaises(ValueError):
            guided.gaps(dict(self.row, condition="missing:approve"))

    def test_wrong_criterion(self):
        with self.assertRaises(ValueError):
            guided.gaps(dict(self.row, id="APP.01"))

    def test_resume(self):
        (old, anchor), (new, current) = self.reports
        result = json.loads(invoke("resume", "--review", old, "--anchor", anchor,
                                   "--current", new, "--current-anchor", current))
        self.assertEqual(result["changed"], ["APP.29"])
        self.assertIn("APP.29", result["open"])
        self.assertEqual(result["current_gate"], "BLOCK")

    def test_resume_separate_roots(self):
        (old, anchor), (new, current) = self.reports
        with self.assertRaisesRegex(ValueError, "private client root"):
            invoke("resume", "--review", old, "--anchor", anchor,
                   "--current", new.parent / "Other" / new.name, "--current-anchor", current)

    def test_resume_missing_binding(self):
        current = dict(self.after, client_scope="a" * 64)
        self.assertRaisesRegex(guided.WorkflowError, "client bindings", guided.compare, self.before, current)

    def test_wrong_anchor(self):
        with self.assertRaisesRegex(ValueError, "anchor"):
            guided.snapshot(self.reports[0][0], "0" * 64)

    def test_wrong_scope(self):
        for key in ("scope", "project", "revision", "env"):
            current = deepcopy(self.after)
            current["result"]["plan"][key] = "different"
            with self.assertRaisesRegex(ValueError, "fresh assessment"):
                guided.compare(self.before, current)

    def test_changed_policy(self):
        current = dict(self.after, policy={})
        with self.assertRaisesRegex(ValueError, "fresh assessment"):
            guided.compare(self.before, current)

    def test_older_run(self):
        with self.assertRaisesRegex(ValueError, "predates"):
            guided.compare(self.after, self.before)

    def test_changed_decision(self):
        current = deepcopy(self.after)
        current["result"]["decisions"]["APP.29"] = "ACCEPTED"
        self.assertEqual(guided.compare(self.before, current)["decisions_changed"], ["APP.29"])

    def test_expired_exception(self):
        current = dict(self.after, decisions=[dict(id="APP.29", expires=str(date.today()))])
        view = guided.compare(self.before, current)
        self.assertEqual(view["expired"], ["APP.29"])
        self.assertIsNone(view["summary"])
        self.assertIsNone(view["current_gate"])

    def test_expired_proof(self):
        current = deepcopy(self.after)
        row = current["result"]["input"]["rows"][0]
        row["proof"] = dict(expires=str(date.today() - timedelta(days=1)))
        self.assertEqual(guided.compare(self.before, current)["expired"], [row["id"]])

    def test_age_limit(self):
        current = deepcopy(self.after)
        row = current["result"]["input"]["rows"][0]
        row["observed_on"] = str(date.today() - timedelta(days=2))
        current["result"]["plan"]["max_age_days"] = {row["id"]: 1}
        self.assertEqual(guided.expired(current, date.today()), {row["id"]})

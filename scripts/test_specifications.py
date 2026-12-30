"""Review receipts, version selection and criterion comparisons on synthetic data."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from catalog import load_rows
from control_quality import guidance
from plan import main
from precision import binding
from procedures import procedure
from report import ROOT, evaluate, read, write_reports
import specifications as specs


class CatalogTests(unittest.TestCase):
    def test_cohorts(self):
        groups = specs.inventory()
        self.assertEqual(groups, json.loads((ROOT / "standards/control-cohorts.json").read_bytes()))
        self.assertEqual([len(g["reviewed"]) for g in groups.values()], [89, 49, 35, 32, 250])
        self.assertEqual([len(g["pending"]) for g in groups.values()], [0, 0, 0, 0, 0])
        self.assertIn("MFA.01", groups["P4"]["reviewed"])

    def test_profile_parity(self):
        files = list((ROOT / "profiles").glob("*.md"))
        self.assertEqual({p.stem for p in files}, {p.stem for p in specs.ROOT.glob("*.json")})
        for path in files:
            source = load_rows(path)
            self.assertEqual(set(source), set(specs._profile(path.stem)))
            for key, pair in source.items():
                row = specs.edition(key)
                self.assertEqual((row["pass_criteria"], row["required_evidence"]), pair, key)
                self.assertIn("profiles/" + path.name, row["references"])
                for ref in row["references"]:
                    self.assertTrue((ROOT / ref).is_file())

    def test_reviewed_content(self):
        groups = specs.inventory()
        for field in ("fail_criteria", "warn_criteria", "evidence_example", "false_positive_conditions",
                      "verification", "remediation", "retest", "applicability"):
            values = [specs.edition(key)[field] for group in groups.values() for key in group["reviewed"]]
            self.assertEqual(len(set(values)), 455, field)

    def test_all_editions(self):
        for path in specs.ROOT.glob("*.json"):
            for key, versions in specs._profile(path.stem).items():
                numbers = []
                for row in versions:
                    specs.validate(row, key)
                    numbers.append(tuple(map(int, row["version"].split("."))))
                self.assertEqual(numbers, sorted(set(numbers)), key)

    def test_no_template_promotion(self):
        item = specs.edition("MFA.02", "1.0.0")
        item.update(status="reviewed", review_required=False, last_reviewed="2026-12-30")
        self.assertRaises(ValueError, specs.validate, item, "MFA.02")

    def test_stale_review(self):
        for field in specs.REVIEW:
            item = specs.edition("AUTH.15")
            item[field] += " Updated"
            self.assertRaises(ValueError, specs.validate, item, "AUTH.15")

    def test_selective_read(self):
        specs._profile.cache_clear()
        text = procedure("QUICK", "detailed", ids=["AUTH.15"])
        self.assertEqual(specs._profile.cache_info().currsize, 1)
        self.assertIn("unassigned privileged role", text)
        self.assertNotIn("AUTH.14", text)

    def test_edition_selection(self):
        previous = procedure("QUICK", ids=["CI.07"], version="1.0.0")
        self.assertIn("synthetic missing-result rejection", previous)
        self.assertNotIn("missing-result release record", previous)
        self.assertRaises(ValueError, specs.edition, "CI.07", "9.9.9")
        self.assertRaises(ValueError, procedure, "QUICK", ids=["AUTH.15", "CI.07"], version="1.0.0")

    def test_unknown_profile(self):
        self.assertRaises(KeyError, specs.edition, "../APP.29")
        with TemporaryDirectory() as tmp, patch.object(specs, "ROOT", Path(tmp)):
            (Path(tmp) / "BOUND.json").write_bytes(b" " * (512 * 1024 + 1))
            with self.assertRaisesRegex(ValueError, "bounded"):
                specs.edition("BOUND.01")
            self.assertRaises(KeyError, specs.edition, "ABSENT.01")

    def test_detached_selection(self):
        guides = guidance({p.stem: p for p in (ROOT / "profiles").glob("*.md")}, ["DEP.08"])
        guides["DEP.08"]["related_controls"].clear()
        self.assertIn("CI.07", specs.edition("DEP.08")["related_controls"])

    def test_plan_pins(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "plan"
            main(["--project", "demo", "--env", "test", "--revision", "r1", "--scope", "demo",
                  "--profiles", "SEC", "--out", str(folder)])
            plan = read("plan", folder / "plan.json")
            self.assertEqual(plan["criteria"], specs.pins(plan["controls"]))
            self.assertFalse((folder / "control-guidance.json").exists())


class EditionTests(unittest.TestCase):
    def setUp(self):
        self.plan = read("plan", ROOT / "assets/plan.json")
        self.data = read("input", ROOT / "assets/input.json")
        self.key = "CI.07"
        self.row = self.data["rows"][-1]
        self.row["id"] = self.key
        self.data.update(rows=[self.row], run_date="2026-12-25")
        self.plan.update(controls=[self.key], required=[self.key], base_ref="release-1",
                         criteria=specs.pins([self.key]))
        record = dict(state="FIXED", severity="High", revision="release-1")
        self.base = dict(version=2, project="demo", env="staging", revision="release-1", catalog="2.0",
                         records=[dict(record, id=self.key, history=[record])], criteria=deepcopy(self.plan["criteria"]))
        old = specs.edition(self.key, "1.0.0")
        self.old = dict(version=old["version"], sha256=specs.criterion(old))

    def test_unchanged_criterion(self):
        result, _ = evaluate(self.plan, self.data, self.base)
        self.assertEqual(result["changes"][self.key], "REGRESSION")

    def test_rule_change(self):
        self.base["criteria"][self.key] = self.old
        before = deepcopy(self.base)
        details = {}
        result, snapshot = evaluate(self.plan, self.data, self.base, details=details)
        self.assertEqual(self.base, before)
        active = deepcopy(self.base)
        record = active["records"][0]
        record["state"] = record["history"][0]["state"] = "OPEN"
        claim = dict(id=self.key, revision=self.plan["revision"], owner="Owner", ticket="D-1",
                     approved="2020-01-01", expires="2099-01-01", reason="Synthetic", compensation="Manual review")
        ledger = dict(project="demo", env="staging", accepted=[claim], false_positives=[])
        review, _ = evaluate(self.plan, self.data, active, ledger)
        self.assertEqual(review["decisions"], {})
        self.assertEqual(len(ledger["accepted"]), 1)
        self.assertEqual(result["changes"][self.key], "CRITERION_CHANGED")
        self.assertEqual(result["gate"], "BLOCK")
        self.assertEqual(snapshot["criteria"], self.plan["criteria"])
        self.assertEqual(snapshot["records"][0]["history"][0], self.base["records"][0]["history"][0])
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "report"
            write_reports(dest, result, snapshot, {}, precision=details)
            self.assertEqual(json.loads((dest / "summary.json").read_bytes())["reassessment"], [self.key])
            self.assertIn("CRITERION_CHANGED", (dest / "FINAL-REPORT.md").read_text("utf8"))

    def test_stale_plan(self):
        self.plan["criteria"][self.key] = self.old
        self.assertRaises(ValueError, evaluate, self.plan, self.data, self.base)

    def test_incomplete_pins(self):
        self.plan["criteria"].clear()
        self.assertRaises(ValueError, evaluate, self.plan, self.data, self.base)

    def test_previous_bindings(self):
        old = specs.edition(self.key, "1.0.0")
        self.assertNotEqual(old["legacy_binding"], binding(self.row)["criterion_sha256"])
        legacy = specs.edition("MFA.02", "1.0.0")
        self.assertNotEqual(legacy["legacy_binding"], binding({"id": "MFA.02"})["criterion_sha256"])

    def test_unversioned_base(self):
        del self.base["criteria"]
        details = {}
        evaluate(self.plan, self.data, self.base, details=details)
        self.assertTrue(details["baseline_unversioned"])

    def test_revision_only(self):
        self.base["criteria"][self.key]["version"] = "1.0.1"
        result, _ = evaluate(self.plan, self.data, self.base)
        self.assertEqual(result["changes"][self.key], "REGRESSION")

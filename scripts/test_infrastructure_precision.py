"""Synthetic P3 replays, using local records only."""
from copy import deepcopy
from datetime import date, timedelta
import unittest

from catalog import load_rows
from control_quality import guidance
from core.records import read_json
from infrastructure import assess, drift
from precision import binding
from report import ROOT, evaluate, read
from specifications import criterion, edition, inventory, pins

PROFILES = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
DATA = ROOT / "assets/infrastructure"
P3 = {"LINUX": 6, "DOCKER": 5, "DB": 4, "WEB": 12, "BACKUP": 5}


def recovery():
    plan = read("plan", ROOT / "assets/plan.json")
    data = read("input", ROOT / "assets/input.json")
    plan.update(criteria=pins(plan["controls"]), required=plan["controls"])
    return plan, data


class InfrastructurePrecision(unittest.TestCase):
    def test_complete_inventory(self):
        ids = [key for path in PROFILES.values() for key in load_rows(path)]
        self.assertEqual(len(ids), 455)
        groups = inventory()
        tracked = [key for group in groups.values() for items in group.values() for key in items]
        self.assertCountEqual(ids, tracked)
        self.assertEqual(len(set(tracked)), 455)
        self.assertEqual({key for key in ids if edition(key)["review_required"]},
                         set(groups["P4"]["pending"]))
        self.assertFalse(groups["P4"]["pending"])

    def test_responsibility_and_editions(self):
        keys = [f"{code}.{i:02}" for code, size in P3.items() for i in range(1, size + 1)]
        self.assertCountEqual(keys, inventory()["P3"]["reviewed"])
        guides = guidance(PROFILES, keys)
        for key in keys:
            with self.subTest(key=key):
                current = guides[key]
                self.assertEqual(edition(key, "1.1.0")["status"], "reviewed")
                expected = "1.2.0" if key in {"WEB.09", "WEB.10", "WEB.11"} else "1.1.0"
                old = edition(key, "1.0.0")
                self.assertEqual(current["version"], expected)
                self.assertNotEqual(criterion(old), criterion(current))
                self.assertNotEqual(old["legacy_binding"], binding({"id": key})["criterion_sha256"])
                self.assertIn("service agreement", current["applicability"])
        for key, source in (("LINUX.02", "Host"), ("DOCKER.01", "Tenant"),
                            ("DB.03", "Provider"), ("WEB.12", "Shared service"),
                            ("BACKUP.03", "Shared service")):
            self.assertTrue(guides[key]["applicability"].startswith(source + " evidence"))

    def test_changed_backup_rule_is_not_a_project_regression(self):
        plan, data = recovery()
        _, base = evaluate(dict(plan, revision="release-1"), dict(data, revision="release-1"))
        key = "BACKUP.03"
        old = edition(key, "1.0.0")
        base["criteria"][key] = dict(version=old["version"], sha256=criterion(old))
        prior = deepcopy(base)
        details = {}
        result, _ = evaluate(dict(plan, base_ref="release-1"), data, base, details=details)
        self.assertEqual(result["changes"][key], "CRITERION_CHANGED")
        self.assertEqual(set(details["reassessment"]), {key})
        self.assertEqual(base, prior)

    def test_backup_success_does_not_prove_recovery(self):
        plan, data = recovery()
        data["rows"][1] = dict(data["rows"][0], id="BACKUP.02", evidence="Separate encrypted vault record")
        data["rows"][2] = dict(id="BACKUP.03", status="MANUAL", verification="UNVERIFIED",
                               evidence="Successful job only. No isolated drill receipt.", review="NOT_REVIEWED")
        result, _ = evaluate(plan, data)
        self.assertNotEqual(result["gate"], "ALLOW")
        self.assertEqual(result["input"]["rows"][2]["status"], "MANUAL")

    def test_recovery_requires_new_receipt(self):
        plan, data = recovery()
        _, baseline = evaluate(plan, data)
        key = "BACKUP.03"
        plan.update(mode="RETEST", controls=[key], required=[key], criteria=pins([key]),
                    base_ref=plan["revision"], revision="release-3")
        row = dict(data["rows"][0], id=key, evidence="R3 isolated database and file restore")
        data.update(rows=[row], revision="release-3")
        with self.assertRaisesRegex(ValueError, "RETEST needs new evidence"):
            evaluate(plan, data, baseline)
        row["retest_evidence"] = "Drill R3 restored copy A in isolation. Integrity and usability accepted."
        result, _ = evaluate(plan, data, baseline)
        self.assertEqual(result["changes"][key], "FIXED")
        self.assertEqual(result["gate"], "ALLOW")


class ServiceBoundaries(unittest.TestCase):
    def setUp(self):
        self.approval = read_json(DATA / "approval.json")
        self.files = {k: read_json(DATA / (k + ".json")) for k in self.approval["files"]}
        self.day = date.fromisoformat(self.approval["as_of"])
        self.support = self.files["support"]["records"][0]

    def test_drift_and_restored_configuration(self):
        settings = self.files["current"]["resources"][0]["settings"]
        original = self.files["baseline"]["resources"][0]["settings"]
        settings.update(original)
        self.assertNotIn("DRIFT_OR_GAPS", assess(self.approval, self.files)["reasons"])
        settings["service_users"] = "f" * 64
        result = assess(self.approval, self.files)
        self.assertTrue(result["advisory"])
        self.assertIn("DRIFT_OR_GAPS", result["reasons"])
        self.assertEqual(result["drift"]["changes"][0]["fields"], ["service_users"])
        self.assertNotIn(settings["service_users"], str(result))
        settings.update(original)
        self.assertFalse(assess(self.approval, self.files)["drift"]["changes"])

    def test_missing_settings_on_both_sides(self):
        for side in ("baseline", "current"):
            self.files[side]["resources"][0]["settings"].pop("log_policy")
        report = drift(self.files["baseline"], self.files["current"], self.approval["profiles"])
        self.assertFalse(report["changes"])
        self.assertEqual([g["snapshot"] for g in report["gaps"]], ["baseline", "current"])
        self.assertIn("DRIFT_OR_GAPS", assess(self.approval, self.files)["reasons"])

    def test_lifecycle_cutoffs(self):
        warning = self.approval["warn_days"]
        for days, state in ((-1, "EOL"), (0, "EOL"), (1, "ENDING_SOON"),
                            (warning, "ENDING_SOON"), (warning + 1, "SUPPORTED")):
            with self.subTest(days=days):
                self.support["eol"] = str(self.day + timedelta(days=days))
                result = assess(self.approval, self.files)
                self.assertEqual(result["lifecycle"][0]["status"], state)
                self.assertEqual("LIFECYCLE_REVIEW" in result["reasons"], state != "SUPPORTED")

    def test_supported_but_stale(self):
        self.support.update(eol=str(self.day + timedelta(days=365)), refresh=str(self.day))
        result = assess(self.approval, self.files)
        self.assertEqual(result["lifecycle"][0]["status"], "SUPPORTED")
        self.assertTrue(result["lifecycle"][0]["stale"])
        self.assertIn("LIFECYCLE_REVIEW", result["reasons"])

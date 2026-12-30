"""Synthetic P2 decisions. No target, credentials or live requests."""
from datetime import date, timedelta
import unittest

from control_quality import guidance
from precision import binding
from report import ROOT, evaluate, read
from specifications import criterion, edition, inventory, pins

PROFILES = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
# Control, observed failure, approved absence, incomplete record, alternate
# explanation and independent post-correction observation.
CASES = [
    ("WP.04", "Network administrator can save PHP in production",
     "Inventory S1 contains only offline development sites", "Editor menu screenshot alone",
     "read-only view", "Production theme and plugin writes denied to site and network administrators"),
    ("WPL.01", "Valid nonce permits a write by an unrelated user",
     "Inventory P2 lists only a static block without privileged actions or writes", "Nonce helper name only",
     "shared dispatcher", "Denied wrong capability and invalid nonce separately with unchanged stored state"),
    ("WOO.02", "Live store routes to a sandbox account",
     "Inventory G3 lists no payment gateway in this catalog-only store", "Gateway package list without mode",
     "saved but disabled", "Store A resolves the approved live account and store B its assigned sandbox"),
    ("LAR.08", "Ordinary user receives a diagnostic dashboard",
     "Inventory L4 confirms neither dashboard is deployed", "Default service provider example only",
     "development-only route", "Both dashboards deny ordinary accounts and admit the designated operator"),
    ("SYMFONY.02", "Earlier public match permits a restricted write",
     "Inventory F5 lists a console-only process without HTTP routes", "Rule excerpt without ordering",
     "different request method", "Resolved first matches allow public reads and deny unauthorized writes"),
]


def fixture(key, observation):
    plan = read("plan", ROOT / "assets/plan.json")
    data = read("input", ROOT / "assets/input.json")
    plan.update(controls=[key], required=[], criteria=pins([key]), scope="Synthetic P2 fixture")
    row = dict(data["rows"][-1], id=key, title=observation, evidence="R2 decision record. " + observation,
               verification="TEST_VERIFIED", review_note="Independent synthetic assessment",
               impact=edition(key)["fail_criteria"], fix=edition(key)["remediation"], retest=edition(key)["retest"])
    data.update(rows=[row], run_date=str(date.today()))
    return plan, data


class FrameworkPrecision(unittest.TestCase):
    def test_edition_boundary(self):
        cohort = inventory()["P2"]
        self.assertFalse(cohort["pending"])
        keys = cohort["reviewed"]
        self.assertEqual(len(keys), 35)
        self.assertEqual({k.split(".")[0] for k in keys}, {case[0].split(".")[0] for case in CASES})
        guides = guidance(PROFILES, keys)
        revision_only = {"LAR.01", "LAR.02", "LAR.03", "LAR.04", "LAR.11", "SYMFONY.03", "SYMFONY.06"}
        for key in keys:
            with self.subTest(key=key):
                row = guides[key]
                self.assertEqual(row["version"], "1.1.0")
                self.assertNotEqual(criterion(row), criterion(edition(key, "1.0.0")))
                if key.startswith("WPL.") or key in revision_only:
                    self.assertTrue(row["required_evidence"].startswith("Revision evidence"))
                    self.assertIn("Require deployment evidence if", row["verification"])
                else:
                    self.assertTrue(row["required_evidence"].startswith("Deployment evidence required"))

    def test_applicable(self):
        for key, failure, *_ in CASES:
            with self.subTest(key=key):
                plan, data = fixture(key, failure)
                result, snapshot = evaluate(plan, data)
                self.assertEqual(result["gate"], "BLOCK")
                self.assertEqual(snapshot["records"][0]["state"], "OPEN")

    def test_approved_absence(self):
        for key, failure, absence, *_ in CASES:
            with self.subTest(key=key):
                plan, data = fixture(key, failure)
                data["rows"] = [dict(id=key, status="N/A", verification="UNVERIFIED",
                                     review="NOT_REVIEWED", evidence=absence)]
                result, snapshot = evaluate(plan, data)
                self.assertEqual(result["gate"], "REVIEW")
                self.assertFalse(snapshot["records"])

    def test_missing_proof(self):
        for key, failure, _, partial, *_ in CASES:
            with self.subTest(key=key):
                plan, data = fixture(key, failure)
                data["rows"] = [dict(id=key, status="MANUAL", verification="UNVERIFIED",
                                     review="NOT_REVIEWED", evidence=partial)]
                result, _ = evaluate(plan, data)
                self.assertEqual(result["gate"], "REVIEW")
                self.assertFalse(result["decisions"])

    def test_independent_false_positive(self):
        today = date.today()
        for key, failure, _, _, alternate, _ in CASES:
            with self.subTest(key=key):
                plan, data = fixture(key, failure)
                reason = edition(key)["false_positive_conditions"]
                self.assertIn(alternate, reason)
                item = dict(id=key, revision=plan["revision"], reason=reason, owner="Synthetic owner",
                            reviewer="Independent reviewer", owner_confirmed=True, ticket="S-27",
                            compensation="Recorded independent check", approved=str(today - timedelta(days=1)),
                            expires=str(today + timedelta(days=1)), **binding(data["rows"][0]))
                ledger = dict(project=plan["project"], env=plan["env"], accepted=[], false_positives=[item])
                # New findings cannot inherit a dismissal, even with a trusted record.
                new, _ = evaluate(plan, data, exceptions=ledger, trusted=True)
                self.assertFalse(new["decisions"])
                _, baseline = evaluate(dict(plan, revision="release-1"), dict(data, revision="release-1"))
                plan["base_ref"] = "release-1"
                untrusted, _ = evaluate(plan, data, baseline, exceptions=ledger)
                self.assertFalse(untrusted["decisions"])
                confirmed, _ = evaluate(plan, data, baseline, exceptions=ledger, trusted=True)
                self.assertEqual(confirmed["decisions"][key], "FALSE_POSITIVE")

    def test_verified_correction(self):
        for key, failure, *_, receipt in CASES:
            with self.subTest(key=key):
                plan, data = fixture(key, failure)
                _, baseline = evaluate(plan, data)
                plan.update(mode="RETEST", base_ref=plan["revision"], revision="release-3", required=[key])
                data.update(revision="release-3", rows=[dict(id=key, status="PASS", verification="TEST_VERIFIED",
                            review="NOT_REVIEWED", evidence="R3 correction. " + receipt)])
                with self.assertRaisesRegex(ValueError, "RETEST needs new evidence"):
                    evaluate(plan, data, baseline)
                data["rows"][0]["retest_evidence"] = receipt
                result, snapshot = evaluate(plan, data, baseline)
                self.assertEqual(result["changes"][key], "FIXED")
                self.assertEqual(snapshot["records"][0]["state"], "FIXED")
                self.assertEqual(baseline["records"][0]["state"], "OPEN")

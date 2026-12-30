"""Release 1.2 contract tests using only synthetic records."""
from copy import deepcopy
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest

from catalog import load_controls, load_rows
from reliability import CATALOG, select_profiles
from report import ROOT, evaluate, read, validate, write_reports
from resume import resume


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.available = {p.stem for p in (ROOT / "profiles").glob("*.md")}
        self.plan = read("plan", ROOT / "assets/plan.json")
        self.data = read("input", ROOT / "assets/input.json")
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dest = Path(self.tmp.name) / "report"

    def exercise(self, platform, code, companions=()):
        selected = select_profiles({"platform": platform}, self.available)
        self.assertEqual(selected.count(code), 1)
        self.assertTrue(set(companions) <= set(selected))
        controls = list(load_controls(ROOT / "profiles" / (code + ".md")))
        self.assertEqual(controls, [f"{code}.{n:02d}" for n in range(1, 11 if code == "EMAIL" else 8)])
        self.plan.update(catalog=CATALOG, controls=controls, required=[controls[0]])
        self.data["rows"] = [dict(self.data["rows"][0], id=key, evidence="Synthetic record " + key)
                             for key in controls]
        passed, _ = evaluate(self.plan, self.data)
        self.assertEqual(passed["gate"], "ALLOW")
        self.data["rows"][0].update(status="MANUAL", verification="UNVERIFIED")
        result, snapshot = evaluate(self.plan, self.data)
        self.assertEqual(result["gate"], "BLOCK")
        self.assertEqual(result["coverage"]["evaluated"], len(controls) - 1)
        write_reports(self.dest, result, snapshot, {})
        self.assertEqual(read("report", self.dest / "final.json"), result)
        self.assertIn(controls[-1], (self.dest / "report.html").read_text("utf8"))

    def test_privacy_in_default_plan(self):
        self.assertIn("PRIV", select_profiles({"platform": "php"}, self.available))
        controls = load_controls(ROOT / "profiles/PRIV.md")
        self.assertEqual(list(controls), [f"PRIV.{i:02d}" for i in range(1, 14)])

    def test_outbound_mail_selection(self):
        meta = {"platform": "laravel", "sends_email": True}
        self.assertIn("EMAIL", select_profiles(meta, self.available))
        meta["services"] = ["EMAIL"]
        self.assertEqual(select_profiles(meta, self.available).count("EMAIL"), 1)
        self.assertNotIn("EMAIL", select_profiles({"platform": "laravel"}, self.available))

    def test_mail_flag_requires_boolean(self):
        for invalid in (1, "false", None):
            with self.assertRaises(ValueError):
                select_profiles({"platform": "php", "sends_email": invalid}, self.available)

    def test_marketplace(self):
        self.exercise("magento-marketplace", "MARKET", ["MEX"])
        self.assertNotIn("MAG", select_profiles({"platform": "magento-marketplace"}, self.available))

    def test_erp(self):
        self.exercise("erp-integration", "ERP")

    def test_saas(self):
        self.exercise("saas", "SAAS", ["AUTH", "PRIV"])

    def test_payments(self):
        self.exercise("payment-gateway", "PAY", ["EC"])

    def test_adobe(self):
        self.exercise("adobe-commerce", "ADOBE", ["MEX", "MAG", "EC"])

    def test_checkout(self):
        self.exercise("hyva-checkout", "HYVAC", ["HYVA", "EC", "MEX"])

    def test_symfony(self):
        self.exercise("symfony", "SYMFONY")

    def test_laminas(self):
        self.exercise("laminas", "LAMINAS")

    def test_rest(self):
        self.exercise("rest-api", "REST")

    def test_graphql(self):
        self.exercise("graphql", "GQL")

    def test_email(self):
        self.exercise("email", "EMAIL")

    def test_object_storage(self):
        self.exercise("object-storage", "S3")

    def test_cpanel(self):
        self.exercise("cpanel", "CPANEL")

    def test_supply_chain(self):
        self.exercise("supply-chain", "SUPPLY", ["DEP", "CI"])

    def test_ai_application(self):
        self.exercise("ai-application", "AI", ["PRIV"])

    def test_combined_commerce(self):
        meta = json.loads((ROOT / "assets/commerce.json").read_text("utf8"))
        meta["services"].extend(["MAG", "WEB", "PAY"])
        profiles = select_profiles(meta, self.available)
        self.assertTrue({"WEB", "S3", "HYVAC", "ADOBE", "PAY", "ERP"} <= set(profiles))
        self.assertEqual(len(profiles), len(set(profiles)))

    def test_unavailable_companion(self):
        with self.assertRaises(ValueError):
            select_profiles({"platform": "hyva-checkout"}, self.available - {"HYVA"})

    def test_missing_evidence_column(self):
        path = Path(self.tmp.name) / "S3.md"
        source = ROOT / "profiles/S3.md"
        criterion, evidence = load_rows(source)["S3.01"]
        original = f"| S3.01 | {criterion} | {evidence} |"
        empty = f"| S3.01 | {criterion} |  |"
        text = source.read_text("utf8")
        self.assertIn(original, text)
        path.write_text(text.replace(original, empty, 1), "utf8")
        with self.assertRaisesRegex(ValueError, "missing evidence in S3"):
            load_controls(path)

    def test_missing_owner(self):
        path = Path(self.tmp.name) / "ERP.md"
        text = (ROOT / "profiles/ERP.md").read_text("utf8")
        path.write_text(text.replace("Control owner", "Role"), "utf8")
        with self.assertRaises(ValueError):
            load_controls(path)

    def test_invalid_profile_prefix(self):
        path = Path(self.tmp.name) / "REST.md"
        text = (ROOT / "profiles/REST.md").read_text("utf8")
        path.write_text(text.replace("REST.01", "GQL.01"), "utf8")
        with self.assertRaises(ValueError):
            load_controls(path)

    def test_previous_snapshot_preserved(self):
        _, previous = evaluate(self.plan, self.data)
        previous["catalog"] = "1.1"
        original = deepcopy(previous)
        self.plan.update(catalog=CATALOG, base_ref=previous["revision"], revision="release-3")
        self.data.update(revision="release-3")
        result, current = evaluate(self.plan, self.data, previous)
        self.assertEqual(previous, original)
        self.assertEqual(current["catalog"], "2.0")
        self.assertEqual(current["records"][0]["history"][0], original["records"][0]["history"][0])
        self.assertEqual(result["changes"]["BACKUP.03"], "EXISTING")

    def test_resume_unchanged_legacy_plan(self):
        self.plan["catalog"] = "1.1"
        self.data["stop"] = "INTERRUPTED"
        result, _ = evaluate(self.plan, self.data)
        resume(self.plan, result, self.dest)
        self.assertEqual(read("plan", self.dest / "plan.json"), self.plan)
        with self.assertRaises(ValueError):
            resume(dict(self.plan, catalog=CATALOG), result, self.dest)

    def test_future_catalog_rejected(self):
        with self.assertRaises(ValueError):
            validate("plan", dict(self.plan, catalog="9.9"))


if __name__ == "__main__":
    unittest.main()

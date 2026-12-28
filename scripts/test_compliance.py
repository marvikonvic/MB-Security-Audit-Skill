"""Synthetic evidence and compatibility tests for the nine local crosswalks."""
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from catalog import load_controls
from compliance import KEYS, control_metadata, outcome, prepare, registry, select
from report import ROOT, evaluate, read, validate, write_reports
from resume import resume


class ComplianceTests(unittest.TestCase):
    def setUp(self):
        self.plan = read("plan", ROOT / "assets/plan.json")
        self.plan.update(mode="COMPLIANCE", catalog="1.2", standard="ALL")
        self.data = read("input", ROOT / "assets/input.json")
        self.data["run_date"] = str(date.today())
        self.rows = self.data["rows"]
        self.book = registry()
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dest = Path(self.tmp.name) / "result"

    def run_matrix(self, standard="ALL", extra=()):
        self.plan["standard"] = standard
        prepare(self.plan, self.rows, list(extra))
        return evaluate(self.plan, self.data)[0]["compliance"]

    def framework(self, key, version, count, sample):
        matrix = self.run_matrix(key)
        self.assertEqual(list(matrix["frameworks"]), [key])
        entry = matrix["frameworks"][key]
        self.assertEqual(entry["edition"], version)
        self.assertEqual(len(entry["items"]), count)
        self.assertEqual(sum(entry["counts"].values()), count)
        self.assertTrue(entry["url"].startswith("https://"))
        self.assertIn(sample, [item["id"] for item in entry["items"]])

    def test_asvs(self):
        self.framework("ASVS", "5.0.0", 66, "V7.4.1")
        self.assertTrue(all(i["level"] in {"L1", "L2", "L3"} for i in self.book["ASVS"]["items"]))

    def test_owasp(self):
        self.framework("TOP10", "2025", 10, "A10:2025")

    def test_api(self):
        self.framework("API10", "2023", 10, "API10:2023")

    def test_cwe(self):
        self.framework("CWE", "4.17", 18, "CWE-20")

    def test_cis(self):
        self.framework("CIS", "1.6.0", 7, "5.32")

    def test_pci(self):
        self.framework("PCI", "4.0.1", 8, "6.4.3")

    def test_gdpr(self):
        self.framework("GDPR", "EU 2016/679", 13, "32(1)(c)")

    def test_iso(self):
        self.framework("ISO27001", "2022", 14, "A.8.13")

    def test_nist(self):
        self.framework("NIST", "2.0", 11, "PR.DS-11")

    def test_crosswalk_integrity(self):
        self.plan["controls"] = [code for p in (ROOT / "profiles").glob("*.md") for code in load_controls(p)]
        controls = control_metadata(self.plan, self.book)
        self.assertEqual(len(controls), 455)
        self.assertTrue(all(c["title"] and c["category"] and c["evidence"] and c["evidence_type"]
                            and c["suggested_severity"] for c in controls.values()))
        links = 0
        for section in self.book.values():
            ids = set()
            for item in section["items"]:
                self.assertNotIn(item["id"], ids)
                ids.add(item["id"])
                codes = item["controls"]
                self.assertEqual(len(set(codes)), len(codes))
                self.assertTrue(set(codes) <= controls.keys())
                links += len(codes)
        self.assertEqual(links, 426)
        mapped = {k for k, v in controls.items() if v["references"] != "UNMAPPED"}
        self.assertEqual(len(mapped), 261)
        self.assertEqual(len({k.split(".")[0] for k in mapped}), 61)

    def test_all(self):
        matrix = self.run_matrix()
        self.assertEqual(list(matrix["frameworks"]), list(KEYS))
        self.assertEqual(sum(len(s["items"]) for s in matrix["frameworks"].values()), 193)
        self.assertEqual(len(matrix["controls"]), 3)

    def test_normalized_selection(self):
        self.assertEqual(select("nist, gdpr"), ["NIST", "GDPR"])

    def test_unknown_standard(self):
        with self.assertRaises(ValueError):
            select("NIST,NEW")

    def test_duplicate_standard(self):
        with self.assertRaises(ValueError):
            select("NIST,nist")

    def test_extra_requirement(self):
        matrix = self.run_matrix("GDPR", ["GDPR:15(1)"])
        self.assertEqual(matrix["frameworks"]["GDPR"]["items"][-1]["status"], "UNMAPPED")

    def test_undeclared_requirement(self):
        with self.assertRaises(ValueError):
            self.run_matrix("GDPR", ["CIS:4.15"])

    def test_duplicate_reference(self):
        with self.assertRaises(ValueError):
            self.run_matrix("CIS", ["CIS:5.32"])

    def test_changed_tag(self):
        prepare(self.plan, self.rows, [])
        self.rows[0]["standard"] = "false"
        with self.assertRaises(ValueError):
            evaluate(self.plan, self.data)

    def test_missing_version(self):
        self.plan["mapping_version"] = "9.9"
        with self.assertRaises(ValueError):
            validate("plan", self.plan)

    def test_no_link(self):
        matrix = self.run_matrix("CIS")
        self.assertEqual(len(matrix["unmapped_controls"]), 3)
        self.assertEqual(matrix["frameworks"]["CIS"]["counts"], {"OUT_OF_SCOPE": 6, "UNMAPPED": 1})

    def test_partial_evidence(self):
        self.assertEqual(outcome(["a", "b"], {"a": {"status": "PASS"}}, {}), "REVIEW")

    def test_na(self):
        self.assertEqual(outcome(["a"], {"a": {"status": "N/A"}}, {}), "NOT_APPLICABLE")

    def test_pass_only(self):
        self.assertEqual(outcome(["a"], {"a": {"status": "PASS"}}, {}), "EVIDENCED")

    def test_exception(self):
        self.assertEqual(outcome(["a"], {"a": {"status": "FAIL"}}, {"a": "ACCEPTED"}), "EXCEPTION")

    def test_failure_precedence(self):
        rows = {"a": {"status": "FAIL"}, "b": {"status": "FAIL"}}
        self.assertEqual(outcome(["a","b"], rows, {"b": "ACCEPTED"}), "FINDING")

    def test_no_gate_override(self):
        matrix = self.run_matrix("NIST")
        self.assertEqual(matrix["frameworks"]["NIST"]["counts"]["FINDING"], 1)
        result, _ = evaluate(self.plan, self.data)
        self.assertEqual(result["gate"], "BLOCK")
        self.assertEqual(result["coverage"]["evaluated"], 2)

    def test_old_manual(self):
        self.plan["standard"] = "Prior policy"
        for row in self.rows:
            row["standard"] = "Manual review"
        self.assertNotIn("compliance", evaluate(self.plan, self.data)[0])

    def test_evidence_age(self):
        self.plan["max_age_days"] = {"BACKUP.01": 30}
        self.rows[0]["observed_on"] = str(date.today() - timedelta(days=31))
        with self.assertRaises(ValueError):
            self.run_matrix()
        self.rows[0]["observed_on"] = str(date.today())
        info = self.run_matrix()["controls"]["BACKUP.01"]
        self.assertEqual(info["max_age_days"], 30)
        self.assertTrue(info["required"])
        self.assertEqual(info["environment"], self.plan["env"])

    def test_resume(self):
        self.data["stop"] = "INTERRUPTED"
        self.run_matrix("NIST")
        resume(self.plan, evaluate(self.plan, self.data)[0], self.dest)
        self.assertEqual(read("plan", self.dest / "plan.json"), self.plan)

    def test_html_and_redaction(self):
        self.rows[0]["evidence"] = "<example> password=secretExample"
        prepare(self.plan, self.rows, [])
        write_reports(self.dest, *evaluate(self.plan, self.data), {})
        matrix = read("compliance", self.dest / "compliance.json")
        self.assertEqual(read("report", self.dest / "final.json")["compliance"], matrix)
        for file in ("COMPLIANCE.md", "FINAL-REPORT.md", "report.html", "compliance.json", "final.json"):
            text = (self.dest / file).read_text("utf8")
            self.assertNotIn("secretExample", text)
            self.assertIn("PR.DS-11", text)
            if file.endswith("html"):
                self.assertNotIn("<example>", text)

    def test_unrelated_mode(self):
        prepare(self.plan, self.rows, [])
        self.plan["mode"] = "FULL"
        with self.assertRaises(ValueError):
            evaluate(self.plan, self.data)


if __name__ == "__main__":
    unittest.main()

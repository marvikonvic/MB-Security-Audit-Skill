"""Verify routing, privacy and presentation invariants using synthetic reports."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

import brief
import mb_audit
import procedures as proc
from report import ROOT


def invoke(*args):
    with redirect_stdout(StringIO()) as stream:
        code = mb_audit.run(list(map(str, args)))
    return code, stream.getvalue()


class ReportPrivacyTests(unittest.TestCase):
    def test_argument_error(self):
        with redirect_stderr(StringIO()) as errors, self.assertRaises(SystemExit):
            invoke("report", "--redaction", "/home/PRIVATE_NAME/input")
        self.assertNotIn("PRIVATE_NAME", errors.getvalue())

    def test_export_cannot_override_mode(self):
        with TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            invoke("export", "--manifest", ROOT / "assets/portfolio/manifest.json",
                   "--mode", "PORTFOLIO_REVIEW", "--out", Path(tmp)/"out", "--reviewer", "QA")

    def test_export_trail_and_console(self):
        import shutil
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "PRIVATE_ROOT"
            shutil.copytree(ROOT / "assets/portfolio", root)
            path = root / "manifest.json"
            manifest = json.loads(path.read_bytes())
            entry = manifest["clients"]["Atlas"]["snapshots"][0]
            original = root / "Atlas" / entry["file"]
            entry["file"] = "PRIVATE_NAME.json"
            original.rename(root / "Atlas" / entry["file"])
            path.write_text(json.dumps(manifest), "utf8")
            out = root / "out"
            code, output = invoke("export", "--manifest", path, "--out", out, "--client", "Atlas",
                                  "--reviewer", "PRIVATE_REVIEWER", "--redaction", "standard")
            self.assertEqual(code, 0)
            self.assertNotRegex(output + (out/"trail.json").read_text("utf8"), "PRIVATE_|Boreal")


class ProcedureTests(unittest.TestCase):
    def test_safety(self):
        self.assertEqual(set(proc.ROUTES), set(proc.TASKS))
        for mode in proc.ROUTES.keys() - {"SELF_TEST"}:
            for level in proc.LEVELS:
                page = proc.procedure(mode, level)
                self.assertIn(proc.document("references/safety.md"), page)
                self.assertIn(proc.TASKS[mode], page)
                if proc.ROUTES[mode][1].startswith("plan"):
                    self.assertIn(proc.document("references/decisions.md"), page)

    def test_self_test_only(self):
        self.assertNotIn("synthetic", proc.procedure("SELF_TEST", examples=True).lower())

    def test_selected_rows(self):
        text = proc.procedure("QUICK", ids=["APP.29"])
        self.assertIn("Classified storage inventory", text)
        self.assertNotIn("APP.28", text)

    def test_mapping_scope(self):
        text = proc.procedure("COMPLIANCE", ids=["APP.01"], standards=["ASVS"])
        self.assertIn("V1.2.4 → APP.01", text)
        self.assertNotIn("V1.2.5 →", text)

    def test_unknown_selector(self):
        for options in (dict(ids=["../APP.01"]), dict(standards=["unknown"])):
            with self.assertRaises(KeyError):
                proc.procedure("QUICK", **options)

    def test_examples_opt_in(self):
        self.assertNotIn("Synthetic read-only examples", proc.procedure("QUICK"))
        self.assertIn("Synthetic read-only examples", proc.procedure("QUICK", examples=True))

    def test_expansion(self):
        pages = [proc.procedure("QUICK", level) for level in proc.LEVELS]
        self.assertLess(len(pages[0]), len(pages[1]))
        self.assertLess(len(pages[1]), len(pages[2]))


class ProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = TemporaryDirectory()
        cls.addClassCleanup(root.cleanup)
        cls.runs = {}
        for level in proc.LEVELS:
            folder = Path(root.name) / level
            code, text = invoke("report", "--reviewer", "QA", "--plan", ROOT / "assets/plan.json",
                                "--input", ROOT / "assets/input.json", "--out", folder, "--ci", "--context", level)
            cls.runs[level] = (folder, text.split("TRAIL ")[-1].strip(), code)

    def view(self, command, *args):
        folder, anchor, _ = self.runs["standard"]
        code, data = invoke(command, "--folder", folder, "--anchor", anchor, *args)
        self.assertEqual(code, 0)
        result = json.loads(data)
        self.assertEqual(result["summary"]["gate"], "BLOCK")
        self.assertIn("BACKUP.03", result["summary"]["blockers"])
        return result

    def test_parity(self):
        for name in ("final", "policy", "baseline", "accepted-risks", "false-positives", "summary"):
            self.assertEqual(len({(folder / (name + ".json")).read_bytes()
                                  for folder, _, _ in self.runs.values()}), 1)
        self.assertEqual({code for _, _, code in self.runs.values()}, {1})

    def test_summary(self):
        summary = self.view("summary")["summary"]
        self.assertEqual((summary["evaluated"], summary["total"], summary["coverage"]), (2, 3, 66.67))
        self.assertEqual(summary["severity"]["High"], 1)
        self.assertEqual(summary["priority_ids"][0], "BACKUP.03")

    def test_empty_filter(self):
        self.assertEqual(self.view("findings", "--severity", "Low")["items"], [])

    def test_findings(self):
        self.assertEqual(self.view("findings", "--severity", "High")["items"][0]["id"], "BACKUP.03")

    def test_control_privacy(self):
        item = self.view("control", "BACKUP.01")["items"][0]
        self.assertEqual(item["status"], "PASS")
        self.assertNotIn("evidence", item)

    def test_gaps(self):
        items = self.view("evidence", "--missing", "--context", "minimal")["items"]
        self.assertEqual([item["id"] for item in items], ["BACKUP.02"])

    def test_changes(self):
        self.assertEqual(self.view("changes", "--new")["items"][0]["change"], "NEW")

    def test_exceptions(self):
        self.assertEqual(self.view("exceptions", "--expiring")["exceptions"], [])

    def test_expiry_boundaries(self):
        data = {"final": {"input": {"rows": []}}, "summary": {"conflicts": 0, "missing_evidence": [],
                "uncertain": []}, "accepted-risks": [dict(id="APP.01", expires="2026-12-" + day)
                for day in ("01", "31")], "false-positives": [dict(id="APP.02", expires="2027-01-01")]}
        args = SimpleNamespace(command="exceptions", as_of="2026-12-01", expiring=True, context="standard")
        items = brief.select(args, data.__getitem__)["exceptions"]
        self.assertEqual([i["expired"] for i in items], [True, False])

    def test_anchor_required(self):
        with self.assertRaises(ValueError):
            invoke("summary", "--folder", self.runs["minimal"][0], "--anchor", "0" * 64)

    def test_modified_summary(self):
        folder, anchor, _ = self.runs["detailed"]
        path = folder / "summary.json"
        original = path.read_bytes()
        self.addCleanup(path.write_bytes, original)
        path.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            invoke("summary", "--folder", folder, "--anchor", anchor)

    def test_conflict_visible(self):
        info = brief.present(dict(conflicts=1, uncertain=["APP.01"], missing_evidence=[]), "minimal")
        self.assertEqual(info["review"], "evidence-conflicts.json")
        self.assertIn("gaps", info)

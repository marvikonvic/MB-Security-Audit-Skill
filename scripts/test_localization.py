"""Locale selection, source preservation and legacy migration with synthetic inputs."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import readiness
import mb_audit
import compliance
import integrations
import release_review
from report import evaluate, read, write_reports
from report_languages import LANGUAGES, labels
from test_portfolio import text_of

ASSETS = readiness.ROOT / "assets"
ORIGINAL = "Доказ из записа · Obuhvat · Čuvati original"


class LocalizationTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.out = self.folder / "case"
        self.plan = read("plan", ASSETS/"plan.json")
        self.data = read("input", ASSETS/"input.json")
        self.data["rows"][0]["evidence"] = ORIGINAL

    def render(self, **options):
        result, baseline = evaluate(self.plan, self.data)
        write_reports(self.out, result, baseline, {}, **options)
        return result

    def text(self, name):
        return (self.out / name).read_text("utf8")

    def report(self, *options):
        with redirect_stdout(StringIO()):
            return mb_audit.run(["report", "--reviewer", "QA", "--plan", str(ASSETS/"plan.json"),
                                 "--input", str(ASSETS/"input.json"), "--out", str(self.out), *options])

    def policy(self, language, dashboard="en"):
        path = self.folder / "policy.json"
        path.write_text(json.dumps({"version": "2.0.0", "reporting": {
            "language": language, "dashboard_language": dashboard, "formats": ["md"]}}), "utf8")
        return str(path)

    def test_default_generated_text(self):
        self.render()
        self.assertIn(ORIGINAL, self.text("FINAL-REPORT.md"))
        self.assertEqual(json.loads(self.text("final.json"))["input"]["rows"][0]["evidence"], ORIGINAL)
        for path in self.out.glob("*.md"):
            self.assertNotRegex(path.read_text("utf8").replace(ORIGINAL, ""),
                                r"Obuhvat|Prioriteti|Plan ispravki|Nalazi|Otvorena pitanja|Istorija po|Promene|Ponovna potvrda")
        self.assertIn("## Priorities", self.text("EXECUTIVE-SUMMARY.md"))
        self.assertIn("## Findings", self.text("FINAL-REPORT.md"))
        self.assertIn('<html lang="en">', self.text("report.html"))

    def test_serbian_latin_narrative(self):
        self.render(language="sr-Latn")
        self.assertIn("## Prioriteti", self.text("EXECUTIVE-SUMMARY.md"))
        self.assertIn("## Nalazi", self.text("FINAL-REPORT.md"))
        self.assertIn(ORIGINAL, self.text("FINAL-REPORT.md"))
        self.assertIn('<html lang="en">', self.text("report.html"))

    def test_dashboard_is_independent(self):
        self.render(dashboard_language="sr-Latn")
        self.assertIn('<html lang="sr-Latn">', self.text("report.html"))
        self.assertIn("## Priorities", self.text("FINAL-REPORT.md"))

    def test_policy_overrides_defaults(self):
        self.report("--company", self.policy("sr-Latn", "sr-Latn"))
        self.assertIn("## Nalazi", self.text("FINAL-REPORT.md"))
        self.assertIn('<html lang="sr-Latn">', self.text("report.html"))
        self.assertIn("Tehnički", self.text("distribution/report.md"))

    def test_cli_overrides_policy(self):
        self.report("--company", self.policy("sr-Latn", "sr-Latn"), "--language", "en",
                    "--dashboard-language", "en")
        self.assertIn("## Findings", self.text("FINAL-REPORT.md"))
        self.assertIn("Technical report", self.text("distribution/report.md"))
        self.assertIn('<html lang="en">', self.text("report.html"))
        self.assertEqual(json.loads(self.text("policy.json"))["effective"]["values"]["language"], "sr-Latn")

    def test_other_export_locale(self):
        self.report("--company", self.policy("fr"))
        self.assertIn("## Findings", self.text("FINAL-REPORT.md"))
        self.assertIn("Rapport technique", self.text("distribution/report.md"))

    def test_legacy_cli_guidance(self):
        for command in ("export", "portfolio", "report", "compliance", "release-review"):
            for value in ("sr", "sr-Cyrl"):
                error = StringIO()
                with redirect_stderr(error), self.assertRaises(SystemExit):
                    mb_audit.parser_for(command).parse_args(["--language", value])
                self.assertIn("sr-Latn", error.getvalue())
        self.assertNotIn("sr-Cyrl", LANGUAGES)

    def test_legacy_policy_guidance(self):
        for lang, dashboard in (("sr-Cyrl", "en"), ("en", "sr-Cyrl")):
            error = StringIO()
            with redirect_stderr(error), self.assertRaises(ValueError):
                self.report("--company", self.policy(lang, dashboard))
            self.assertIn("sr-Latn", error.getvalue())
            self.assertFalse(self.out.exists())

    def test_release_default(self):
        self.plan = read("plan", ASSETS/"release-plan.json")
        self.data = read("input", ASSETS/"release-input.json")
        self.data["release"]["areas"]["rollback"]["reason"] = ORIGINAL
        result = self.render()
        self.assertIn("Rollback / PENDING / " + ORIGINAL, self.text("RELEASE-REVIEW.md"))
        self.assertIn("Manual approval is required", self.text("EXECUTIVE-SUMMARY.md"))
        self.assertEqual(result["release_review"]["decision"], "HOLD")
        self.assertNotIn("Povratak na prethodnu verziju", self.text("release-review.json"))

    def test_release_latin(self):
        self.plan = read("plan", ASSETS/"release-plan.json")
        self.data = read("input", ASSETS/"release-input.json")
        self.render(language="sr-Latn")
        self.assertIn("## Dokazi i odgovornosti", self.text("RELEASE-REVIEW.md"))

    def test_placeholders_remain_incomplete(self):
        for language in ("en", "sr-Latn"):
            review = release_review.prepare("release-2", language)
            self.assertIn(review["approver"].casefold(), release_review.PLACEHOLDERS)
            self.assertIn(review["areas"]["tests"]["reason"].casefold(), release_review.PLACEHOLDERS)

    def test_compliance_notice_and_scope(self):
        self.plan.update(mode="COMPLIANCE", catalog="1.2", standard="ALL")
        compliance.prepare(self.plan, self.data["rows"], [])
        self.render()
        self.assertIn("Outside plan", self.text("COMPLIANCE.md"))
        self.assertNotIn("Van plana", self.text("COMPLIANCE.md"))
        self.assertIn("No certification", self.text("COMPLIANCE.md"))
        self.out = self.folder / "latin"
        self.render(language="sr-Latn")
        self.assertIn("Van plana", self.text("COMPLIANCE.md"))
        self.assertIn("Usklađenost", self.text("COMPLIANCE.md"))

    def test_english_editable_labels(self):
        with redirect_stdout(StringIO()):
            mb_audit.run(["export", "--reviewer", "QA", "--client", "Atlas",
                          "--manifest", str(ASSETS/"portfolio/manifest.json"), "--out", str(self.out)])
        for suffix in ("docx", "xlsx", "pdf", "csv", "md", "html"):
            content = text_of(self.out / ("report." + suffix))
            if suffix == "pdf":
                # Qt text extraction can separate words with tabs on Linux.
                content = " ".join(content.split())
            self.assertIn(labels("en")["history"], content)
            self.assertNotIn(labels("sr-Latn")["history"], content)

    def test_integrations_latin(self):
        integrations.export(ASSETS/"integrations-plan.json", sorted((ASSETS/"integrations").glob("*.json")),
                            self.out, "sr-Latn")
        self.assertIn("Neslaganja", self.text("REVIEW.txt"))

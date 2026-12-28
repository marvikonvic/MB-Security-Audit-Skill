"""Synthetic isolation, audience, reporting and compatibility tests."""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from docx import Document
from openpyxl import load_workbook
from PySide6.QtGui import QImage
from pypdf import PdfReader

from compliance import prepare
from portfolio import build, export
from professional_exports import html, markdown
from report import ROOT, evaluate, read
from report_languages import LANGUAGES, labels
from risk import assess


def save(path, value):
    path.write_text(json.dumps(value), encoding="utf8")


def text_of(path):
    if path.suffix == ".pdf":
        return "\n".join(p.extract_text() for p in PdfReader(path).pages)
    if path.suffix in (".docx", ".xlsx"):
        with ZipFile(path) as z:
            return "".join(z.read(n).decode("utf8", "ignore") for n in z.namelist())
    return path.read_text("utf8")


class Reporting(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/"bundle"
        shutil.copytree(ROOT/"assets/portfolio", self.root)
        self.path = self.root/"manifest.json"
        self.out = self.root/"out"
        self.m = read("portfolio", self.path)
        self.entries = self.m["clients"]["Atlas"]["snapshots"]
        self.file = self.root/"Atlas"/self.entries[1]["file"]
        self.r = read("report", self.file)
        self.row = self.r["input"]["rows"][-1]

    def view(self, mode="PORTFOLIO_REVIEW", client="Atlas", kind=None, language="en"):
        save(self.file, self.r)
        save(self.path, self.m)
        return build(self.path, mode, client, kind, language)

    def tables(self, kind=None):
        return self.view(kind=kind)[0]["groups"][0]["views"][0]["tables"]

    def only(self, index):
        self.entries[:] = [self.entries[index]]

    def test_approval_required(self):
        self.entries[0]["approved"] = False
        self.assertRaises(ValueError, self.view)

    def test_required_client(self):
        self.assertRaises(ValueError, self.view, "CLIENT_REPORT", None)

    def test_unknown_client(self):
        self.assertRaises(ValueError, self.view, "CLIENT_REPORT", "atlas")

    def test_collision(self):
        self.m["clients"]["ATLAS"] = self.m["clients"]["Atlas"]
        self.assertRaises(ValueError, self.view)

    def test_no_client_override(self):
        self.assertRaises(ValueError, self.view, "CLIENT_REPORT", "Atlas", "technical")

    def test_no_executive_override(self):
        self.assertRaises(ValueError, self.view, "EXECUTIVE_REPORT", "Atlas", "release")

    def test_details_scoped(self):
        self.assertRaises(ValueError, self.view, "PORTFOLIO_REVIEW", None, "technical")

    def test_paths(self):
        for name in ("../Boreal/sample-4.json", "https://example.com/a", "/sample-1.json", "C:/a"):
            self.entries[0]["file"] = name
            self.assertRaises(ValueError, self.view)

    def test_no_read_other_client(self):
        shutil.rmtree(self.root/"Boreal")
        self.view("CLIENT_REPORT")

    def test_revision(self):
        self.r["input"]["revision"] = "wrong"
        self.assertRaises(ValueError, self.view)

    def test_duplicate_date(self):
        self.entries.append(self.entries[1])
        self.assertRaises(ValueError, self.view)

    def test_duplicate_controls(self):
        self.r["input"]["rows"].append(self.row)
        self.assertRaises(ValueError, self.view)

    def test_groups(self):
        model, _ = self.view(client=None)
        self.assertEqual([g["client"] for g in model["groups"]], ["Atlas", "Boreal"])
        self.assertNotIn("shared", json.dumps(model["groups"][1]))

    def test_shared(self):
        self.assertEqual(self.tables()[-1]["rows"], [["BackupAgent", "demo, store"]])

    def test_history(self):
        self.entries.reverse()
        rows = self.tables()[0]["rows"]
        self.assertEqual([r[1] for r in rows], ["release-1", "release-2"])
        self.assertLess(float(rows[1][3]), 0)
        self.assertEqual(rows[1][-1], "—")

    def test_changed_scope(self):
        self.entries[0]["technology"] = "WordPress"
        self.assertEqual(self.tables()[0]["rows"][1][3], "—")

    def test_comparison(self):
        self.assertEqual(self.tables()[2]["rows"], [["62.5", "100.0"]])

    def test_risk_link(self):
        assets = ROOT/"assets"
        plan, data = read("plan", assets/"plan.json"), read("input", assets/"input.json")
        now = datetime.fromisoformat(data["run_date"]).replace(tzinfo=timezone.utc)
        risk = assess("SLA_REVIEW", plan, data, read("risk", assets/"risk/review.json"), assets/"risk", now=now)
        self.r = evaluate(plan, data)[0]
        self.only(1)
        self.entries[0].update(env="staging", risk="risk.json")
        file = self.root/"Atlas/risk.json"
        save(file, risk)
        self.assertEqual(self.tables()[0]["rows"][0][-1], "1")
        risk["revision"] = "wrong"
        save(file, risk)
        self.assertRaises(ValueError, self.view)

    def test_technical(self):
        self.assertIn(self.row["evidence"], str(self.tables("technical")))
        self.assertIn(self.row["retest"], str(self.tables("technical")))

    def test_developer(self):
        actions = self.tables("developer")[-1]["rows"][0]
        self.assertEqual(actions[2:5], [self.row["fix"], self.row["owner"], self.row["deadline"]])

    def test_infrastructure(self):
        self.assertEqual(self.tables("infrastructure")[-1]["rows"][0][0], "BACKUP.03")

    def test_executive(self):
        model, _ = self.view("EXECUTIVE_REPORT")
        self.assertIn(self.row["impact"], str(model))
        self.assertNotIn(self.row["evidence"], str(model))

    def test_compliance_required(self):
        self.assertRaises(ValueError, self.tables, "compliance")

    def test_compliance(self):
        self.only(1)
        plan, data = self.r["plan"], self.r["input"]
        plan.update(mode="COMPLIANCE", catalog="1.2", standard="ALL")
        prepare(plan, data["rows"], [])
        self.r = evaluate(plan, data)[0]
        self.assertEqual(len(self.tables("compliance")[-1]["rows"]), 193)

    def test_release(self):
        self.only(2)
        self.assertEqual(len(self.tables("release")[-1]["rows"]), 9)
        self.assertIn("HOLD", str(self.tables("release")))

    def test_wrong_passport(self):
        self.entries[2]["extensions"][0]["release"] = "v0"
        self.assertRaises(ValueError, self.view)

    def test_missing_check(self):
        del self.entries[2]["extensions"][0]["checks"]["hyva"]
        self.assertRaises(ValueError, self.view)

    def test_passport_pdf(self):
        self.only(2)
        ext = self.entries[0]["extensions"][0]
        self.entries[0]["extensions"].append(dict(ext, module="Atlas_Checkout"))
        export(self.out, *self.view(kind="release"))
        first = text_of(self.out/"passport-001.pdf")
        for term in ("Atlas_Cart", "HOLD", "2.4.8", "8.3", *ext["checks"]):
            self.assertIn(term, first)
        self.assertIn("Atlas_Checkout", text_of(self.out/"passport-002.pdf"))

    def test_isolation_all_formats(self):
        self.row.update(evidence="PRIVATE_EVIDENCE", owner="PRIVATE_OWNER", fix="PRIVATE_FIX")
        export(self.out, *self.view("CLIENT_REPORT"))
        self.assertEqual(len(list(self.out.iterdir())), 9)
        for file in self.out.iterdir():
            with self.subTest(name=file.name):
                text = text_of(file)
                for term in ("PRIVATE_", "Boreal", "privateShop", "Atlas_Cart", "QA-rollback"):
                    self.assertNotIn(term, text)

    def test_locales(self):
        titles = set()
        for lang in LANGUAGES:
            model, images = self.view(language=lang)
            t = labels(lang)
            titles.add(t["portfolio"])
            self.assertIn(t["technology"], html(model, images, t))
            self.assertIn(t["history"], markdown(model, t))
        self.assertEqual(len(titles), 6)

    def test_cyrillic(self):
        self.only(1)
        self.m["brand"]["font"] = "serif"
        export(self.out, *self.view(language="sr-Cyrl"))
        for name in ("report.pdf", "report.docx", "report.xlsx"):
            self.assertIn("Историја", text_of(self.out/name))

    def test_machine(self):
        self.only(1)
        export(self.out, *self.view())
        suite = ET.parse(self.out/"junit.xml").getroot()
        self.assertEqual([suite.get(k) for k in ("tests","failures","skipped")], ["3","1","1"])
        self.assertEqual(json.loads(text_of(self.out/"results.sarif"))["runs"][0]["results"][0]["ruleId"], "BACKUP.03")

    def test_office(self):
        self.only(1)
        self.row["fix"] = "=1+2"
        export(self.out, *self.view(kind="developer"))
        book = load_workbook(self.out/"report.xlsx")
        self.addCleanup(book.close)
        field = book["Developer action plan"]["D2"]
        self.assertEqual((field.value, field.data_type), ("=1+2", "s"))
        self.assertIn("'=1+2", text_of(self.out/"report.csv"))
        self.assertTrue(Document(self.out/"report.docx").tables)

    def test_logo(self):
        image = QImage(80, 20, QImage.Format.Format_RGB32)
        image.fill(0)
        image.setText("comment", "PRIVATE_METADATA")
        for folder in (self.root, self.root/"Atlas"):
            self.assertTrue(image.save(str(folder/"logo.png")))
        self.m["brand"]["logo"] = self.m["clients"]["Atlas"]["logo"] = "logo.png"
        images = self.view("CLIENT_REPORT")[1]
        self.assertEqual(len(images), 2)
        self.assertNotIn(b"PRIVATE_METADATA", images[0])

    def test_external_logo(self):
        self.m["brand"]["logo"] = "Boreal/logo.png"
        self.assertRaises(ValueError, self.view)

    def test_script(self):
        self.row["title"] = "<script>bad()</script>"
        model, images = self.view(kind="technical")
        self.assertNotIn("<script>bad", html(model, images, labels("en")))

    def test_redaction(self):
        self.row["evidence"] = "client_secret=PRIVATE_SECRET"
        self.assertNotIn("PRIVATE_SECRET", str(self.tables("technical")))

    def test_no_overwrite(self):
        self.out.mkdir()
        self.assertRaises(ValueError, export, self.out, *self.view())

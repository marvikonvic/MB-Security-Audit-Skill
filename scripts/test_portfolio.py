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
from portfolio import MODES, DETAIL, FOCUSED, build, export
from professional_exports import html, markdown, text_accent
from report import ROOT, evaluate, read
from report_languages import LABELS, LANGUAGES, labels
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


def audiences(root):
    """Use a disposable copy so the compliance and release inputs stay independent."""
    manifest = root/"manifest.json"
    data = read("portfolio", manifest)
    entries = data["clients"]["Atlas"]["snapshots"]
    for mode in MODES:
        yield build(manifest, mode, "Atlas")[0]
    for kind in DETAIL:
        if kind in ("release", "compliance"):
            continue
        yield build(manifest, "PORTFOLIO_REVIEW", "Atlas", kind)[0]
    data["clients"]["Atlas"]["snapshots"] = [entries[2]]
    save(manifest, data)
    yield build(manifest, "PORTFOLIO_REVIEW", "Atlas", "release")[0]
    data["clients"]["Atlas"]["snapshots"] = [entries[1]]
    save(manifest, data)
    snapshot = root/"Atlas"/entries[1]["file"]
    result = read("report", snapshot)
    plan, inputs = result["plan"], result["input"]
    plan.update(mode="COMPLIANCE", catalog="1.2", standard="ALL")
    prepare(plan, inputs["rows"], [])
    save(snapshot, evaluate(plan, inputs)[0])
    yield build(manifest, "PORTFOLIO_REVIEW", "Atlas", "compliance")[0]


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
        self.assertEqual([row[4] for row in rows], ["INCOMPLETE", "INCOMPLETE"])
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
        self.assertEqual(len(self.tables("compliance")[-1]["rows"]), 238)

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
        self.assertEqual(len(titles), 13)

    def test_serbian_latin(self):
        self.only(1)
        self.m["brand"]["font"] = "serif"
        export(self.out, *self.view(language="sr-Latn"))
        for name in ("report.pdf", "report.docx", "report.xlsx", "report.csv", "report.html", "report.md"):
            self.assertIn("Istorija", text_of(self.out/name))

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

    def test_focused_scope(self):
        self.only(1)
        for kind in FOCUSED:
            with self.subTest(kind=kind):
                model, _ = self.view(kind=kind)
                view = model["groups"][0]["views"][0]
                block = view["tables"][-1]
                self.assertEqual(block["name"], kind)
                ids = {row[block["columns"].index("ID")] for row in block["rows"]}
                self.assertEqual(ids, {r["id"] for r in view["controls"]})
                expected = {"evidence": 3, "warnings": 0}.get(kind, 1)
                self.assertEqual(len(ids), expected)
                if kind not in ("evidence", "gaps", "warnings"):
                    self.assertEqual(ids, {"BACKUP.03"})

    def test_scope_required_for_every_focus(self):
        for kind in FOCUSED:
            self.assertRaises(ValueError, self.view, "PORTFOLIO_REVIEW", None, kind)

    def test_empty_machine(self):
        self.only(1)
        export(self.out, *self.view(kind="warnings", language="fr"))
        self.assertIn("Aucun résultat", text_of(self.out/"report.html"))
        self.assertEqual(len(ET.parse(self.out/"junit.xml").getroot()), 0)
        self.assertEqual(json.loads(text_of(self.out/"results.sarif"))["runs"][0]["results"], [])

    def test_priority_and_warning(self):
        self.only(1)
        self.row.update(status="WARN", severity="Medium")
        self.assertFalse(self.tables("priority")[-1]["rows"])
        self.assertEqual(self.tables("warnings")[-1]["rows"][0][0], self.row["id"])

    def test_deadline_without_sla(self):
        self.only(1)
        self.assertEqual(self.tables("deadlines")[-1]["rows"][0],
                         [self.row["deadline"], self.row["id"], self.row["owner"], "—"])

    def test_retest_minimization(self):
        self.only(1)
        view = str(self.view(kind="retest"))
        self.assertIn(self.row["retest"], view)
        self.assertNotIn(self.row["evidence"], view)
        self.assertNotIn(self.row["fix"], view)

    def test_brand_replacement(self):
        self.only(1)
        self.m["clients"]["Atlas"]["brand"] = dict(self.m["brand"], company="UniqueBrand")
        self.m["brand"].update(logo="absent.png", reviewer="OtherReviewer", history=["OtherHistory"])
        export(self.out, *self.view("CLIENT_REPORT"))
        for path in self.out.iterdir():
            content = text_of(path)
            self.assertNotRegex(content, "OtherReviewer|OtherHistory|Boreal")
            if path.suffix not in (".csv", ".sarif", ".xml"):
                self.assertIn("UniqueBrand", content)

    def test_brand_private(self):
        self.m["clients"]["Boreal"]["brand"] = dict(self.m["brand"], company="OnlyBoreal", logo="absent.png")
        for account in (None, "Atlas"):
            self.assertNotIn("OnlyBoreal", str(self.view(client=account)))

    def test_brand_logo_boundary(self):
        self.m["clients"]["Atlas"]["brand"] = dict(self.m["brand"], logo="../Boreal/logo.png")
        self.assertRaises(ValueError, self.view)

    def test_brand_required_fields(self):
        self.m["clients"]["Atlas"]["brand"] = {"company": "Partial"}
        self.assertRaises(ValueError, self.view)

    def test_contrast(self):
        for color in ("#FFFFFF", "#fefe00", "#808080"):
            self.assertEqual(text_accent(color), "#162E3D")
        self.assertEqual(text_accent("#14565b"), "#14565b")

    def test_locale_schema(self):
        policy = json.loads((ROOT/"schemas/policy.schema.json").read_text("utf8"))
        self.assertIn(set(LANGUAGES), [set(field["properties"]["language"]["enum"])
                      for field in policy["properties"].values() if "language" in field.get("properties", {})])
        for line in LABELS.strip().splitlines():
            key, *words = line.split("|")
            self.assertEqual(len(words), 13, key)
            self.assertTrue(all(words), key)

    def test_all_templates(self):
        models = list(audiences(self.root))
        self.assertEqual(len({m["kind"] for m in models}), 18)
        for model in models:
            for lang in LANGUAGES:
                with self.subTest(kind=model["kind"], lang=lang):
                    template = dict(model, language=lang)
                    t = labels(lang)
                    page = html(template, [], t)
                    self.assertIn(f'lang="{lang}"', page)
                    self.assertIn('scope="col"', page)
                    self.assertIn(t[model["kind"]], markdown(template, t))
                    self.assertNotRegex(page, "Boreal|privateShop|QA-rollback")

    def test_client_scoped_before_language(self):
        self.only(1)
        english = self.view("CLIENT_REPORT")[0]
        for language in LANGUAGES:
            translated = self.view("CLIENT_REPORT", language=language)[0]
            self.assertEqual(english["groups"], translated["groups"])
            tables = {b["name"]: b for b in translated["groups"][0]["views"][0]["tables"]}
            summary = tables["limits"]["rows"][0]
            self.assertEqual(summary[1], self.r["completion"])
            self.assertEqual(summary[3], self.r["gate"])
            self.assertEqual(summary[5], "input.limits")
            self.assertEqual(summary[2], tables["history"]["rows"][-1][5])

    def test_client_release_and_ci_separate(self):
        self.only(2)
        view = self.view("CLIENT_REPORT")[0]["groups"][0]["views"][0]
        values = next(t["rows"][0] for t in view["tables"] if t["name"] == "limits")
        self.assertEqual(values[4], "HOLD")

    def test_client_extra_group(self):
        model, images = self.view("CLIENT_REPORT")
        model["groups"].append(self.view(client="Boreal")[0]["groups"][0])
        self.assertRaises(ValueError, export, self.out, model, images)
        self.assertFalse(self.out.exists())

    def test_client_unverified_copy(self):
        model, images = self.view("CLIENT_REPORT")
        self.assertRaises(ValueError, export, self.out, dict(model), images)

    def test_client_extra_attachment(self):
        model, images = self.view("CLIENT_REPORT")
        self.assertRaises(ValueError, export, self.out, model, [*images, b"PRIVATE_FILE"])

    def test_client_foreign_history(self):
        self.m["brand"]["history"] = ["Boreal project"]
        self.assertRaises(ValueError, self.view, "CLIENT_REPORT")

    def test_client_embedded_data(self):
        self.m["brand"].update(company="10.48.21.64", reviewer="PRIVATE_NAME",
                               history=["admin.private.lan", "PRIVATE_NAME@example.test"])
        self.r["input"]["limits"] = "PRIVATE_SCOPE"
        self.only(1)
        export(self.out, *self.view("CLIENT_REPORT"))
        for path in self.out.iterdir():
            text = text_of(path) + path.name
            if path.suffix == ".pdf":
                pdf = PdfReader(path)
                text += str(pdf.metadata)
                self.assertFalse(pdf.attachments)
            self.assertNotRegex(text, r"PRIVATE_|10\.48\.21\.64|admin\.private|Boreal")

    def test_client_unexpected_file(self):
        from export_guard import verify_package
        model, images = self.view("CLIENT_REPORT")
        export(self.out, model, images)
        (self.out / "PRIVATE_FILE").touch()
        self.assertRaises(ValueError, verify_package, self.out, model)

    def test_client_hidden_sheet(self):
        from export_guard import verify_package
        model, images = self.view("CLIENT_REPORT")
        export(self.out, model, images)
        path = self.out / "report.xlsx"
        book = load_workbook(path)
        book.create_sheet("private").sheet_state = "veryHidden"
        book.save(path)
        book.close()
        self.assertRaises(ValueError, verify_package, self.out, model)

    def test_strict_internal(self):
        self.row["owner"] = "PRIVATE_NAME"
        self.view(kind="technical")
        model, _ = build(self.path, "PORTFOLIO_REVIEW", "Atlas", "technical", redaction="strict")
        self.assertNotIn("PRIVATE_NAME", json.dumps(model))

    def test_client_level_requires_scope(self):
        self.assertRaises(ValueError, build, self.path, "PORTFOLIO_REVIEW", redaction="client")

    def test_export_matrix(self):
        for n, model in enumerate(audiences(self.root)):
            lang = LANGUAGES[n % len(LANGUAGES)]
            with self.subTest(kind=model["kind"], lang=lang):
                folder = self.out/model["kind"]
                if model["kind"] == "client":
                    export(folder, *self.view("CLIENT_REPORT", language=lang))
                else:
                    export(folder, dict(model, language=lang), [])
                title = labels(lang)[model["kind"]]
                self.assertEqual(PdfReader(folder/"report.pdf").metadata.title, title)
                doc = Document(folder/"report.docx")
                self.assertEqual(doc.core_properties.language, lang)
                self.assertTrue(doc.tables)
                self.assertIn("w:tblHeader", doc.tables[0]._tbl.xml)
                book = load_workbook(folder/"report.xlsx", read_only=True)
                try:
                    self.assertEqual(book.properties.title, title)
                    self.assertIn(labels(lang)["history"], book.sheetnames)
                finally:
                    book.close()
                for path in folder.iterdir():
                    self.assertNotRegex(text_of(path), "Boreal|privateShop")
                    if model["kind"] not in ("portfolio", "technical", "release"):
                        self.assertNotIn("QA-rollback", text_of(path))

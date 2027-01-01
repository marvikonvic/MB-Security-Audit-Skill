"""Dashboard packaging tests using local synthetic data."""
import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest

from dashboard import build, history_points, logo_uri
from report import ROOT, read, evaluate, write_reports


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        plan = read("plan", ROOT / "assets/plan.json")
        data = read("input", ROOT / "assets/input.json")
        self.result, self.base = evaluate(plan, data)
        self.old = deepcopy(self.result)
        self.old["plan"]["revision"] = self.old["input"]["revision"] = "release-1"

    def page(self, **opts):
        return build(self.result, self.base, {}, **opts)

    def payload(self, **opts):
        source = self.page(**opts)
        return json.loads(source.split('id="data">')[1].split("</script>")[0])

    def test_single_file(self):
        page = self.page()
        self.assertNotIn("@@", page)
        self.assertNotIn("<script src", page)
        self.assertNotIn("<link ", page)
        self.assertIn("connect-src 'none'", page)

    def test_script_hash(self):
        script = self.page().split("<script>")[-1].split("</script>")[0]
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "'", self.page())

    def test_untrusted_text(self):
        self.result["input"]["rows"][0]["evidence"] = "</script><img src=x>"
        self.assertNotIn("</script><img", self.page())
        self.assertEqual(self.payload()["result"]["input"]["rows"][0]["evidence"], "</script><img src=x>")

    def test_no_markup_sinks(self):
        self.assertIsNone(re.search(r"innerHTML|document\.write\(|insertAdjacentHTML", self.page()))

    def test_brand(self):
        data = self.payload(language="en", theme="dark", organization="Demo Org")
        self.assertEqual((data["language"], data["theme"], data["organization"]), ("en","dark","Demo Org"))

    def test_brand_redacted(self):
        self.assertNotIn("someone@example.org", self.page(organization="someone@example.org"))

    def test_bad_options(self):
        for options in ({"theme":"yellow"},{"language":"unknown"},{"organization":"x"*101}):
            with self.assertRaises(ValueError):
                self.page(**options)

    def check_image(self, suffix):
        from PySide6.QtGui import QImage
        logo = self.folder / ("logo." + suffix)
        image = QImage(20, 20, QImage.Format.Format_RGB32)
        image.fill(0)
        image.setText("Author", "PRIVATE_METADATA")
        self.assertTrue(image.save(str(logo)))
        uri = re.search(r'<img [^>]*src="([^"]+)"', self.page(logo=logo))[1]
        self.assertNotIn("logo", self.payload(logo=logo))
        self.assertTrue(uri.startswith("data:image/png;base64,"))
        raw = base64.b64decode(uri.split(",")[1])
        self.assertFalse(QImage.fromData(raw).isNull())
        self.assertNotIn(b"PRIVATE_METADATA", raw)

    def test_png(self):
        self.check_image("png")

    def test_corrupt_logo(self):
        logo = self.folder / "broken.jpg"
        logo.write_bytes(bytes.fromhex("ffd8ffe00010ffd9"))
        with self.assertRaises(ValueError):
            logo_uri(logo)

    def test_static_jpeg(self):
        self.check_image("jpg")

    def test_no_logo_source_from_report_data(self):
        for page in (self.page(), (ROOT / "docs/examples/dashboard.html").read_text("utf8")):
            script = page.split("<script>")[-1].split("</script>")[0]
            self.assertNotIn("data.logo", script)
            self.assertNotIn(".src=", script.replace(" ", ""))
            self.assertNotIn("src=", re.search(r'<img [^>]*id="logo"[^>]*>', page)[0])

    def test_example_script_matches_csp(self):
        page = (ROOT / "docs/examples/dashboard.html").read_text("utf8")
        script = page.split("<script>")[-1].split("</script>")[0]
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "'", page)

    def test_logo_marker_in_report_text_stays_literal(self):
        self.result["input"]["limits"] = "@@LOGO@@"
        self.assertEqual(self.payload()["result"]["input"]["limits"], "@@LOGO@@")

    def test_no_svg(self):
        logo = self.folder / "logo.png"
        logo.write_text("<svg></svg>", "utf8")
        with self.assertRaises(ValueError):
            logo_uri(logo)

    def test_large_logo(self):
        logo = self.folder / "logo.jpg"
        logo.write_bytes(b"\xff\xd8\xff" + bytes(512 * 1024))
        with self.assertRaises(ValueError):
            logo_uri(logo)

    def test_timeline(self):
        self.old["input"]["rows"][2]["status"] = "PASS"
        self.old["input"]["rows"][2]["title"] = "Old confidential title"
        points = self.payload(history=[self.old])["timeline"]
        self.assertEqual([p["failed"] for p in points], [0,1])
        self.assertEqual(points[1]["coverage"],66.67)
        self.assertNotIn("Old confidential title",self.page(history=[self.old]))

    def test_duplicate_revision(self):
        with self.assertRaises(ValueError):
            self.page(history=[self.result])

    def test_different_environment(self):
        self.old["plan"]["env"] = "other"
        with self.assertRaises(ValueError):
            self.page(history=[self.old])

    def test_wrong_project(self):
        self.old["plan"]["project"] = "other"
        with self.assertRaises(ValueError):
            self.page(history=[self.old])

    def test_changed_scope(self):
        self.old["input"]["rows"].pop()
        self.old["plan"]["controls"].pop()
        self.assertFalse(history_points([self.old],self.result)[0]["comparable"])

    def test_out_of_order(self):
        self.old["input"]["run_date"] = "2099-12-31"
        with self.assertRaises(ValueError):
            self.page(history=[self.old])

    def test_inconsistent_rows(self):
        self.old["input"]["rows"].pop()
        with self.assertRaises(ValueError):
            self.page(history=[self.old])

    def test_other_decisions_omitted(self):
        items = [{"revision":"old", "id":"BACKUP.01", "reason":"private case"}]
        self.assertNotIn("private case",build(self.result,self.base,{"accepted":items}))

    def test_does_not_change_original_result(self):
        before = deepcopy(self.result)
        write_reports(self.folder/"out",self.result,self.base,{},theme="dark",history=[self.old])
        self.assertEqual(before,self.result)
        self.assertEqual(before, read("report",self.folder/"out"/"final.json"))

    def test_no_partial_output_on_failure(self):
        out = self.folder / "out"
        with self.assertRaises(ValueError):
            write_reports(out,self.result,self.base,{},history=[self.result])
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()

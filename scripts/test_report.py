"""Synthetic tests. No project or network access."""
from datetime import date, timedelta
from tempfile import TemporaryDirectory
import unittest
from report import ROOT, evaluate, read, write_reports, json, Path


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.p = read("plan", ROOT/"assets/plan.json")
        self.d = read("input", ROOT/"assets/input.json")
        self.row = self.d["rows"][-1]
        self.key = self.row["id"]
        self.d["rows"][1].update(status="PASS",verification="POLICY_VERIFIED",evidence="Synthetic confirmation")
        self.p.update(mode="PR_REVIEW",pr="PR-1",base_ref="release-1")
        self.b = dict(version=1,project="demo",env="staging",revision="release-1",
                      records=[dict(id=self.key,state="OPEN",severity="High",revision="release-1")])

    def run_check(self):
        return evaluate(self.p,self.d,self.b)[0]

    def test_new(self):
        self.assertEqual(evaluate(self.p,self.d)[0]["gate"],"BLOCK")

    def test_known(self):
        self.assertEqual(self.run_check()["gate"],"REVIEW")

    def test_wrong_base(self):
        self.b["env"]="prod"
        with self.assertRaises(ValueError):
            self.run_check()

    def test_same_head(self):
        self.p["base_ref"]=self.b["revision"]=self.p["revision"]
        with self.assertRaises(ValueError):
            self.run_check()

    def test_missing(self):
        self.d["rows"].pop()
        with self.assertRaises(ValueError):
            self.run_check()

    def test_duplicate(self):
        self.d["rows"].append(self.row)
        with self.assertRaises(ValueError):
            self.run_check()

    def test_no_retest(self):
        self.row["status"]="PASS"
        with self.assertRaises(ValueError):
            self.run_check()

    def test_fixed(self):
        self.row.update(status="PASS",retest_evidence="New record")
        result = self.run_check()
        self.assertEqual(result["changes"][self.key],"FIXED")
        self.assertEqual(result["gate"],"ALLOW")

    def test_trend(self):
        self.row["severity"]="Critical"
        trend=self.run_check()["trend"]
        self.assertEqual(trend["Critical"]["delta"],1)
        self.assertEqual(trend["High"]["delta"],-1)

    def test_all_na(self):
        self.p.update(mode="FULL",required=[])
        for row in self.d["rows"]:
            row.update(status="N/A",verification="UNVERIFIED")
        result=evaluate(self.p,self.d)[0]
        self.assertIsNone(result["coverage"]["percent"])
        self.assertEqual(result["gate"],"REVIEW")

    def test_refuted(self):
        self.row.update(status="PASS",review="REFUTED",retest_evidence="New record")
        with self.assertRaises(ValueError):
            self.run_check()

    def test_omitted(self):
        self.b["records"][0]["id"]="OTHER.01"
        result,snapshot=evaluate(self.p,self.d,self.b)
        self.assertEqual(result["changes"]["OTHER.01"],"UNVERIFIED")
        self.assertEqual(snapshot["records"][0]["state"],"OPEN")

    def test_regression(self):
        self.b["records"][0]["state"]="FIXED"
        result=self.run_check()
        self.assertEqual(result["changes"][self.key],"REGRESSION")
        self.assertEqual(result["gate"],"BLOCK")

    def test_worse(self):
        self.row["severity"]="Critical"
        self.assertEqual(self.run_check()["changes"][self.key],"WORSENED")
        self.assertEqual(self.run_check()["gate"],"BLOCK")

    def test_required(self):
        self.row.update(status="MANUAL",verification="CONDITIONAL",condition="Waiting")
        self.assertEqual(self.run_check()["gate"],"BLOCK")
        self.assertEqual(self.run_check()["coverage"]["percent"],66.67)

    def test_interrupt(self):
        self.d["stop"]="INTERRUPTED"
        self.assertEqual(self.run_check()["gate"],"BLOCK")

    def test_decision(self):
        today=date.today()
        self.d["run_date"]=today.isoformat()
        item=dict(id=self.key,revision=self.p["revision"],owner="Owner",ticket="SEC-1",reason="Demo",
                  approved=str(today-timedelta(days=1)),expires=str(today+timedelta(days=1)),compensation="Demo")
        ledger=dict(project="demo",env="staging",accepted=[item],false_positives=[])
        self.assertEqual(evaluate(self.p,self.d,self.b,ledger)[0]["gate"],"ALLOW")
        item["expires"]=str(today)
        self.assertEqual(evaluate(self.p,self.d,self.b,ledger)[0]["gate"],"REVIEW")

    def test_output(self):
        self.row["title"]="<example>"
        result,snapshot=evaluate(self.p,self.d,self.b)
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/"reports"
            write_reports(out,result,snapshot,{})
            self.assertNotIn("<example>",(out/"report.html").read_text("utf-8"))
            self.assertEqual(read("report",out/"final.json"),result)
            self.assertEqual(json.loads((out/"results.sarif").read_text("utf-8"))["version"],"2.1.0")
            with self.assertRaises(FileExistsError):
                write_reports(out,result,snapshot,{})


if __name__ == "__main__":
    unittest.main()

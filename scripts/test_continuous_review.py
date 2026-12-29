"""Synthetic, offline scheduling and calendar regressions."""
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import mb_audit
from continuous_review import deadlines, sample, tick, trends
from core.records import read_json, save, verify
from report import ROOT, validate
from review_calendar import calendar_bytes, deadline_events, occurrences, reminders, review_events

DAY = date(2026, 12, 27)
ASSETS = ROOT / "assets"


class ContinuousReview(unittest.TestCase):
    def setUp(self):
        self.schedule = read_json(ASSETS/"schedule.json")
        self.state = dict(history=[], sent=[], attempts=[], scope="demo")
        self.history = read_json(ASSETS/"schedule-history.json")

    def process(self, execute=True, day=DAY):
        return tick(self.schedule, self.state, day, lambda ref: read_json(ASSETS/ref["file"]), execute)

    def test_month_end(self):
        self.schedule.update(start="2024-01-31", frequency="MONTHLY")
        self.assertEqual([31, 29, 31, 30],
                         [d.day for d in occurrences(self.schedule, date(2024, 4, 30))])

    def test_interval(self):
        self.schedule.update(start="2026-12-23", frequency="DAILY", interval=2)
        self.assertEqual([23, 25, 27], [d.day for d in occurrences(self.schedule, DAY)])

    def test_disabled(self):
        self.schedule.update(enabled=False, history=[])
        report, notices = tick(self.schedule, self.state, DAY, self.fail, True)
        self.assertEqual(("DISABLED", [], []), (report["scheduler"], report["events"], notices))

    def test_preview(self):
        report, _ = self.process(False)
        self.assertEqual("PREVIEW", report["scheduler"])
        self.assertEqual([], self.state["attempts"])

    def test_not_due(self):
        self.schedule.update(start="2027-01-01", history=[])
        report, _ = tick(self.schedule, self.state, DAY, self.fail, True)
        self.assertEqual("NOT_DUE", report["scheduler"])

    def test_catch_up_does_not_backfill(self):
        self.schedule.update(start="2026-12-12", history=[])
        report, _ = self.process()
        states = [e["status"] for e in report["events"] if e["kind"] == "REVIEW"]
        self.assertEqual(["MISSED", "MISSED", "INCOMPLETE"], states[:3])

    def test_complete_but_blocked(self):
        row = dict(date=DAY.isoformat(), completion="COMPLETE", gate="BLOCK")
        events = review_events(self.schedule, [row], DAY)
        self.assertEqual("BLOCK", events[2]["status"])

    def test_stale_job(self):
        report, notices = self.process(day=date(2026, 12, 28))
        self.assertEqual("STALE_INPUT", report["scheduler"])
        self.assertTrue(any(e["status"] == "MISSED" and e["due"] == DAY.isoformat() for e in notices))
        self.assertFalse(self.state["attempts"])

    def test_trend_boundaries(self):
        report, _ = self.process()
        short, month, _ = report["trends"]
        self.assertEqual((1, None), (short["samples"], short["delta"]))
        self.assertEqual(dict(coverage_points=-33.33, findings=1), month["delta"])
        self.assertEqual(1, month["blocked"])
        self.assertEqual([], trends([], DAY, []))

    def test_compare_scope(self):
        self.history["plan"]["scope"] = "another"
        with self.assertRaises(ValueError):
            tick(self.schedule, self.state, DAY,
                 lambda ref: self.history if ref in self.schedule["history"] else read_json(ASSETS/ref["file"]), True)

    def test_project_boundary(self):
        self.schedule["env"] = "another"
        with self.assertRaises(ValueError):
            sample(self.history, self.schedule, DAY)

    def test_history_duplicates(self):
        self.schedule["history"] *= 2
        self.process(False)
        self.assertEqual(1, len(self.state["history"]))
        self.history["gate"] = "BLOCK"
        with self.assertRaises(ValueError):
            tick(self.schedule, self.state, DAY, lambda ref: self.history, False)

    def test_deadlines(self):
        rows = self.schedule["deadlines"]
        rows[0]["due"] = rows[1]["due"] = DAY.isoformat()
        events = deadline_events(rows * 2, DAY, 0)
        self.assertEqual(["EXPIRED", "DUE"], [e["status"] for e in events])
        rows[1]["resolved"] = True
        self.assertEqual(1, len(deadline_events(rows, DAY, 0)))

    def test_duplicate_conflict(self):
        rows = self.schedule["deadlines"]
        with self.assertRaises(ValueError):
            deadline_events(rows + [dict(rows[0], owner="new")], DAY, 30)

    def test_imported_deadlines(self):
        self.schedule.update(registry="registry", risk="risk", deadlines=[])
        sources = dict(registry=dict(contract=1, context=self.schedule,
                                     records=[dict(id="secret", created="2026-01-01", expires="2026-12-27")]),
                       risk=dict(project="demo", env="staging", contract=1, as_of="2026-12-27T01:00:00Z",
                                 findings=[dict(id="case", due="2026-12-27T00:30:00+02:00", state="OPEN"),
                                           dict(id="done", due="2026-12-27T00:30:00Z", state="CLOSED")]))
        result = deadlines(self.schedule, sources.get, DAY)
        self.assertEqual(["EXPIRED", "OVERDUE"], [e["status"] for e in result])
        self.assertNotIn("secret", str(result))

    def test_warning_transition(self):
        events = deadline_events(self.schedule["deadlines"][:1], DAY, 30)
        sent = set()
        self.assertEqual([], reminders(events, sent, "s", DAY, 2))
        self.assertEqual(1, len(reminders(events, sent, "s", DAY, 3)))
        self.assertEqual([], reminders(events, sent, "s", DAY, 7))
        events[0]["status"] = "EXPIRED"
        self.assertEqual(1, len(reminders(events, sent, "s", DAY, 7)))

    def test_calendar(self):
        report, _ = self.process()
        raw = calendar_bytes(report["events"], DAY)
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))
        self.assertIn(b"DTSTART;VALUE=DATE:20261227", raw)
        self.assertTrue(all(len(line) <= 75 for line in raw.splitlines()))
        self.assertEqual(len(report["events"]), raw.count(b"BEGIN:VEVENT"))
        self.assertEqual(raw, calendar_bytes(report["events"], DAY))

    def test_reject_commands_and_header_injection(self):
        for update in (dict(command="run"), dict(owner="bad\r\nSUMMARY"), dict(interval=0)):
            with self.assertRaises(ValueError):
                validate("schedule", dict(self.schedule, **update))

    def launch(self, root, name, *extra, source=ASSETS/"schedule.json"):
        with redirect_stdout(StringIO()) as log:
            mb_audit.run(["continuous-review", "--schedule", str(source), "--reviewer", "QA",
                          "--run-due", "--as-of", DAY.isoformat(), "--out", str(root/name), *extra])
        return log.getvalue().split()[-1]

    def test_persisted_replay(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            anchor = self.launch(root, "first")
            self.assertEqual(5, len(read_json(root/"first/notifications.json")))
            args = ["--previous", str(root/"first"), "--anchor", anchor]
            second = self.launch(root, "second", *args)
            verify(root/"second", second)
            self.assertEqual([], read_json(root/"second/notifications.json"))
            self.assertEqual("ALREADY_RUN", read_json(root/"second/continuous-review.json")["scheduler"])
            (root/"first/schedule-state.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                self.launch(root, "third", *args)

    def test_untrusted_inputs(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("../input.json", "bad.json"):
                self.schedule["history"][0]["file"] = name
                source = root / ("config" + str(len(name)) + ".json")
                save(source, self.schedule)
                if name == "bad.json":
                    save(root/name, {})
                with self.assertRaises(ValueError):
                    self.launch(root, "out", source=source)
                self.assertFalse((root/"out").exists())

"""Coverage cannot be replaced with unrelated passing tests."""
import json
import unittest

from regression_checks import ROOT, check


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / "assets/regression-index.json").read_text("utf8"))

    def test_missing_class(self):
        with self.assertRaisesRegex(ValueError, "categories"):
            check(self.rows[1:], set())

    def test_unresolved_security_issue(self):
        next(row for row in self.rows if row["category"] == "security")["state"] = "open"
        with self.assertRaisesRegex(ValueError, "Unresolved"):
            check(self.rows, set())

    def test_missing_scenario(self):
        with self.assertRaisesRegex(ValueError, "GoldenTests.test_expiry"):
            check(self.rows, {"unrelated" + str(i) for i in range(1000)})

    def test_duplicate_record(self):
        with self.assertRaisesRegex(ValueError, "Invalid regression"):
            check(self.rows + [self.rows[0]], set())

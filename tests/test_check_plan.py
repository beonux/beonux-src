#!/usr/bin/env python3
"""Unit tests covering `scripts/check_plan.py` rules and CLI entry point."""

import datetime as dt
import importlib.util
import os
import re
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLAN_PATH = Path(ROOT) / "docs/IMPLEMENTATION-PLAN.md"


def _as_of(cp, text):
    """The plan's own As of date, so a new plan version needs no test edit."""
    return dt.date.fromisoformat(cp.fields(cp.parse(text))["As of"])


def _load_check_plan():
    """Dynamically import `scripts/check_plan.py` without mutating sys.path."""
    spec = importlib.util.spec_from_file_location("check_plan", os.path.join(ROOT, "scripts/check_plan.py"))
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class TestCheckPlan(unittest.TestCase):
    """Verify every template rule enforced by `scripts/check_plan.py`."""

    @classmethod
    def setUpClass(cls):
        """Load the `check_plan` module once for the test class."""
        cls.cp = _load_check_plan()

    def test_repo_plan_passes_all_checks(self):
        """Verify the repository's own docs/IMPLEMENTATION-PLAN.md passes cleanly."""
        text = PLAN_PATH.read_text(encoding="utf-8")
        errors = self.cp.check(text, _as_of(self.cp, text), level="standard")
        self.assertEqual(errors, [])

    def test_main_cli_success_and_missing_file(self):
        """Verify CLI exit code 0 on valid plan and exit code 1 on missing plan."""
        today = _as_of(self.cp, PLAN_PATH.read_text(encoding="utf-8")).isoformat()
        rc_ok = self.cp.main([str(PLAN_PATH), "--today", today])
        self.assertEqual(rc_ok, 0)
        rc_missing = self.cp.main(["/nonexistent/plan.md", "--today", "2026-12-20"])
        self.assertEqual(rc_missing, 1)

    def test_detects_em_dash_bad_dates_and_bad_scores(self):
        """Verify em-dash, overdue review date, future As-of date, and bad averages fail."""
        text = PLAN_PATH.read_text(encoding="utf-8")
        self.assertTrue(self.cp.dash_errors(self.cp.parse(text + "\n\u2014 bad\n")))
        self.assertTrue(self.cp.date_errors(self.cp.parse(text), dt.date(2028, 1, 1)))
        self.assertTrue(self.cp.date_errors(self.cp.parse(text), dt.date(2025, 1, 1)))

        bad_title = "# Wrong Title\n" + "\n".join(line for line in text.splitlines() if not line.startswith("# "))
        self.assertTrue(self.cp.title_errors(self.cp.parse(bad_title), None))

        bad_score = re.sub(r"\| \*\*Average\*\* \| \*\*\d+\.\d\*\* \|", "| **Average** | **9.9** |", text, count=1)
        self.assertNotEqual(bad_score, text)
        self.assertTrue(self.cp.score_errors(self.cp.parse(bad_score)))

    def test_criticality_reader_handles_missing_and_present_files(self):
        """Verify `.compliance.yml` criticality parsing defaults to standard."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / ".compliance.yml"
            self.assertEqual(self.cp.criticality(p), "standard")
            p.write_text("criticality: core\n", encoding="utf-8")
            self.assertEqual(self.cp.criticality(p), "core")


if __name__ == "__main__":
    unittest.main()

"""Tests for CSV and JSON report generation."""

import json
import tempfile
import unittest

from crashscope.generators import generate_calculator_cases
from crashscope.reporting import save_summary
from crashscope.runner import run_sequential


class ReportingTests(unittest.TestCase):
    def test_reports_are_created(self):
        summary = run_sequential(generate_calculator_cases(random_count=0))
        with tempfile.TemporaryDirectory() as folder:
            json_path, csv_path = save_summary(summary, folder, "unit test")
            self.assertTrue(json_path.exists())
            self.assertTrue(csv_path.exists())
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["total_cases"], summary.total_cases)


if __name__ == "__main__":
    unittest.main()

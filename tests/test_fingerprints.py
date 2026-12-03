"""Tests for failure grouping."""

import unittest

from crashscope.fingerprints import build_fingerprint, group_failures
from crashscope.models import TestResult


class FingerprintTests(unittest.TestCase):
    def test_output_mismatches_group_by_type(self):
        one = build_fingerprint("OutputMismatch", "wrong", expected=10, actual=None)
        two = build_fingerprint("OutputMismatch", "also wrong", expected=20, actual=None)
        self.assertEqual(one, two)

    def test_repeated_division_errors_share_fingerprint(self):
        one = build_fingerprint("ZeroDivisionError", "division by zero")
        two = build_fingerprint("ZeroDivisionError", "division by zero")
        self.assertEqual(one, two)

    def test_failure_groups_count_cases(self):
        results = [
            TestResult("A", "calculator", "first", "FAIL", 0.1, "", "", "",
                       "ZeroDivisionError", "division by zero", "ZeroDivisionError:division by zero"),
            TestResult("B", "calculator", "second", "FAIL", 0.1, "", "", "",
                       "ZeroDivisionError", "division by zero", "ZeroDivisionError:division by zero"),
        ]
        groups = group_failures(results)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["count"], 2)


if __name__ == "__main__":
    unittest.main()

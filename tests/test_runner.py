"""Tests for the CrashScope execution engine."""

import unittest

from crashscope.generators import generate_calculator_cases
from crashscope.models import TestCase
from crashscope.runner import execute_case, run_parallel, run_sequential
from crashscope.targets import expected_checksum


class CrashScopeRunnerTests(unittest.TestCase):
    def test_normal_calculation_passes(self):
        case = TestCase(
            "UNIT-001", "calculator", "Add two numbers",
            (2, 3, "add"), expected=5
        )
        self.assertEqual(execute_case(case).status, "PASS")

    def test_division_by_zero_is_detected(self):
        case = TestCase(
            "UNIT-002", "calculator", "Divide by zero",
            (10, 0, "divide"), expected="Cannot divide by zero"
        )
        result = execute_case(case)
        self.assertEqual(result.status, "FAIL")
        self.assertEqual(result.error_type, "ZeroDivisionError")
        self.assertTrue(result.fingerprint.startswith("ZeroDivisionError:"))

    def test_expected_exception_can_pass(self):
        case = TestCase(
            "UNIT-003", "calculator", "Expected zero division",
            (10, 0, "divide"), expected_exception="ZeroDivisionError"
        )
        self.assertEqual(execute_case(case).status, "PASS")

    def test_missing_expected_exception_fails(self):
        case = TestCase(
            "UNIT-004", "calculator", "Expected exception is missing",
            (2, 3, "add"), expected_exception="ValueError"
        )
        result = execute_case(case)
        self.assertEqual(result.status, "FAIL")
        self.assertEqual(result.error_type, "MissingExpectedException")

    def test_unknown_target_is_reported(self):
        case = TestCase(
            "UNIT-005", "not_registered", "Unknown target", (), expected=1
        )
        result = execute_case(case)
        self.assertEqual(result.status, "FAIL")
        self.assertEqual(result.error_type, "LookupError")

    def test_checksum_workload(self):
        n = 1000
        case = TestCase(
            "UNIT-006", "checksum_workload", "Checksum",
            (n,), expected=expected_checksum(n)
        )
        self.assertEqual(execute_case(case).status, "PASS")

    def test_sequential_and_parallel_results_match(self):
        cases = generate_calculator_cases(random_count=8, seed=7)
        sequential = run_sequential(cases)
        parallel = run_parallel(cases, workers=2)

        seq_statuses = [(item.case_id, item.status) for item in sequential.results]
        par_statuses = [(item.case_id, item.status) for item in parallel.results]
        self.assertEqual(seq_statuses, par_statuses)

    def test_empty_parallel_run(self):
        summary = run_parallel([], workers=2)
        self.assertEqual(summary.total_cases, 0)
        self.assertEqual(summary.failed, 0)

    def test_invalid_worker_count(self):
        with self.assertRaises(ValueError):
            run_parallel([], workers=0)


if __name__ == "__main__":
    unittest.main()

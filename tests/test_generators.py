"""Tests for deterministic test-case generation."""

import unittest

from crashscope.generators import (
    generate_benchmark_cases,
    generate_calculator_cases,
)


class GeneratorTests(unittest.TestCase):
    def test_calculator_generation_is_reproducible(self):
        first = generate_calculator_cases(random_count=10, seed=99)
        second = generate_calculator_cases(random_count=10, seed=99)
        self.assertEqual(first, second)

    def test_negative_random_count_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_calculator_cases(random_count=-1)

    def test_benchmark_cases_have_correct_expected_values(self):
        cases = generate_benchmark_cases(count=5, work_size=1000, seed=10)
        self.assertEqual(len(cases), 5)
        self.assertTrue(all(case.expected is not None for case in cases))

    def test_invalid_benchmark_settings_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_benchmark_cases(count=0)
        with self.assertRaises(ValueError):
            generate_benchmark_cases(work_size=0)


if __name__ == "__main__":
    unittest.main()

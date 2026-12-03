"""Tests for repeated benchmark metrics."""

import unittest

from crashscope.benchmarking import compare_execution
from crashscope.generators import generate_benchmark_cases


class BenchmarkingTests(unittest.TestCase):
    def test_comparison_reports_positive_metrics(self):
        cases = generate_benchmark_cases(count=3, work_size=5000, seed=4)
        result = compare_execution(cases, workers=2, repeats=1)

        self.assertEqual(result.total_cases, 3)
        self.assertEqual(result.workers, 2)
        self.assertGreater(result.sequential_median, 0)
        self.assertGreater(result.parallel_median, 0)
        self.assertGreater(result.sequential_throughput, 0)
        self.assertGreater(result.parallel_throughput, 0)
        self.assertGreaterEqual(result.efficiency_percent, 0)


if __name__ == "__main__":
    unittest.main()

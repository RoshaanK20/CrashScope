"""Repeated, median-based performance comparison utilities."""

from statistics import median

from .models import BenchmarkComparison
from .runner import run_parallel, run_sequential


def compare_execution(cases, workers: int, repeats: int = 3) -> BenchmarkComparison:
    """Compare sequential and parallel runners over several repetitions.

    Sequential and parallel runs process the same case list. Median timing
    reduces the influence of one-off operating-system scheduling variation.
    """

    if workers < 1:
        raise ValueError("workers must be at least 1")
    if repeats < 1:
        raise ValueError("repeats must be at least 1")

    sequential_times = []
    parallel_times = []

    for _ in range(repeats):
        sequential_times.append(run_sequential(cases).elapsed_seconds)
        parallel_times.append(run_parallel(cases, workers).elapsed_seconds)

    sequential_median = median(sequential_times)
    parallel_median = median(parallel_times)

    speedup = (
        sequential_median / parallel_median
        if parallel_median > 0
        else 0.0
    )
    efficiency = (speedup / workers) * 100 if workers else 0.0

    return BenchmarkComparison(
        sequential_times=sequential_times,
        parallel_times=parallel_times,
        sequential_median=sequential_median,
        parallel_median=parallel_median,
        speedup=speedup,
        efficiency_percent=efficiency,
        workers=workers,
        total_cases=len(cases),
        sequential_throughput=(len(cases) / sequential_median if sequential_median > 0 else 0.0),
        parallel_throughput=(len(cases) / parallel_median if parallel_median > 0 else 0.0),
    )

"""Command-line entry point for CrashScope.

Examples:
    python run_crashscope.py
    python run_crashscope.py --mode functional --workers 4
    python run_crashscope.py --mode benchmark --workers 4 --cases 40
"""

import argparse
import os

from crashscope.demo import run_functional_demo, run_performance_demo


def build_parser():
    cpu_count = os.cpu_count() or 2
    parser = argparse.ArgumentParser(
        description="CrashScope: Parallel Software Reliability Testing Framework"
    )
    parser.add_argument(
        "--mode",
        choices=("functional", "benchmark", "both"),
        default="both",
        help="Choose functional tests, CPU benchmark, or both.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=min(4, cpu_count),
        help="Number of worker processes.",
    )
    parser.add_argument(
        "--random-tests",
        type=int,
        default=40,
        help="Number of generated calculator test cases.",
    )
    parser.add_argument(
        "--cases",
        type=int,
        default=48,
        help="Number of CPU benchmark tasks.",
    )
    parser.add_argument(
        "--work-size",
        type=int,
        default=600_000,
        help="Approximate loop iterations per CPU benchmark task.",
    )
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="reports")
    return parser


def print_run(label, summary):
    print(f"\n{label}")
    print("-" * 48)
    print(f"Cases     : {summary.total_cases}")
    print(f"Passed    : {summary.passed}")
    print(f"Failed    : {summary.failed}")
    print(f"Workers   : {summary.workers}")
    print(f"Time      : {summary.elapsed_seconds:.6f} seconds")


def main():
    args = build_parser().parse_args()

    if args.workers < 1:
        raise SystemExit("--workers must be at least 1")
    if args.random_tests < 0:
        raise SystemExit("--random-tests cannot be negative")
    if args.cases < 1 or args.work_size < 1 or args.repeats < 1:
        raise SystemExit("--cases, --work-size and --repeats must be positive")

    print("=" * 64)
    print("CRASHSCOPE | PARALLEL SOFTWARE RELIABILITY TESTING")
    print("=" * 64)
    print(f"Logical CPUs : {os.cpu_count() or 'unknown'}")
    print(f"Workers      : {args.workers}")
    print(f"Random seed  : {args.seed}")

    if args.mode in ("functional", "both"):
        result = run_functional_demo(
            random_count=args.random_tests,
            seed=args.seed,
            workers=args.workers,
            output_dir=args.output,
        )
        print_run("FUNCTIONAL / SEQUENTIAL", result["sequential"])
        print_run("FUNCTIONAL / PARALLEL", result["parallel"])
        print(f"Reports saved: {len(result['reports'])} files")

    if args.mode in ("benchmark", "both"):
        result = run_performance_demo(
            count=args.cases,
            work_size=args.work_size,
            seed=args.seed,
            workers=args.workers,
            repeats=args.repeats,
            output_dir=args.output,
        )
        comparison = result["comparison"]
        print_run("BENCHMARK / SEQUENTIAL", result["sequential"])
        print_run("BENCHMARK / PARALLEL", result["parallel"])
        print("\nPDC PERFORMANCE ANALYSIS")
        print("-" * 48)
        print(f"Sequential median : {comparison.sequential_median:.6f} seconds")
        print(f"Parallel median   : {comparison.parallel_median:.6f} seconds")
        print(f"Speedup           : {comparison.speedup:.3f}x")
        print(f"Parallel efficiency: {comparison.efficiency_percent:.2f}%")
        print(f"Sequential throughput: {comparison.sequential_throughput:.2f} tests/sec")
        print(f"Parallel throughput  : {comparison.parallel_throughput:.2f} tests/sec")
        print(f"Repeated trials   : {args.repeats}")
        print(f"Reports saved     : {len(result['reports'])} files")

    print("\nFinished. Open the reports folder to inspect CSV and JSON results.")


if __name__ == "__main__":
    # Required on Windows so child processes do not re-run the CLI entry point.
    main()

"""High-level helpers shared by the command-line app and Streamlit dashboard."""

from .benchmarking import compare_execution
from .generators import generate_benchmark_cases, generate_calculator_cases
from .reporting import save_comparison, save_summary
from .runner import run_parallel, run_sequential


def run_functional_demo(random_count=40, seed=42, workers=4, output_dir="reports"):
    cases = generate_calculator_cases(random_count=random_count, seed=seed)
    sequential = run_sequential(cases)
    parallel = run_parallel(cases, workers=workers)

    seq_json, seq_csv = save_summary(sequential, output_dir, "functional_sequential")
    par_json, par_csv = save_summary(parallel, output_dir, "functional_parallel")

    return {
        "cases": cases,
        "sequential": sequential,
        "parallel": parallel,
        "reports": [seq_json, seq_csv, par_json, par_csv],
    }


def run_performance_demo(
    count=48,
    work_size=600_000,
    seed=42,
    workers=4,
    repeats=3,
    output_dir="reports",
):
    cases = generate_benchmark_cases(count=count, work_size=work_size, seed=seed)
    comparison = compare_execution(cases, workers=workers, repeats=repeats)

    # Save one complete result set for each execution mode as evidence.
    sequential = run_sequential(cases)
    parallel = run_parallel(cases, workers=workers)

    seq_json, seq_csv = save_summary(sequential, output_dir, "benchmark_sequential")
    par_json, par_csv = save_summary(parallel, output_dir, "benchmark_parallel")
    comparison_path = save_comparison(comparison, output_dir)

    return {
        "cases": cases,
        "comparison": comparison,
        "sequential": sequential,
        "parallel": parallel,
        "reports": [seq_json, seq_csv, par_json, par_csv, comparison_path],
    }

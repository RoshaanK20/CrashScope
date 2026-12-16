"""Streamlit dashboard for CrashScope."""

import json
import os
from contextlib import nullcontext
from dataclasses import asdict

import pandas as pd
import streamlit as st

from crashscope.demo import run_functional_demo, run_performance_demo
from crashscope.fingerprints import group_failures
from crashscope.models import BenchmarkComparison, RunSummary, TestResult


st.set_page_config(
    page_title="CrashScope | Reliability Lab",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <div style="position:relative; overflow:hidden; padding:2rem 2.2rem 1.8rem;
                margin:0.2rem 0 1.4rem; border:1px solid rgba(91,214,195,.24);
                border-radius:22px; background:
                radial-gradient(ellipse at 88% 15%, rgba(54,185,171,.20), transparent 38%),
                linear-gradient(125deg,#101d30 0%,#111b2d 56%,#14283a 100%);
                box-shadow:0 18px 55px rgba(0,0,0,.24);">
      <div style="position:absolute; right:7%; top:-100px; width:290px; height:290px;
                  border:1px solid rgba(90,220,198,.13); border-radius:50%;"></div>
      <div style="position:absolute; right:10%; top:-68px; width:225px; height:225px;
                  border:1px solid rgba(90,220,198,.12); border-radius:50%;"></div>
      <div style="position:relative; z-index:1; max-width:760px;">
        <div style="display:inline-flex; align-items:center; gap:.5rem; margin-bottom:1rem;
                    padding:.34rem .7rem; border:1px solid rgba(91,214,195,.28);
                    border-radius:999px; color:#8ce3d5; background:rgba(38,151,138,.12);
                    font:600 .72rem/1.2 sans-serif; letter-spacing:.12em;">
          <span style="width:7px;height:7px;border-radius:50%;background:#52d6bf;
                       box-shadow:0 0 12px #52d6bf;"></span>
          PARALLEL RELIABILITY LAB
        </div>
        <div style="font:750 clamp(2.4rem,5vw,4rem)/1.02 sans-serif; letter-spacing:-.055em;
                    color:#f1f6fb;">Crash<span style="color:#65d9c4;">Scope</span></div>
        <div style="margin-top:.75rem; color:#b5c3d4; font:400 1.02rem/1.65 sans-serif;">
          Stress-test the edge cases. See what fails. Measure what parallelism changes.
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:.55rem;margin-top:1.25rem;">
          <span style="padding:.36rem .68rem;border-radius:8px;background:rgba(255,255,255,.055);
                       color:#d0dbe7;font:500 .78rem sans-serif;">FUNCTIONAL TESTING</span>
          <span style="padding:.36rem .68rem;border-radius:8px;background:rgba(255,255,255,.055);
                       color:#d0dbe7;font:500 .78rem sans-serif;">FAILURE ANALYSIS</span>
          <span style="padding:.36rem .68rem;border-radius:8px;background:rgba(255,255,255,.055);
                       color:#d0dbe7;font:500 .78rem sans-serif;">PARALLEL BENCHMARKS</span>
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("About this prototype and experiment guidance"):
    st.info(
        "CrashScope runs registered demonstration functions. It is an academic "
        "prototype, not a secure sandbox for executing unknown programs. "
        "Benchmark timings vary with your CPU and background activity."
    )

cpu_count = os.cpu_count() or 2


def make_demo_preview():
    """Return clearly labeled example data for a presentation-ready first view."""
    results = [
        TestResult("CALC-001", "calculator", "Add two positive integers", "PASS", 0.00002,
                   "a=8, b=5, operation='add'", "13", "13"),
        TestResult("CALC-002", "calculator", "Subtract a smaller value", "PASS", 0.00002,
                   "a=9, b=4, operation='subtract'", "5", "5"),
        TestResult("CALC-003", "calculator", "Multiply signed values", "PASS", 0.00003,
                   "a=-3, b=6, operation='multiply'", "-18", "-18"),
        TestResult("CALC-004", "calculator", "Divide by zero is handled", "FAIL", 0.00008,
                   "a=12, b=0, operation='divide'", "ValueError", "ZeroDivisionError",
                   "ZeroDivisionError", "division by zero", "ZeroDivisionError: division by zero"),
        TestResult("CALC-005", "calculator", "Unsupported operation is rejected", "FAIL", 0.00003,
                   "a=4, b=2, operation='modulo'", "ValueError", "None",
                   "OutputMismatch", "Expected ValueError but received None", "OutputMismatch:str->NoneType"),
        TestResult("CALC-006", "calculator", "Add decimal values", "PASS", 0.00002,
                   "a=1.5, b=2.5, operation='add'", "4.0", "4.0"),
        TestResult("CALC-007", "calculator", "Multiply by zero", "PASS", 0.00002,
                   "a=19, b=0, operation='multiply'", "0", "0"),
        TestResult("CALC-008", "calculator", "Subtract negative values", "PASS", 0.00002,
                   "a=-2, b=-7, operation='subtract'", "5", "5"),
    ]
    functional = {
        "sequential": RunSummary("sequential", 1, 0.041, results),
        "parallel": RunSummary("parallel", 4, 0.028, results),
        "reports": [],
    }
    comparison = BenchmarkComparison(
        sequential_times=[4.92, 4.81, 4.76],
        parallel_times=[2.71, 2.58, 2.63],
        sequential_median=4.81,
        parallel_median=2.63,
        speedup=1.83,
        efficiency_percent=45.8,
        workers=4,
        total_cases=48,
        sequential_throughput=9.98,
        parallel_throughput=18.25,
    )
    benchmark_results = [
        TestResult(
            f"BENCH-{index:03d}", "checksum_workload", "Checksum workload", "PASS",
            0.05, f"n={index * 1000}", "expected checksum", "expected checksum",
        )
        for index in range(1, 49)
    ]
    benchmark = {
        "comparison": comparison,
        "sequential": RunSummary("sequential", 1, 4.81, benchmark_results),
        "parallel": RunSummary("parallel", 4, 2.63, benchmark_results),
        "reports": [],
    }
    return functional, benchmark

with st.sidebar:
    st.header("Demo controls")
    experience = st.radio(
        "Choose your view",
        ["Demo preview", "Live experiment"],
        index=0,
        help="The preview uses illustrative example data. Live runs use your selected settings and your computer's measurements.",
    )

    if experience == "Live experiment":
        st.subheader("Experiment setup")
        run_type = st.radio(
            "What would you like to run?",
            ["Functional testing", "Performance benchmark", "Run both"],
            help="Choose one experiment or run the functional and performance suites together.",
        )

        st.subheader("Execution")
        workers = st.slider(
            "Worker processes",
            min_value=1,
            max_value=max(1, min(cpu_count, 12)),
            value=min(4, cpu_count),
            help=f"Your machine reports {cpu_count} logical CPUs. More workers can add overhead for small tasks.",
        )
        seed = st.number_input(
            "Random seed", min_value=0, value=42, step=1,
            help="Reuse a seed to generate the same random test inputs.",
        )

        if run_type in ("Functional testing", "Run both"):
            st.divider()
            st.subheader("Functional tests")
            random_tests = st.number_input(
                "Generated test cases", min_value=0, max_value=5000, value=40, step=10,
                help="Controls how many seeded random cases are added to the fixed cases.",
            )
        else:
            random_tests = 40

        if run_type in ("Performance benchmark", "Run both"):
            st.divider()
            st.subheader("Performance benchmark")
            benchmark_cases = st.number_input(
                "Benchmark tasks", min_value=1, max_value=500, value=48, step=1,
            )
            work_size = st.number_input(
                "Work size per task", min_value=1000, max_value=2_000_000,
                value=600_000, step=25_000,
                help="Larger tasks make process startup overhead less dominant.",
            )
            repeats = st.number_input(
                "Timing repetitions", min_value=1, max_value=7, value=3, step=1,
                help="The dashboard compares median times across repetitions.",
            )
        else:
            benchmark_cases, work_size, repeats = 48, 600_000, 3

        st.divider()
        start = st.button("Run live experiment", type="primary", use_container_width=True)
        st.caption("Live results replace the example preview for this session.")
    else:
        start = False
        st.markdown("### Presentation preview")
        st.caption(
            "Explore a complete example run with sample failures, timing trials, "
            "and comparison metrics. Sample timings are illustrative, not measured on this computer."
        )

if start:
    st.session_state.pop("functional_result", None)
    st.session_state.pop("benchmark_result", None)

    with st.status("Running your experiment…", expanded=True) as status:
        if run_type in ("Functional testing", "Run both"):
            st.write("Running functional tests and grouping failures…")
            st.session_state["functional_result"] = run_functional_demo(
                random_count=int(random_tests),
                seed=int(seed),
                workers=int(workers),
            )

        if run_type in ("Performance benchmark", "Run both"):
            st.write("Measuring sequential and parallel performance…")
            st.session_state["benchmark_result"] = run_performance_demo(
                count=int(benchmark_cases),
                work_size=int(work_size),
                seed=int(seed),
                workers=int(workers),
                repeats=int(repeats),
            )
        status.update(label="Experiment complete", state="complete", expanded=False)

is_preview = experience == "Demo preview"
if is_preview:
    functional, benchmark = make_demo_preview()
else:
    functional = st.session_state.get("functional_result")
    benchmark = st.session_state.get("benchmark_result")

if not functional and not benchmark:
    st.divider()
    st.subheader("Ready when you are")
    st.write(
        "Choose the live experiment view in the sidebar, then select **Run live experiment**. "
        "Your results and downloadable reports will appear here."
    )
    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        c1.markdown("**01 · Configure**")
        c1.caption("Choose the test type, worker count, and workload.")
        c2.markdown("**02 · Compare**")
        c2.caption("Review sequential and parallel results side by side.")
        c3.markdown("**03 · Export**")
        c3.caption("Download reports for your project or presentation.")
    st.stop()

if is_preview:
    st.info(
        "**DEMO PREVIEW · ILLUSTRATIVE DATA**  \n"
        "The failures below demonstrate the framework's reporting. Benchmark timings are example values; "
        "run a live experiment to measure performance on this computer."
    )

if functional and benchmark:
    functional_tab, benchmark_tab = st.tabs(["Functional testing", "Performance benchmark"])
    tab_contexts = [
        (functional_tab, functional, None),
        (benchmark_tab, None, benchmark),
    ]
elif functional:
    tab_contexts = [(nullcontext(), functional, None)]
else:
    tab_contexts = [(nullcontext(), None, benchmark)]

for tab, current_functional, current_benchmark in tab_contexts:
    with tab:
        if current_functional:
            st.header("Functional testing")
            seq = current_functional["sequential"]
            par = current_functional["parallel"]

            with st.container(border=True):
                st.caption("RUN SUMMARY")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Test cases", seq.total_cases)
                c2.metric("Passed", seq.passed)
                c3.metric("Failed", seq.failed, delta=None)
                c4.metric("Workers", par.workers)

            overview, detail, exports = st.tabs(["Overview", "Test details", "Reports"])
            with overview:
                st.subheader("Execution time")
                timing_df = pd.DataFrame(
                    [
                        {"Execution mode": "Sequential", "Time (seconds)": seq.elapsed_seconds},
                        {"Execution mode": "Parallel", "Time (seconds)": par.elapsed_seconds},
                    ]
                )
                st.bar_chart(timing_df, x="Execution mode", y="Time (seconds)")
                st.subheader("Failure fingerprints")
                groups = group_failures(par.results)
                if groups:
                    st.caption("Matching errors are grouped together to reveal repeat patterns.")
                    for group in groups:
                        with st.expander(
                            f"{group['error_type']}  ·  {group['count']} case(s)  ·  {group['fingerprint']}"
                        ):
                            for example in group["examples"]:
                                st.markdown(f"**{example['case_id']} · {example['description']}**")
                                st.code(f"Input: {example['input']}\n{example['message'] or 'No exception message.'}")
                else:
                    st.success("No failures were detected in this test run.")

            with detail:
                st.subheader("Parallel test results")
                results_df = pd.DataFrame([asdict(item) for item in par.results])
                result_filter = st.selectbox(
                    "Show results", ["All", "Passed", "Failed"], index=0
                )
                if result_filter == "Passed":
                    results_df = results_df[results_df["status"] == "PASS"]
                elif result_filter == "Failed":
                    results_df = results_df[results_df["status"] == "FAIL"]
                st.dataframe(results_df, use_container_width=True, hide_index=True)

            with exports:
                st.subheader("Download reports")
                st.caption(
                    "Example preview files contain illustrative data. Live run files contain your measured results."
                    if is_preview
                    else "Use JSON for structured data or CSV for spreadsheet analysis."
                )
                d1, d2 = st.columns(2)
                if current_functional["reports"]:
                    report_json = current_functional["reports"][2]
                    report_csv = current_functional["reports"][3]
                    json_data, csv_data = report_json.read_bytes(), report_csv.read_bytes()
                    json_name, csv_name = report_json.name, report_csv.name
                else:
                    rows = [asdict(item) for item in par.results]
                    json_data = json.dumps(rows, indent=2)
                    csv_data = pd.DataFrame(rows).to_csv(index=False)
                    json_name, csv_name = "crashscope_example_results.json", "crashscope_example_results.csv"
                d1.download_button(
                    "Download JSON report", data=json_data,
                    file_name=json_name, mime="application/json",
                    use_container_width=True,
                )
                d2.download_button(
                    "Download CSV report", data=csv_data,
                    file_name=csv_name, mime="text/csv",
                    use_container_width=True,
                )

        if current_benchmark:
            st.header("Performance benchmark")
            comparison = current_benchmark["comparison"]

            with st.container(border=True):
                st.caption("PERFORMANCE SUMMARY")
                c1, c2, c3 = st.columns(3)
                c1.metric("Speedup", f"{comparison.speedup:.2f}×")
                c2.metric("Parallel efficiency", f"{comparison.efficiency_percent:.1f}%")
                c3.metric("Parallel throughput", f"{comparison.parallel_throughput:.1f} tasks/s")

            overview, trials, exports = st.tabs(["Overview", "Timing trials", "Reports"])
            with overview:
                st.subheader("Median execution time")
                st.caption("Lower is faster. Each bar shows the median of the timing trials below.")
                perf_df = pd.DataFrame(
                    [
                        {"Mode": "Sequential median", "Seconds": comparison.sequential_median},
                        {"Mode": "Parallel median", "Seconds": comparison.parallel_median},
                    ]
                )
                st.bar_chart(perf_df, x="Mode", y="Seconds")
                if comparison.speedup >= 1:
                    st.success(
                        f"Parallel execution was **{comparison.speedup:.2f}× faster** in this "
                        f"{comparison.total_cases}-task comparison, using {comparison.workers} workers."
                    )
                else:
                    st.warning(
                        f"Parallel execution was slower in this run ({comparison.speedup:.2f}× speedup). "
                        "Process startup and communication can outweigh the work saved."
                    )
                st.subheader("Benchmark correctness")
                bseq = current_benchmark["sequential"]
                bpar = current_benchmark["parallel"]
                st.write(
                    f"Sequential: **{bseq.passed}/{bseq.total_cases} passed** · "
                    f"Parallel: **{bpar.passed}/{bpar.total_cases} passed**"
                )
                with st.expander("How to read these metrics"):
                    st.markdown(
                        "- **Speedup** compares sequential median time with parallel median time.\n"
                        "- **Efficiency** divides speedup by the worker count.\n"
                        "- **Throughput** is the number of tasks completed per second.\n\n"
                        "Higher speedup and throughput are better. Efficiency can fall as workers "
                        "are added because coordination has a cost."
                    )

            with trials:
                trials_df = pd.DataFrame(
                    {
                        "Trial": list(range(1, len(comparison.sequential_times) + 1)),
                        "Sequential (s)": comparison.sequential_times,
                        "Parallel (s)": comparison.parallel_times,
                    }
                )
                st.dataframe(trials_df, use_container_width=True, hide_index=True)

            with exports:
                if current_benchmark["reports"]:
                    comparison_path = current_benchmark["reports"][-1]
                    report_data = comparison_path.read_bytes()
                    report_name = comparison_path.name
                else:
                    report_data = json.dumps(asdict(comparison), indent=2)
                    report_name = "crashscope_example_comparison.json"
                st.download_button(
                    "Download comparison JSON",
                    data=report_data,
                    file_name=report_name,
                    mime="application/json",
                )

st.divider()
st.caption(
    "Benchmark timings depend on CPU model, worker count, background activity, "
    "task size, and multiprocessing overhead. Repeat experiments and report "
    "the measurements from your own computer."
)

"""Streamlit dashboard for CrashScope."""

import os
from dataclasses import asdict

import pandas as pd
import streamlit as st

from crashscope.demo import run_functional_demo, run_performance_demo
from crashscope.fingerprints import group_failures


st.set_page_config(
    page_title="CrashScope | PDC Project",
    page_icon="🧪",
    layout="wide",
)

st.title("🧪 CrashScope")
st.caption("Parallel Software Reliability Testing and Failure Analysis Framework")
st.info(
    "CrashScope runs registered demonstration functions. It is an academic "
    "prototype, not a secure sandbox for executing unknown programs."
)

cpu_count = os.cpu_count() or 2

with st.sidebar:
    st.header("Experiment settings")
    run_type = st.radio(
        "Experiment",
        ["Functional testing", "Performance benchmark", "Run both"],
    )
    workers = st.slider(
        "Worker processes",
        min_value=1,
        max_value=max(1, min(cpu_count, 12)),
        value=min(4, cpu_count),
    )
    seed = st.number_input("Random seed", min_value=0, value=42, step=1)

    st.divider()
    st.subheader("Functional tests")
    random_tests = st.number_input(
        "Generated test cases", min_value=0, max_value=5000, value=40, step=10
    )

    st.divider()
    st.subheader("Performance benchmark")
    benchmark_cases = st.number_input(
        "Benchmark tasks", min_value=1, max_value=500, value=48, step=1
    )
    work_size = st.number_input(
        "Work size per task",
        min_value=1000,
        max_value=2_000_000,
        value=600_000,
        step=25_000,
    )
    repeats = st.number_input(
        "Timing repetitions", min_value=1, max_value=7, value=3, step=1
    )

    start = st.button("Run CrashScope", type="primary", use_container_width=True)

if start:
    st.session_state.pop("functional_result", None)
    st.session_state.pop("benchmark_result", None)

    with st.spinner("Running tests and collecting measurements..."):
        if run_type in ("Functional testing", "Run both"):
            st.session_state["functional_result"] = run_functional_demo(
                random_count=int(random_tests),
                seed=int(seed),
                workers=int(workers),
            )

        if run_type in ("Performance benchmark", "Run both"):
            st.session_state["benchmark_result"] = run_performance_demo(
                count=int(benchmark_cases),
                work_size=int(work_size),
                seed=int(seed),
                workers=int(workers),
                repeats=int(repeats),
            )

    st.success("Experiment completed. Reports have been saved in the reports folder.")

functional = st.session_state.get("functional_result")
benchmark = st.session_state.get("benchmark_result")

if not functional and not benchmark:
    st.subheader("How to use the dashboard")
    st.markdown(
        "1. Choose an experiment in the sidebar.\n"
        "2. Select the number of worker processes.\n"
        "3. Adjust test and benchmark sizes.\n"
        "4. Click **Run CrashScope** to execute and compare the results."
    )
    st.stop()

if functional:
    st.header("Functional testing results")
    seq = functional["sequential"]
    par = functional["parallel"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total test cases", seq.total_cases)
    c2.metric("Passed", seq.passed)
    c3.metric("Failed", seq.failed)
    c4.metric("Worker processes", par.workers)

    timing_df = pd.DataFrame(
        [
            {"Execution mode": "Sequential", "Time (seconds)": seq.elapsed_seconds},
            {"Execution mode": "Parallel", "Time (seconds)": par.elapsed_seconds},
        ]
    )
    st.subheader("Execution time")
    st.bar_chart(timing_df, x="Execution mode", y="Time (seconds)")

    st.subheader("Failure fingerprints")
    groups = group_failures(par.results)
    if groups:
        st.dataframe(pd.DataFrame(groups), use_container_width=True, hide_index=True)
    else:
        st.success("No failures were detected in this test run.")

    st.subheader("Detailed test results")
    results_df = pd.DataFrame([asdict(item) for item in par.results])
    st.dataframe(results_df, use_container_width=True, hide_index=True)

    report_json = functional["reports"][2]
    report_csv = functional["reports"][3]
    d1, d2 = st.columns(2)
    d1.download_button(
        "Download a JSON report",
        data=report_json.read_bytes(),
        file_name=report_json.name,
        mime="application/json",
        use_container_width=True,
    )
    d2.download_button(
        "Download a CSV report",
        data=report_csv.read_bytes(),
        file_name=report_csv.name,
        mime="text/csv",
        use_container_width=True,
    )

if benchmark:
    st.header("PDC performance benchmark")
    comparison = benchmark["comparison"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Speedup", f"{comparison.speedup:.2f}×")
    c2.metric("Parallel efficiency", f"{comparison.efficiency_percent:.1f}%")
    c3.metric("Parallel throughput", f"{comparison.parallel_throughput:.1f} tests/s")

    perf_df = pd.DataFrame(
        [
            {"Mode": "Sequential median", "Seconds": comparison.sequential_median},
            {"Mode": "Parallel median", "Seconds": comparison.parallel_median},
        ]
    )
    st.subheader("Median execution time")
    st.bar_chart(perf_df, x="Mode", y="Seconds")

    trials_df = pd.DataFrame(
        {
            "Trial": list(range(1, len(comparison.sequential_times) + 1)),
            "Sequential (s)": comparison.sequential_times,
            "Parallel (s)": comparison.parallel_times,
        }
    )
    st.subheader("Individual timing trials")
    st.dataframe(trials_df, use_container_width=True, hide_index=True)

    st.subheader("Benchmark correctness")
    bseq = benchmark["sequential"]
    bpar = benchmark["parallel"]
    st.write(
        f"Sequential: **{bseq.passed}/{bseq.total_cases} passed** | "
        f"Parallel: **{bpar.passed}/{bpar.total_cases} passed**"
    )

    comparison_path = benchmark["reports"][-1]
    st.download_button(
        "Download performance comparison JSON",
        data=comparison_path.read_bytes(),
        file_name=comparison_path.name,
        mime="application/json",
    )

st.caption(
    "Performance varies with CPU model, worker count, background processes, "
    "task size and multiprocessing overhead. Use repeated trials and report "
    "the measurements from your own computer."
)

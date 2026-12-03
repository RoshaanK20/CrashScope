# CrashScope

**CrashScope: A Parallel Software Reliability Testing and Failure Analysis Framework**

CrashScope is an academic Parallel & Distributed Computing project. It generates repeatable test cases, runs them sequentially or across multiple worker processes, detects unexpected behavior, groups similar failures, and exports reports.

The project includes:
- A controlled functional-testing example with intentional defects.
- Reproducible random test generation.
- Sequential and multiprocessing execution.
- Failure fingerprinting and grouping.
- A CPU-bound benchmark for PDC performance analysis.
- CSV and JSON report export.
- A Streamlit dashboard.
- Unit tests for the framework.

> **Scope and safety:** This academic prototype executes only Python functions registered in `crashscope/targets.py`. It is not a secure sandbox and must not be used to run unknown or untrusted programs.

## 1. Requirements

- Python 3.10 or newer.
- Windows, macOS or Linux.
- A multicore CPU is recommended for parallel performance experiments.
- Internet access is needed only to install the optional dashboard dependencies.

## 2. Installation

Open a terminal inside the extracted `CrashScope` project folder.

### Windows

```powershell
py -3 --version
py -3 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Run the command-line version

Run both functional testing and the CPU benchmark:

```bash
python run_crashscope.py
```

Run only functional tests:

```bash
python run_crashscope.py --mode functional --workers 4
```

Run only the performance benchmark:

```bash
python run_crashscope.py --mode benchmark --workers 4 --cases 48 --work-size 600000 --repeats 3
```

Change the number of worker processes:

```bash
python run_crashscope.py --mode benchmark --workers 6
```

The program writes timestamped `.json` and `.csv` reports into the `reports/` folder.

## 4. Run the dashboard

```bash
streamlit run app.py
```

Streamlit prints a local address in the terminal. Open that address in your browser.

The dashboard lets you choose:
- Functional testing, performance benchmarking, or both.
- Worker process count.
- Random test count.
- Benchmark task count and work size.
- Number of repeated timing trials.

## 5. Run the unit tests

```bash
python -m pytest -v
```

The tests check normal execution, detected exceptions, expected exceptions, unknown targets, deterministic generation, failure grouping, report creation and sequential/parallel result consistency.

## 6. Project architecture

```text
CrashScope/
├── app.py
├── run_crashscope.py
├── requirements.txt
├── README.md
├── crashscope/
│   ├── __init__.py
│   ├── models.py
│   ├── targets.py
│   ├── generators.py
│   ├── fingerprints.py
│   ├── runner.py
│   ├── benchmarking.py
│   ├── reporting.py
│   └── demo.py
├── tests/
│   ├── test_runner.py
│   ├── test_generators.py
│   ├── test_fingerprints.py
│   └── test_reporting.py
├── docs/
│   ├── PROJECT_GUIDE.md
│   └── PRESENTATION_GUIDE.md
└── reports/
```

### Module responsibilities

| Module | Responsibility |
|---|---|
| `models.py` | Test case, result and benchmark data structures |
| `targets.py` | Registered sample functions |
| `generators.py` | Fixed, boundary and seeded random test generation |
| `runner.py` | Sequential and parallel execution |
| `fingerprints.py` | Normalizes and groups repeated failures |
| `benchmarking.py` | Repeated timing and median-based comparison |
| `reporting.py` | CSV and JSON report creation |
| `demo.py` | Connects the engine, benchmark and report functions |
| `app.py` | Interactive dashboard |

## 7. PDC concepts demonstrated

1. **Task parallelism:** independent test cases run at the same time.
2. **Multiprocessing:** separate worker processes execute tasks on CPU cores.
3. **Work distribution:** the process pool assigns cases to workers.
4. **Inter-process communication:** test cases and results move between the parent process and workers.
5. **Synchronization:** the main process waits for all workers and collects results.
6. **Scalability:** performance is measured with different worker counts and workload sizes.
7. **Speedup and efficiency:** sequential and parallel execution times are compared.

## 8. Performance formulas

Speedup:

`Speedup = Sequential time / Parallel time`

Parallel efficiency:

`Efficiency (%) = (Speedup / Number of workers) × 100`

Throughput:

`Throughput = Number of test cases / Execution time`

The benchmark uses repeated trials and compares median times to reduce the effect of occasional system load.

A parallel run is not guaranteed to be faster. Process creation and communication add overhead, especially for tiny tasks. The project should report measured results honestly, including cases where parallel execution is slower.

## 9. Test design

The functional demo uses a deliberately imperfect calculator. Some normal cases pass, while selected edge cases expose defects such as unhandled division by zero, unsupported operations and unexpected input types.

The CPU benchmark uses an independent sum-of-squares workload. Its expected answer is calculated with a mathematical formula, so the framework can verify that sequential and parallel executions return the same correct result.

## 10. Team responsibilities

| Member | Responsibility |
|---|---|
| Member 1 | Test-case generation and target programs |
| Member 2 | Sequential/parallel runner and multiprocessing |
| Member 3 | Failure analysis, fingerprinting and report exports |
| Member 4 | Dashboard, experiments, graphs and performance analysis |

All members should understand the architecture and be able to explain the PDC concepts.

## 11. Limitations

- Only registered Python functions can be executed.
- The current sample target is intentionally small and is not a universal test generator.
- CPU timings depend on the computer, worker count, background processes and workload size.
- The framework detects deviations from expected outputs; it cannot automatically decide whether every expected output is logically correct.
- It is not a security sandbox.

## 12. Suggested future extensions

- Add more registered target programs.
- Add test-case import from CSV or JSON.
- Add branch coverage for supported targets.
- Add timeout handling for long-running test functions.
- Add a worker-failure experiment and recovery mechanism.
- Compare different task chunk sizes and scheduling strategies.

## Author 
- Roshaan Ahmed Khan | Department Of Artificial Intelligencw

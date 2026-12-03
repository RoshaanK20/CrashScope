# CrashScope Project Guide

## What problem does it address?

Manually checking software with only a few inputs can miss defects. Running a large set of independent tests one after another can take longer than necessary for CPU-heavy workloads.

CrashScope automates repeatable test execution and compares a sequential runner with a multiprocessing runner.

## Main workflow

1. Generate a list of test cases.
2. Each case identifies a registered target, arguments and expected result.
3. The sequential runner executes cases one by one.
4. The parallel runner sends cases to a process pool.
5. Each worker returns a structured test result.
6. The main process combines results.
7. Fingerprinting groups similar failures.
8. Reporting exports CSV and JSON.
9. Benchmarking compares median execution times.

## Why use processes instead of threads?

The CPU benchmark uses Python CPU-bound work. In standard CPython builds, the Global Interpreter Lock can limit simultaneous execution of Python bytecode by multiple threads. Separate processes can execute on different CPU cores, at the cost of process startup and inter-process communication overhead.

## Failure fingerprinting example

Two division-by-zero cases may have different input values but the same exception type and message. CrashScope assigns them the same fingerprint and lists both case IDs in one group.

An output mismatch is grouped by expected and actual data types. This is a useful first-pass grouping method, not a guarantee that every grouped failure has the same root cause.

## How to add a target

1. Open `crashscope/targets.py`.
2. Write a normal, importable Python function at module level.
3. Add its function name to the `TARGETS` dictionary.
4. Create `TestCase` objects that use that registered name.
5. Run the cases sequentially and in parallel.

For multiprocessing on Windows, target functions must be defined at module level and arguments/results must be picklable.

## Performance experiment design

Keep the same generated case list for all modes. Compare:
- Sequential execution.
- Parallel execution with 1 worker.
- Parallel execution with 2 workers.
- Parallel execution with 4 workers.
- Parallel execution with 6 workers, if available.

Repeat each configuration at least three times. Record median time, speedup and efficiency. Do not compare different test workloads.

A one-worker process pool may still be slower than the sequential runner because it has process and serialization overhead.

## Four-member work split

- Member 1: generator and controlled test programs.
- Member 2: execution engine and process pool.
- Member 3: failure fingerprints and report export.
- Member 4: dashboard and performance analysis.

The team should review each other's code and jointly prepare the final results.

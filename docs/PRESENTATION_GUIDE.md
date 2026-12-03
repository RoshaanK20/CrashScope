# CrashScope Presentation Guide

## 60-second introduction

"Our project is CrashScope, a Parallel Software Reliability Testing and Failure Analysis Framework. Software can behave incorrectly when it receives unusual inputs. Testing every case manually is time-consuming. CrashScope generates repeatable test cases, executes them sequentially or across multiple worker processes, detects incorrect results and groups similar failures. We then measure the execution time to study the benefits and overhead of parallel computing."

## Questions the teacher may ask

### 1. Why is this a PDC project?
Independent test cases can run concurrently. We use multiprocessing to distribute test tasks across CPU cores and compare the results with sequential execution.

### 2. Why multiprocessing instead of multithreading?
The benchmark is CPU-bound. Separate processes can use multiple CPU cores for Python bytecode, while ordinary CPython threads are limited by the GIL for CPU-bound Python code.

### 3. What is task parallelism?
The same overall testing job is divided into independent test cases. Different workers execute different cases.

### 4. What is load balancing?
The process pool distributes submitted test cases among available workers. The project can later compare chunk sizes or scheduling policies.

### 5. What is failure fingerprinting?
It creates a normalized key for similar errors so repeated failures can be grouped rather than shown as unrelated entries.

### 6. What is speedup?
Sequential execution time divided by parallel execution time.

### 7. What is parallel efficiency?
Speedup divided by the number of worker processes, multiplied by 100.

### 8. Why might parallel execution be slower?
Creating processes, transferring data and collecting results add overhead. Small tasks may finish before parallel processing can recover that overhead.

### 9. How do you know the result is correct?
Each test case includes an expected output. The runner compares the actual output with that expected output. The benchmark uses a separate mathematical formula to calculate expected checksums.

### 10. Is CrashScope a secure sandbox?
No. It executes only functions registered in its own project code. It must not be used to run unknown or untrusted code.

## Demonstration order

1. Run the functional tests.
2. Show normal passing cases.
3. Show intentionally failing calculator cases.
4. Show failure fingerprints and grouped case IDs.
5. Run the performance benchmark.
6. Compare sequential and parallel times.
7. Open the CSV and JSON reports.
8. Explain speedup, efficiency and multiprocessing overhead.

## Important presentation rule

Use actual measurements from the group's computer. Do not present sample numbers or mock dashboard values as experimental findings.

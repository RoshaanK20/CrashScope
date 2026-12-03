"""Sequential and multiprocessing execution engines."""

import math
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

from .fingerprints import build_fingerprint
from .models import RunSummary, TestCase, TestResult
from .targets import TARGETS


def _safe_repr(value) -> str:
    try:
        return repr(value)
    except Exception:
        return f"<unrepresentable {type(value).__name__}>"


def _values_match(actual, expected) -> bool:
    """Compare outputs, allowing a tiny tolerance for floating-point values."""

    if isinstance(actual, bool) or isinstance(expected, bool):
        return actual == expected

    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12)

    return actual == expected


def execute_case(case: TestCase) -> TestResult:
    """Execute one test case against a registered target function."""

    started = perf_counter()
    input_summary = f"args={_safe_repr(case.args)}, kwargs={_safe_repr(case.kwargs)}"
    expected_repr = (
        f"raises {case.expected_exception}"
        if case.expected_exception
        else _safe_repr(case.expected)
    )

    try:
        target = TARGETS.get(case.target_name)
        if target is None:
            raise LookupError(f"Target '{case.target_name}' is not registered.")

        actual = target(*case.args, **case.kwargs)

    except Exception as exc:
        duration = perf_counter() - started
        error_type = type(exc).__name__
        error_message = str(exc)

        if case.expected_exception == error_type:
            return TestResult(
                case_id=case.case_id,
                target_name=case.target_name,
                description=case.description,
                status="PASS",
                duration_seconds=duration,
                input_summary=input_summary,
                expected=expected_repr,
                actual=f"raises {error_type}",
            )

        return TestResult(
            case_id=case.case_id,
            target_name=case.target_name,
            description=case.description,
            status="FAIL",
            duration_seconds=duration,
            input_summary=input_summary,
            expected=expected_repr,
            actual=f"<raised {error_type}: {error_message}>",
            error_type=error_type,
            error_message=error_message,
            fingerprint=build_fingerprint(error_type, error_message),
        )

    duration = perf_counter() - started

    if case.expected_exception:
        error_type = "MissingExpectedException"
        error_message = (
            f"Expected {case.expected_exception}, but the target returned normally."
        )
        return TestResult(
            case_id=case.case_id,
            target_name=case.target_name,
            description=case.description,
            status="FAIL",
            duration_seconds=duration,
            input_summary=input_summary,
            expected=expected_repr,
            actual=_safe_repr(actual),
            error_type=error_type,
            error_message=error_message,
            fingerprint=build_fingerprint(error_type, error_message),
        )

    if _values_match(actual, case.expected):
        return TestResult(
            case_id=case.case_id,
            target_name=case.target_name,
            description=case.description,
            status="PASS",
            duration_seconds=duration,
            input_summary=input_summary,
            expected=expected_repr,
            actual=_safe_repr(actual),
        )

    error_type = "OutputMismatch"
    error_message = f"Expected {expected_repr}, received {_safe_repr(actual)}."
    return TestResult(
        case_id=case.case_id,
        target_name=case.target_name,
        description=case.description,
        status="FAIL",
        duration_seconds=duration,
        input_summary=input_summary,
        expected=expected_repr,
        actual=_safe_repr(actual),
        error_type=error_type,
        error_message=error_message,
        fingerprint=build_fingerprint(
            error_type, error_message, expected=case.expected, actual=actual
        ),
    )


def run_sequential(cases: list[TestCase]) -> RunSummary:
    """Run cases one after another in the current process."""

    started = perf_counter()
    results = [execute_case(case) for case in cases]
    elapsed = perf_counter() - started
    return RunSummary("sequential", 1, elapsed, results)


def run_parallel(cases: list[TestCase], workers: int) -> RunSummary:
    """Distribute independent test cases among worker processes."""

    if workers < 1:
        raise ValueError("workers must be at least 1")

    started = perf_counter()
    if not cases:
        results = []
    else:
        chunk_size = max(1, len(cases) // (workers * 4))
        with ProcessPoolExecutor(max_workers=workers) as executor:
            results = list(
                executor.map(execute_case, cases, chunksize=chunk_size)
            )

    elapsed = perf_counter() - started
    return RunSummary("parallel", workers, elapsed, results)

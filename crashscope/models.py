"""Typed data structures used throughout CrashScope."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TestCase:
    """A call to a registered target and the result expected from that call."""

    __test__ = False

    case_id: str
    target_name: str
    description: str
    args: tuple[Any, ...] = ()
    kwargs: dict[str, Any] = field(default_factory=dict)
    expected: Any = None
    expected_exception: str | None = None


@dataclass
class TestResult:
    """The outcome of one test case."""

    __test__ = False

    case_id: str
    target_name: str
    description: str
    status: str
    duration_seconds: float
    input_summary: str
    expected: str
    actual: str
    error_type: str = ""
    error_message: str = ""
    fingerprint: str = ""


@dataclass
class RunSummary:
    """Results and timing information for a sequential or parallel run."""

    mode: str
    workers: int
    elapsed_seconds: float
    results: list[TestResult]

    @property
    def total_cases(self) -> int:
        return len(self.results)

    @property
    def passed(self) -> int:
        return sum(result.status == "PASS" for result in self.results)

    @property
    def failed(self) -> int:
        return sum(result.status == "FAIL" for result in self.results)


@dataclass
class BenchmarkComparison:
    """Repeated timing comparison between sequential and parallel execution."""

    sequential_times: list[float]
    parallel_times: list[float]
    sequential_median: float
    parallel_median: float
    speedup: float
    efficiency_percent: float
    workers: int
    total_cases: int
    sequential_throughput: float
    parallel_throughput: float

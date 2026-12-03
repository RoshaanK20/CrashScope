"""Deterministic test-case generators for functional and performance testing."""

import random

from .models import TestCase
from .targets import expected_checksum


def _expected_calculation(a, b, operation):
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        return a / b
    raise ValueError(f"Unknown operation in generator: {operation}")


def generate_calculator_cases(
    random_count: int = 40,
    seed: int = 42,
) -> list[TestCase]:
    """Build normal, boundary, invalid-input and repeatable random tests."""

    if random_count < 0:
        raise ValueError("random_count cannot be negative")

    cases = [
        TestCase("CALC-001", "calculator", "Normal addition", (8, 2, "add"), expected=10),
        TestCase("CALC-002", "calculator", "Normal subtraction", (8, 2, "subtract"), expected=6),
        TestCase("CALC-003", "calculator", "Normal multiplication", (4, 5, "multiply"), expected=20),
        TestCase("CALC-004", "calculator", "Normal division", (12, 3, "divide"), expected=4),
        TestCase(
            "CALC-005", "calculator", "Division by zero (case A)",
            (10, 0, "divide"), expected="Cannot divide by zero"
        ),
        TestCase(
            "CALC-006", "calculator", "Unsupported operation",
            (10, 2, "power"), expected="Unsupported operation"
        ),
        TestCase(
            "CALC-007", "calculator", "Unexpected string input",
            ("10", 2, "add"), expected=12
        ),
        TestCase(
            "CALC-008", "calculator", "Division by zero (case B)",
            (-5, 0, "divide"), expected="Cannot divide by zero"
        ),
        TestCase(
            "CALC-009", "calculator", "Unexpected list input",
            ([1, 2], 3, "add"), expected=6
        ),
        TestCase("CALC-010", "calculator", "Negative multiplication", (-4, 5, "multiply"), expected=-20),
        TestCase("CALC-011", "calculator", "Zero plus zero", (0, 0, "add"), expected=0),
        TestCase("CALC-012", "calculator", "Decimal addition", (1.5, 2.5, "add"), expected=4.0),
    ]

    rng = random.Random(seed)
    operations = ("add", "subtract", "multiply", "divide")

    for index in range(random_count):
        operation = rng.choice(operations)
        a = rng.randint(-1_000, 1_000)
        b = rng.randint(-1_000, 1_000)
        if operation == "divide" and b == 0:
            b = 1

        cases.append(
            TestCase(
                case_id=f"CALC-R{index + 1:05d}",
                target_name="calculator",
                description=f"Generated {operation} case",
                args=(a, b, operation),
                expected=_expected_calculation(a, b, operation),
            )
        )

    return cases


def generate_benchmark_cases(
    count: int = 48,
    work_size: int = 600_000,
    seed: int = 42,
) -> list[TestCase]:
    """Generate independent CPU-bound tasks with known expected answers."""

    if count < 1:
        raise ValueError("count must be at least 1")
    if work_size < 1:
        raise ValueError("work_size must be at least 1")

    rng = random.Random(seed)
    lower = max(1, int(work_size * 0.85))
    upper = max(lower, int(work_size * 1.15))
    cases = []

    for index in range(count):
        n = rng.randint(lower, upper)
        cases.append(
            TestCase(
                case_id=f"BENCH-{index + 1:05d}",
                target_name="checksum_workload",
                description=f"Calculate checksum for n={n:,}",
                args=(n,),
                expected=expected_checksum(n),
            )
        )

    return cases

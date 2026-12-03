"""Controlled sample programs that CrashScope is allowed to execute.

The calculator intentionally contains defects so the demonstration can show
how CrashScope reports failures. The checksum function is a correct,
CPU-bound workload used for parallel performance experiments.

Only functions listed in TARGETS can be executed by the runner.
"""

CHECKSUM_MODULUS = 1_000_000_007


def calculator(a, b, operation):
    """Example calculator with intentional edge-case defects."""

    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        # Intentional demo defect: division by zero is not handled.
        return a / b

    # Intentional demo defect: unsupported operations return None.
    return None


def checksum_workload(n: int) -> int:
    """CPU-bound sum-of-squares workload for performance experiments."""

    total = 0
    for number in range(1, n + 1):
        total = (total + number * number) % CHECKSUM_MODULUS
    return total


def expected_checksum(n: int) -> int:
    """Return the exact sum-of-squares result using a direct formula."""

    return (n * (n + 1) * (2 * n + 1) // 6) % CHECKSUM_MODULUS


TARGETS = {
    "calculator": calculator,
    "checksum_workload": checksum_workload,
}

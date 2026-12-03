"""Failure fingerprinting: normalize similar failures into shared groups."""

import re


def build_fingerprint(
    error_type: str,
    error_message: str,
    expected=None,
    actual=None,
) -> str:
    """Create a compact grouping key for exceptions and output mismatches."""

    if error_type == "OutputMismatch":
        return (
            f"OutputMismatch:{type(expected).__name__}"
            f"->{type(actual).__name__}"
        )

    normalized = error_message
    normalized = re.sub(r"0x[0-9a-fA-F]+", "<address>", normalized)
    normalized = re.sub(r"\b\d+\b", "<number>", normalized)
    normalized = re.sub(r"'[^']*'", "'<value>'", normalized)
    normalized = re.sub(r'"[^"]*"', '"<value>"', normalized)
    normalized = " ".join(normalized.split())

    return f"{error_type}:{normalized or 'no-message'}"


def group_failures(results):
    """Return failure groups sorted from most frequent to least frequent."""

    groups = {}
    for result in results:
        if result.status != "FAIL":
            continue

        key = result.fingerprint or "UnclassifiedFailure"
        if key not in groups:
            groups[key] = {
                "fingerprint": key,
                "error_type": result.error_type or "Unknown",
                "count": 0,
                "case_ids": [],
                "examples": [],
            }

        groups[key]["count"] += 1
        groups[key]["case_ids"].append(result.case_id)
        if len(groups[key]["examples"]) < 3:
            groups[key]["examples"].append({
                "case_id": result.case_id,
                "description": result.description,
                "input": result.input_summary,
                "message": result.error_message,
            })

    return sorted(groups.values(), key=lambda item: (-item["count"], item["fingerprint"]))

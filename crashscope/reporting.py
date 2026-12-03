"""CSV and JSON report export helpers."""

import csv
import json
import re
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .models import BenchmarkComparison, RunSummary


CSV_FIELDS = [
    "case_id",
    "target_name",
    "description",
    "status",
    "duration_seconds",
    "input_summary",
    "expected",
    "actual",
    "error_type",
    "error_message",
    "fingerprint",
]


def _safe_label(label: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", label).strip("_")
    return cleaned or "crashscope_run"


def save_summary(
    summary: RunSummary,
    output_dir: str | Path = "reports",
    label: str = "run",
) -> tuple[Path, Path]:
    """Write a run summary to timestamped JSON and CSV files."""

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    base = f"{_safe_label(label)}_{timestamp}"
    json_path = folder / f"{base}.json"
    csv_path = folder / f"{base}.csv"

    payload = {
        "mode": summary.mode,
        "workers": summary.workers,
        "total_cases": summary.total_cases,
        "passed": summary.passed,
        "failed": summary.failed,
        "elapsed_seconds": summary.elapsed_seconds,
        "results": [asdict(result) for result in summary.results],
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    with csv_path.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for result in summary.results:
            row = asdict(result)
            row["duration_seconds"] = f"{row['duration_seconds']:.10f}"
            writer.writerow(row)

    return json_path, csv_path


def save_comparison(
    comparison: BenchmarkComparison,
    output_dir: str | Path = "reports",
    label: str = "performance",
) -> Path:
    """Write repeated timing measurements and PDC metrics to JSON."""

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = folder / f"{_safe_label(label)}_{timestamp}.json"
    payload = asdict(comparison)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path

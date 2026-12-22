"""Summarize CSV output from canoe_restbus_runner.py into RESULTS.md."""

from __future__ import annotations

import csv
from pathlib import Path
import sys


def summarize(csv_path: Path, out_md: Path) -> None:
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    total = len(rows)
    passed = sum(1 for r in rows if r["status"] == "PASS")
    failed = total - passed
    pass_rate = (passed / total * 100.0) if total else 0.0
    latencies = [float(r["latency_ms"]) for r in rows]
    avg_latency = (sum(latencies) / len(latencies)) if latencies else 0.0
    max_latency = max(latencies) if latencies else 0.0

    lines = [
        "# Test Results Summary",
        "",
        f"Source CSV: `{csv_path.name}`",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Total steps | {total} |",
        f"| Passed | {passed} |",
        f"| Failed | {failed} |",
        f"| Pass rate | {pass_rate:.1f}% |",
        f"| Avg readback latency | {avg_latency:.2f} ms |",
        f"| Max readback latency | {max_latency:.2f} ms |",
        "",
        "Generated from `--mode mock` dry-run output. Replace `sample_results.csv`",
        "with live Windows CANoe bench output after running `--mode live`.",
        "",
    ]
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else base_dir / "sample_results.csv"
    out_md = Path(sys.argv[2]) if len(sys.argv) > 2 else base_dir / "RESULTS.md"
    summarize(csv_path, out_md)
    print(f"Wrote {out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

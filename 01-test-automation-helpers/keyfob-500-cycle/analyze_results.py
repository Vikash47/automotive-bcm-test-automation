"""Summarize CSV output from keyfob_500_cycle.can into a Markdown report.

Usage:
  python3 analyze_results.py keyfob_500_cycle_results.csv
  python3 analyze_results.py sample_results.csv --label "Synthetic sample run"
"""

import argparse
import csv
import math
from pathlib import Path


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return ordered[idx]


def analyze(csv_path: Path, out_md: Path, label: str) -> None:
    lock_ms: list[float] = []
    unlock_ms: list[float] = []
    total = 0
    passed = 0
    failed = 0
    unavailable = 0
    timeouts = 0
    counter_gaps = 0
    prev_rc = None

    with csv_path.open(newline="") as f:
        for row in csv.DictReader(f):
            total += 1
            res = row["result"].strip().upper()
            if res == "PASS":
                passed += 1
            else:
                failed += 1

            lock_ok = int(row["lock_ok"])
            unlock_ok = int(row["unlock_ok"])
            state_end = int(row["lock_state_end"])
            rc = int(row["rolling_counter"])

            if state_end == 3:
                unavailable += 1
            elif not lock_ok or not unlock_ok:
                timeouts += 1

            if lock_ok and float(row["lock_latency_ms"]) > 0:
                lock_ms.append(float(row["lock_latency_ms"]))
            if unlock_ok and float(row["unlock_latency_ms"]) > 0:
                unlock_ms.append(float(row["unlock_latency_ms"]))

            if prev_rc is not None and rc <= prev_rc:
                counter_gaps += 1
            prev_rc = rc

    pass_rate = (passed / total * 100.0) if total else 0.0

    def stat_row(name: str, vals: list[float]) -> str:
        if not vals:
            return f"| {name} | n/a | n/a | n/a | n/a |"
        avg = sum(vals) / len(vals)
        return (
            f"| {name} | {min(vals):.0f} | {avg:.1f} | "
            f"{percentile(vals, 95):.0f} | {max(vals):.0f} |"
        )

    lines = [
        "# Key Fob 500-Cycle Test Results",
        "",
        f"Source: `{csv_path.name}` ({label})",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| :--- | :--- |",
        f"| Total cycles | {total} |",
        f"| Passed | {passed} |",
        f"| Failed | {failed} |",
        f"| Pass rate | {pass_rate:.2f}% |",
        f"| Feedback timeouts | {timeouts} |",
        f"| Unavailable (0x3) faults | {unavailable} |",
        f"| Rolling counter non-monotonic steps | {counter_gaps} |",
        "",
        "## Response latency (ms)",
        "",
        "| Action | Min | Avg | P95 | Max |",
        "| :--- | :--- | :--- | :--- | :--- |",
        stat_row("Lock", lock_ms),
        stat_row("Unlock", unlock_ms),
        "",
        "## How to regenerate",
        "",
        "Run: `python3 analyze_results.py <your_canoe_export.csv>`",
        "",
    ]

    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_md} ({passed}/{total} passed, {pass_rate:.2f}%)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--out", type=Path, default=Path("RESULTS.md"))
    parser.add_argument("--label", default="Bench capture")
    args = parser.parse_args()
    analyze(args.csv_file, args.out, args.label)


if __name__ == "__main__":
    main()

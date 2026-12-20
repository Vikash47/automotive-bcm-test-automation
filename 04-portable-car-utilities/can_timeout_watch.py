import csv
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class FrameRule:
    arb_id: int
    name: str
    expected_period_ms: float
    tolerance_ms: float = 50.0


def evaluate_log(
    events: List[tuple[float, int]],
    rules: Dict[int, FrameRule],
    out_csv: str = "can_check_report.csv",
) -> None:
    """Checks inter-frame timing gaps against expected cyclic periods."""
    last_seen: Dict[int, float] = {}
    findings = []

    for ts_s, arb_id in events:
        if arb_id not in rules:
            continue
        rule = rules[arb_id]
        if arb_id in last_seen:
            gap_ms = (ts_s - last_seen[arb_id]) * 1000.0
            max_gap = rule.expected_period_ms + rule.tolerance_ms
            if gap_ms > max_gap:
                findings.append({
                    "timestamp_s": round(ts_s, 3),
                    "signal_group": rule.name,
                    "arb_id": hex(arb_id),
                    "gap_ms": round(gap_ms, 1),
                    "limit_ms": max_gap,
                    "status": "TIMEOUT_FLAG",
                })
        last_seen[arb_id] = ts_s

    with open(out_csv, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["timestamp_s", "signal_group", "arb_id", "gap_ms", "limit_ms", "status"],
        )
        writer.writeheader()
        writer.writerows(findings)


if __name__ == "__main__":
    sample_rules = {
        0x100: FrameRule(0x100, "MSG_BODY_STATUS", expected_period_ms=100.0),
        0x210: FrameRule(0x210, "MSG_HMI_STATUS", expected_period_ms=200.0),
    }
    sample_events = [
        (0.00, 0x100),
        (0.10, 0x100),
        (0.32, 0x100),  # intentional gap to trigger flag
        (0.00, 0x210),
        (0.20, 0x210),
    ]
    evaluate_log(sample_events, sample_rules)
    print("Report written to can_check_report.csv")

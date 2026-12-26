from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class RelaySample:
    case_id: str
    command_on: bool
    sense_v: float
    load_a: float
    expected_diag: str


def diagnose_relay(
    sample: RelaySample,
    v_on_min: float = 9.0,
    v_off_max: float = 2.0,
    i_load_min: float = 0.25,
) -> str:
    """Classify 12V relay circuit state from command, sense voltage, and load current."""
    voltage_high = sample.sense_v >= v_on_min
    voltage_low = sample.sense_v <= v_off_max
    current_flowing = sample.load_a >= i_load_min

    if not sample.command_on:
        if voltage_low and not current_flowing:
            return "OK_OFF"
        if voltage_high and current_flowing:
            return "STUCK_ON_RELAY"
        return "PARASITIC_OR_WIRING_FAULT"

    if voltage_high and current_flowing:
        return "OK_ON"
    if voltage_high and not current_flowing:
        return "OPEN_LOAD_OR_BLOWN_FUSE"
    if voltage_low and current_flowing:
        return "SENSE_LINE_FAULT"
    if voltage_low and not current_flowing:
        return "RELAY_NOT_ENERGIZED"
    return "UNDERVOLTAGE_OR_PARTIAL_DROP"


def write_results_md(rows: List[dict], out_path: Path) -> None:
    total = len(rows)
    passed = sum(1 for r in rows if r["status"] == "PASS")
    failed = total - passed

    lines = [
        "# 12V Relay Feedback Bench Results",
        "",
        f"Total cases: {total} | Passed: {passed} | Failed: {failed}",
        "",
        "| Case | Cmd | Sense (V) | Current (A) | Expected | Computed | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['case_id']} | {r['cmd']} | {r['sense_v']:.1f} | {r['load_a']:.2f} | {r['expected']} | {r['computed']} | {r['status']} |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    samples = [
        RelaySample("TC-01", False, 0.1, 0.00, "OK_OFF"),
        RelaySample("TC-02", True, 12.2, 3.10, "OK_ON"),
        RelaySample("TC-03", True, 12.1, 0.02, "OPEN_LOAD_OR_BLOWN_FUSE"),
        RelaySample("TC-04", True, 0.2, 0.00, "RELAY_NOT_ENERGIZED"),
        RelaySample("TC-05", False, 12.3, 3.05, "STUCK_ON_RELAY"),
        RelaySample("TC-06", True, 0.0, 3.08, "SENSE_LINE_FAULT"),
    ]

    evaluated = []
    for s in samples:
        computed = diagnose_relay(s)
        evaluated.append({
            "case_id": s.case_id,
            "cmd": "ON" if s.command_on else "OFF",
            "sense_v": s.sense_v,
            "load_a": s.load_a,
            "expected": s.expected_diag,
            "computed": computed,
            "status": "PASS" if computed == s.expected_diag else "FAIL",
        })

    out_file = Path(__file__).parent / "RESULTS.md"
    write_results_md(evaluated, out_file)
    passed_count = sum(1 for r in evaluated if r["status"] == "PASS")
    print(f"Wrote {out_file} ({passed_count}/{len(evaluated)} passed)")

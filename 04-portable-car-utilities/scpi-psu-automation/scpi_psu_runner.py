import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple


MAX_SAFE_VOLTAGE_V = 16.0
MAX_SAFE_CURRENT_A = 10.0


@dataclass
class PsuStep:
    case_id: str
    set_voltage_v: float
    current_limit_a: float
    output_on: bool
    expect_allowed: bool


def check_safety_bounds(voltage_v: float, current_a: float) -> Tuple[bool, str]:
    if not (0.0 <= voltage_v <= MAX_SAFE_VOLTAGE_V):
        return False, f"Rejected voltage {voltage_v:.1f} V (limit 0.0 to {MAX_SAFE_VOLTAGE_V:.1f} V)."
    if not (0.0 <= current_a <= MAX_SAFE_CURRENT_A):
        return False, f"Rejected current {current_a:.1f} A (limit 0.0 to {MAX_SAFE_CURRENT_A:.1f} A)."
    return True, "Within software safety bounds."


def run_step(step: PsuStep, mode: str = "mock") -> dict:
    safe, reason = check_safety_bounds(step.set_voltage_v, step.current_limit_a)
    if not safe:
        return {
            "case_id": step.case_id,
            "set_v": step.set_voltage_v,
            "limit_a": step.current_limit_a,
            "output": "BLOCKED",
            "meas_v": None,
            "meas_a": None,
            "status": "PASS" if not step.expect_allowed else "FAIL",
            "note": reason,
        }

    if mode == "mock":
        meas_v = step.set_voltage_v if step.output_on else 0.0
        meas_a = 0.85 if (step.output_on and step.set_voltage_v >= 9.0) else 0.0
        scpi_preview = f"VOLT {step.set_voltage_v:.2f}; CURR {step.current_limit_a:.2f}; OUTP {'ON' if step.output_on else 'OFF'}"
        return {
            "case_id": step.case_id,
            "set_v": step.set_voltage_v,
            "limit_a": step.current_limit_a,
            "output": "ON" if step.output_on else "OFF",
            "meas_v": meas_v,
            "meas_a": meas_a,
            "status": "PASS" if step.expect_allowed else "FAIL",
            "note": f"Mock SCPI: {scpi_preview}",
        }

    raise RuntimeError("Live mode requires pyvisa and a connected USB SCPI power supply.")


def write_results_md(rows: List[dict], out_path: Path, mode: str) -> None:
    passed = sum(1 for r in rows if r["status"] == "PASS")
    lines = [
        "# SCPI Power Supply Automation Results",
        "",
        f"Mode: {mode} | Total steps: {len(rows)} | Passed: {passed} | Failed: {len(rows) - passed}",
        "",
        "| Case | Set (V) | Limit (A) | Output | Meas (V) | Meas (A) | Status | Note |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        mv = f"{r['meas_v']:.2f}" if r["meas_v"] is not None else "-"
        ma = f"{r['meas_a']:.2f}" if r["meas_a"] is not None else "-"
        lines.append(
            f"| {r['case_id']} | {r['set_v']:.1f} | {r['limit_a']:.1f} | {r['output']} | {mv} | {ma} | {r['status']} | {r['note']} |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SCPI programmable PSU sequence runner.")
    parser.add_argument("--mode", choices=["mock", "live"], default="mock")
    args = parser.parse_args()

    steps = [
        PsuStep("TC-01 Nominal 12V wake", 12.6, 5.0, True, True),
        PsuStep("TC-02 Low-voltage warning", 9.0, 5.0, True, True),
        PsuStep("TC-03 Overvoltage guard reject", 18.5, 5.0, True, False),
        PsuStep("TC-04 Safe shutdown", 0.0, 0.5, False, True),
    ]

    results = [run_step(s, mode=args.mode) for s in steps]
    out_file = Path(__file__).parent / "RESULTS.md"
    write_results_md(results, out_file, mode=args.mode)
    passed_count = sum(1 for r in results if r["status"] == "PASS")
    print(f"Wrote {out_file} ({passed_count}/{len(results)} passed)")

from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class RoutineCase:
    case_id: str
    description: str
    request_hex: str
    expected_prefix_hex: str
    actual_hex: str
    latency_ms: float
    p2_limit_ms: float = 50.0


def evaluate_case(case: RoutineCase) -> dict:
    exp = case.expected_prefix_hex.replace(" ", "").upper()
    act = case.actual_hex.replace(" ", "").upper()
    response_ok = act.startswith(exp)
    timing_ok = case.latency_ms <= case.p2_limit_ms
    passed = response_ok and timing_ok

    if not response_ok:
        note = f"Expected prefix {case.expected_prefix_hex}, got {case.actual_hex}"
    elif not timing_ok:
        note = f"Latency {case.latency_ms:.1f} ms exceeded P2 limit {case.p2_limit_ms:.1f} ms"
    else:
        note = "OK"

    return {
        "case_id": case.case_id,
        "description": case.description,
        "request": case.request_hex,
        "expected": case.expected_prefix_hex,
        "actual": case.actual_hex,
        "latency_ms": case.latency_ms,
        "status": "PASS" if passed else "FAIL",
        "note": note,
    }


def write_results_md(results: List[dict], out_path: Path) -> None:
    total = len(results)
    passed_count = sum(1 for r in results if r["status"] == "PASS")
    failed_count = total - passed_count
    nrc_count = sum(1 for r in results if r["actual"].replace(" ", "").upper().startswith("7F"))

    lines = [
        "# RoutineControl (0x31) Computed Test Results",
        "",
        f"Total cases: {total} | Passed: {passed_count} | Failed: {failed_count} | Negative responses checked: {nrc_count}",
        "",
        "| Case | Check | Request | Expected | Actual | Latency (ms) | Status | Note |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    for r in results:
        lines.append(
            f"| {r['case_id']} | {r['description']} | `{r['request']}` | `{r['expected']}` | `{r['actual']}` | {r['latency_ms']:.1f} | {r['status']} | {r['note']} |"
        )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sample_cases = [
        RoutineCase("TC-01", "Default session reject", "31 01 03 00 01", "7F 31 7E", "7F 31 7E", 12.4),
        RoutineCase("TC-02", "Nominal start", "31 01 03 00 01", "71 01 03 00", "71 01 03 00", 18.2),
        RoutineCase("TC-03", "Parameter clamp", "31 01 03 00 05", "71 01 03 00", "71 01 03 00", 19.0),
        RoutineCase("TC-04", "Nominal stop", "31 02 03 00", "71 02 03 00", "71 02 03 00", 14.8),
        RoutineCase("TC-05", "Speed precondition fail", "31 01 03 00 01", "7F 31 22", "7F 31 22", 11.6),
        RoutineCase("TC-06", "Session exit auto-stop", "10 01", "50 01", "50 01 00 32 01 F4", 9.5),
        RoutineCase("TC-07", "Invalid sub-function", "31 04 03 00", "7F 31 12", "7F 31 12", 10.1),
    ]

    evaluated = [evaluate_case(c) for c in sample_cases]
    output_file = Path(__file__).parent / "RESULTS.md"
    write_results_md(evaluated, output_file)
    print(f"Wrote {output_file} ({sum(r['status'] == 'PASS' for r in evaluated)}/{len(evaluated)} passed)")

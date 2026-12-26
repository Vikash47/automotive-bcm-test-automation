from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class WakeCase:
    case_id: str
    t15: int
    pwr_active: int
    charging: int
    precon: int
    topup: int
    peer_standby: str
    elapsed_s: float
    expected_feed: str
    note: str


def evaluate_wake_feed(case: WakeCase, fallback_s: float = 30.0) -> str:
    """Return expected auxiliary wake-up feed state under parallel release rules."""
    any_keep_awake = any([case.t15, case.pwr_active, case.charging, case.precon, case.topup])
    if any_keep_awake:
        return "ACTIVE"
    if case.peer_standby == "0x1" or case.elapsed_s >= fallback_s:
        return "RELEASED"
    return "ACTIVE"


def write_results_md(rows: List[dict], out_path: Path) -> None:
    total = len(rows)
    passed = sum(1 for r in rows if r["status"] == "PASS")
    failed = total - passed

    lines = [
        "# Wake-Up Fallback Truth Table Results",
        "",
        f"Total cases: {total} | Passed: {passed} | Failed: {failed}",
        "",
        "| Case | Peer Standby | Elapsed (s) | Expected | Computed | Status | Note |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['case_id']} | `{r['peer_standby']}` | {r['elapsed_s']:.1f} | {r['expected']} | {r['computed']} | {r['status']} | {r['note']} |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    cases = [
        WakeCase("TC-01", 1, 0, 0, 0, 0, "0x1", 35.0, "ACTIVE", "T15 ON blocks release"),
        WakeCase("TC-02", 0, 1, 0, 0, 0, "0x1", 35.0, "ACTIVE", "Power state active blocks release"),
        WakeCase("TC-03", 0, 0, 1, 0, 0, "0x1", 35.0, "ACTIVE", "Charging blocks release"),
        WakeCase("TC-04", 0, 0, 0, 1, 0, "0x1", 35.0, "ACTIVE", "Preconditioning blocks release"),
        WakeCase("TC-05", 0, 0, 0, 0, 1, "0x1", 35.0, "ACTIVE", "12V top-up blocks release"),
        WakeCase("TC-06", 0, 0, 0, 0, 0, "0x0", 12.0, "ACTIVE", "Waiting on standby or timer"),
        WakeCase("TC-07", 0, 0, 0, 0, 0, "0x1", 4.2, "RELEASED", "Released early on peer standby"),
        WakeCase("TC-08", 0, 0, 0, 0, 0, "0x0", 30.2, "RELEASED", "Released on 30 s fallback"),
        WakeCase("TC-09", 0, 0, 0, 0, 0, "Invalid", 30.3, "RELEASED", "Missing peer signal fallback"),
    ]

    evaluated = []
    for c in cases:
        computed = evaluate_wake_feed(c)
        evaluated.append({
            "case_id": c.case_id,
            "peer_standby": c.peer_standby,
            "elapsed_s": c.elapsed_s,
            "expected": c.expected_feed,
            "computed": computed,
            "status": "PASS" if computed == c.expected_feed else "FAIL",
            "note": c.note,
        })

    out_file = Path(__file__).parent / "RESULTS.md"
    write_results_md(evaluated, out_file)
    passed_count = sum(1 for r in evaluated if r["status"] == "PASS")
    print(f"Wrote {out_file} ({passed_count}/{len(evaluated)} passed)")

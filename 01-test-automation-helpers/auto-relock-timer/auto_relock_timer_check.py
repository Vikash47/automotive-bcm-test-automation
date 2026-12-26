from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple


@dataclass
class BusEvent:
    timestamp_s: float
    signal: str
    value: str


@dataclass
class RelockResult:
    case_name: str
    passed: bool
    detail: str


def check_auto_relock(
    case_name: str,
    events: List[BusEvent],
    timeout_s: float = 30.0,
    tolerance_s: float = 0.5,
    expect_relock: bool = True,
    reload_on_second_unlock: bool = True,
) -> RelockResult:
    """Validate BCM auto re-lock timing from an ordered list of bus events."""
    unlock_anchor: Optional[float] = None
    lock_time: Optional[float] = None

    for ev in events:
        if ev.signal == "SIG_FOB_UNLOCK_CMD" and ev.value == "1":
            if unlock_anchor is None or reload_on_second_unlock:
                unlock_anchor = ev.timestamp_s
        elif ev.signal == "SIG_LOCK_STATE" and ev.value == "LOCKED":
            if unlock_anchor is not None and lock_time is None:
                lock_time = ev.timestamp_s

    if unlock_anchor is None:
        return RelockResult(case_name, False, "No fob unlock trigger found in trace.")

    if not expect_relock:
        if lock_time is None:
            return RelockResult(case_name, True, "Correctly remained unlocked.")
        delta = lock_time - unlock_anchor
        return RelockResult(
            case_name,
            False,
            f"Unexpected auto re-lock at {delta:.2f} s after unlock.",
        )

    if lock_time is None:
        return RelockResult(case_name, False, "Vehicle did not re-lock within trace.")

    elapsed = lock_time - unlock_anchor
    low = timeout_s - tolerance_s
    high = timeout_s + tolerance_s
    passed = low <= elapsed <= high
    detail = f"Re-locked in {elapsed:.2f} s (expected {timeout_s:.2f} s +/- {tolerance_s:.2f} s)."
    return RelockResult(case_name, passed, detail)


def run_suite(cases: List[Tuple[str, List[BusEvent], bool, bool]]) -> List[RelockResult]:
    return [
        check_auto_relock(
            case_name=name,
            events=events,
            expect_relock=expect_relock,
            reload_on_second_unlock=reload,
        )
        for name, events, expect_relock, reload in cases
    ]


def write_results_md(results: List[RelockResult], out_path: Path) -> None:
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed
    lines = [
        "# Auto Re-Lock Timer Check Results",
        "",
        f"Total cases: {total} | Passed: {passed} | Failed: {failed}",
        "",
        "| Case | Status | Detail |",
        "| :--- | :--- | :--- |",
    ]
    for r in results:
        lines.append(f"| {r.case_name} | {'PASS' if r.passed else 'FAIL'} | {r.detail} |")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sample_cases = [
        (
            "TC-01 Nominal re-lock",
            [
                BusEvent(0.0, "SIG_FOB_UNLOCK_CMD", "1"),
                BusEvent(30.2, "SIG_LOCK_STATE", "LOCKED"),
            ],
            True,
            True,
        ),
        (
            "TC-02 Door-open cancel",
            [
                BusEvent(0.0, "SIG_FOB_UNLOCK_CMD", "1"),
                BusEvent(5.0, "SIG_DOOR_AJAR_FL", "1"),
                BusEvent(8.0, "SIG_DOOR_AJAR_FL", "0"),
            ],
            False,
            True,
        ),
        (
            "TC-05 Repeated unlock (reload)",
            [
                BusEvent(0.0, "SIG_FOB_UNLOCK_CMD", "1"),
                BusEvent(15.0, "SIG_FOB_UNLOCK_CMD", "1"),
                BusEvent(45.1, "SIG_LOCK_STATE", "LOCKED"),
            ],
            True,
            True,
        ),
    ]

    results = run_suite(sample_cases)
    out_file = Path(__file__).parent / "RESULTS.md"
    write_results_md(results, out_file)
    for res in results:
        status = "PASS" if res.passed else "FAIL"
        print(f"[{status}] {res.case_name}: {res.detail}")
    print(f"Wrote {out_file}")

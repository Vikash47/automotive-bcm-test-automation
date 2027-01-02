"""
Counter-based DTC maturation and dematuration simulator and verifier.

Uses generic ISO 14229-1 status byte bits for a placeholder BCM fault
(DTC_EXAMPLE_01, 0x900112) and writes computed RESULTS.md in the same folder.
"""

from dataclasses import dataclass
from pathlib import Path

BIT_TEST_FAILED = 0x01
BIT_TEST_FAILED_THIS_OP_CYCLE = 0x02
BIT_PENDING_DTC = 0x04
BIT_CONFIRMED_DTC = 0x08


@dataclass
class DtcConfig:
    dtc_code: str = "0x900112"
    step_up: int = 4
    step_down: int = 2
    fail_threshold: int = 12
    pass_threshold: int = -8
    jump_to_zero: bool = True
    cycles_to_confirm: int = 2
    healing_cycles: int = 3


class DtcMonitor:
    def __init__(self, config: DtcConfig) -> None:
        self.cfg = config
        self.counter = 0
        self.test_failed = False
        self.failed_this_cycle = False
        self.pending = False
        self.confirmed = False
        self.failed_cycle_count = 0
        self.clean_cycle_count = 0

    def status_byte(self) -> int:
        status = 0
        if self.test_failed:
            status |= BIT_TEST_FAILED
        if self.failed_this_cycle:
            status |= BIT_TEST_FAILED_THIS_OP_CYCLE
        if self.pending:
            status |= BIT_PENDING_DTC
        if self.confirmed:
            status |= BIT_CONFIRMED_DTC
        return status

    def sample(self, fault_present: bool, enable_ok: bool = True) -> None:
        if not enable_ok:
            return
        if fault_present:
            if self.cfg.jump_to_zero and self.counter < 0:
                self.counter = 0
            self.counter = min(self.cfg.fail_threshold, self.counter + self.cfg.step_up)
            if self.counter >= self.cfg.fail_threshold:
                self.test_failed = True
                if not self.failed_this_cycle:
                    self.failed_this_cycle = True
                    self.pending = True
                    self.failed_cycle_count += 1
                    self.clean_cycle_count = 0
                    if self.failed_cycle_count >= self.cfg.cycles_to_confirm:
                        self.confirmed = True
        else:
            if self.cfg.jump_to_zero and self.counter > 0:
                self.counter = 0
            self.counter = max(self.cfg.pass_threshold, self.counter - self.cfg.step_down)
            if self.counter <= self.cfg.pass_threshold:
                self.test_failed = False

    def end_operation_cycle(self) -> None:
        if not self.failed_this_cycle:
            if self.pending:
                self.pending = False
            if self.confirmed:
                self.clean_cycle_count += 1
                if self.clean_cycle_count >= self.cfg.healing_cycles:
                    self.confirmed = False
                    self.failed_cycle_count = 0
        self.failed_this_cycle = False
        self.counter = 0
        self.test_failed = False

    def clear_dtc(self) -> None:
        self.counter = 0
        self.test_failed = False
        self.failed_this_cycle = False
        self.pending = False
        self.confirmed = False
        self.failed_cycle_count = 0
        self.clean_cycle_count = 0


def run_cases() -> list[tuple[str, str, str, str, str]]:
    cfg = DtcConfig()
    mon = DtcMonitor(cfg)
    results: list[tuple[str, str, str, str, str]] = []

    def check(tc_id: str, name: str, expected_status: int, expected_counter: int) -> None:
        actual_status = mon.status_byte()
        passed = (actual_status == expected_status) and (mon.counter == expected_counter)
        results.append(
            (
                tc_id,
                name,
                f"0x{expected_status:02X} (cnt={expected_counter})",
                f"0x{actual_status:02X} (cnt={mon.counter})",
                "PASS" if passed else "FAIL",
            )
        )

    mon.clear_dtc()
    check("TC-01", "Clean baseline after 14 FF FF FF", 0x00, 0)

    mon.sample(True)
    mon.sample(True)
    mon.sample(False)
    check("TC-02", "Sub-threshold glitch with jump-down", 0x00, -2)

    mon.clear_dtc()
    for _ in range(3):
        mon.sample(True)
    check("TC-03", "Cycle 1 maturation (3 failed samples)", 0x07, 12)

    for _ in range(4):
        mon.sample(False)
    check("TC-04", "Cycle 1 dematuration (4 passed samples)", 0x06, -8)

    mon.end_operation_cycle()
    for _ in range(3):
        mon.sample(True)
    check("TC-05", "Cycle 2 re-maturation confirms DTC", 0x0F, 12)

    prev_status = mon.status_byte()
    prev_counter = mon.counter
    mon.end_operation_cycle()
    for _ in range(5):
        mon.sample(True, enable_ok=False)
    check("TC-06", "Enable condition inhibit (low voltage)", 0x0C, 0)
    assert prev_status == 0x0F and prev_counter == 12

    mon.end_operation_cycle()
    mon.end_operation_cycle()
    mon.end_operation_cycle()
    check("TC-07", "3 clean operation cycles heal DTC", 0x00, 0)

    for _ in range(3):
        mon.sample(True)
    mon.clear_dtc()
    check("TC-08", "Tester clear resets counter and status", 0x00, 0)

    return results


def write_results(results: list[tuple[str, str, str, str, str]]) -> None:
    passed = sum(1 for row in results if row[4] == "PASS")
    total = len(results)
    lines = [
        "# DTC Maturation and Dematuration Test Results",
        "",
        "Generated by running `python3 dtc_debounce_check.py` on macOS.",
        "",
        f"Summary: {passed}/{total} cases passed.",
        "",
        "| Case | Scenario | Expected | Actual | Result |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for tc_id, name, expected, actual, status in results:
        lines.append(f"| {tc_id} | {name} | {expected} | {actual} | {status} |")
    lines.append("")

    out_path = Path(__file__).resolve().parent / "RESULTS.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    case_results = run_cases()
    write_results(case_results)
    for row in case_results:
        print(f"{row[0]} {row[4]}: {row[1]} -> {row[3]}")
    if any(row[4] != "PASS" for row in case_results):
        raise SystemExit(1)

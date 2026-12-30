from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class TxEvent:
    cycle: int
    timestamp_ms: int
    arb_id: int
    byte0: int


def simulate_sequence(
    total_cycles: int = 13,
    period_ms: int = 1000,
    switch_after: int = 10,
    msg_a_id: int = 0x110,
    msg_b_id: int = 0x120,
) -> List[TxEvent]:
    events: List[TxEvent] = []
    for cycle in range(1, total_cycles + 1):
        arb_id = msg_a_id if cycle <= switch_after else msg_b_id
        events.append(
            TxEvent(
                cycle=cycle,
                timestamp_ms=cycle * period_ms,
                arb_id=arb_id,
                byte0=cycle & 0xFF,
            )
        )
    return events


def write_results_md(events: List[TxEvent], out_path: Path, switch_after: int = 10) -> None:
    msg_a_count = sum(1 for e in events if e.arb_id == 0x110)
    msg_b_count = sum(1 for e in events if e.arb_id == 0x120)
    cycle_11_ok = any(e.cycle == 11 and e.arb_id == 0x120 for e in events)
    passed = (msg_a_count == switch_after) and cycle_11_ok

    lines = [
        "# CAPL Sequential Transmission Results",
        "",
        f"Total cycles: {len(events)} | MSG_A (0x110): {msg_a_count} | MSG_B (0x120): {msg_b_count} | Switch on cycle 11: {'PASS' if passed else 'FAIL'}",
        "",
        "| Cycle | Time (ms) | Arb ID | Byte 0 | Expected Frame |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for e in events:
        expected = "MSG_A" if e.cycle <= switch_after else "MSG_B"
        lines.append(
            f"| {e.cycle} | {e.timestamp_ms} | `0x{e.arb_id:03X}` | `0x{e.byte0:02X}` | {expected} |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    tx_events = simulate_sequence()
    out_file = Path(__file__).parent / "RESULTS.md"
    write_results_md(tx_events, out_file)
    print(f"Wrote {out_file} ({len(tx_events)} cycles simulated)")

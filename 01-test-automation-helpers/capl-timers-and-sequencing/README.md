# CAPL Timers, Event Handlers, and Sequential Cyclic Transmission

Sanitized CAPL reference script and Python sequence checker covering two common CANoe simulation patterns: key-triggered cyclic transmission and counter-based switching between two frames.

## Problem

When bringing up a bench simulation without a full OEM database, engineers often need quick event-driven frames: kick off a periodic message from a keypress, or transmit one frame for N cycles before handing off to a second frame. Doing that manually with interactive generators makes timing checks hard to repeat.

## Simplified Solution

Use `sequential_tx_demo.can` inside CANoe to demonstrate `on start`, `on key`, and `on timer` handlers with an integer cycle counter (`MSG_A`, `0x110`, 10 cycles at 1000 ms, then switching to `MSG_B`, `0x120`). Pair it with `sequential_tx_check.py` to validate the expected sequence locally on macOS or Linux and write `RESULTS.md`.

## Preconditions

- Vector CANoe measurement active on a non-safety bench channel (for `.can` execution)
- Generic frame IDs `0x110` (`MSG_A`) and `0x120` (`MSG_B`) free on the target bench bus
- Python 3 available for offline sequence verification via `sequential_tx_check.py`

## Test Procedure and Acceptance Criteria

| Case | Scenario | Expected Bus Behavior | Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| TC-01 Key-triggered cyclic start | Press key `'s'` to start timer | `MSG_A` (`0x110`) starts transmitting every 1000 ms | First frame at 1000 ms +/- 50 ms |
| TC-02 Cycles 1 through 10 | Let timer run for 10 ticks | `MSG_A` (`0x110`) sent on cycles 1 through 10 | Exactly 10 frames of `0x110`, cycle counter 1..10 |
| TC-03 Switch on cycle 11 | Observe tick 11 and beyond | Transmission switches cleanly to `MSG_B` (`0x120`) | Cycle 11 emits `0x120`; no duplicate `0x110` |
| TC-04 Key stop / reset | Press key `'x'` | Timer cancels and cycle counter resets to 0 | Bus quiet after stop; next start begins at cycle 1 |

## Systems-Level Verification Notes

- Check byte-level DLC and endianness before reusing raw CAPL frames alongside database-defined messages on the same bus.
- Avoid blocking calls inside `on timer` handlers; keep timer callbacks short so cyclic jitter stays within tolerance.
- Reset both the timer and the cycle counter on stop/measurement restart so repeated runs start deterministically.

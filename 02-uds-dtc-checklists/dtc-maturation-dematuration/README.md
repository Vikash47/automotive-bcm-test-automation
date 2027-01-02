# DTC Maturation and Dematuration Verification Checklist

Reusable test checklist and Python counter-based debounce simulator for verifying diagnostic trouble code (DTC) maturation, dematuration, operation-cycle confirmation, and ISO 14229-1 status byte transitions on a generic Body Control Module (BCM).

## Problem

Teams often verify only that a fault sets a DTC when an input is shorted or disconnected and clears after `0x14` ClearDiagnosticInformation. That misses common defects in debounce and healing logic: counter failing to jump to 0 on a direction flip, `confirmedDTC` (bit 3) asserting before `testFailed` (bit 0) matures, `pendingDTC` (bit 2) sticking across clean operation cycles, or faults maturing while enable conditions such as battery voltage or ignition state are invalid.

## Simplified Solution

Model the generic counter-based debounce state machine (ISO 14229-1 / AUTOSAR Dem style) for one placeholder fault (`DTC_EXAMPLE_01`, `0x900112`) with explicit thresholds, step sizes, jump-to-zero behavior, and healing cycles, then run `dtc_debounce_check.py` to verify all 8 scenarios and generate `RESULTS.md`.

## Preconditions

- Battery voltage stable between 11.5 V and 15.0 V (within DTC monitor enable window)
- Terminal 15 ON (`SIG_T15_STATUS == 1`)
- DTC setting enabled (`$85 01`) and communication control normal
- Baseline clean state verified via `19 02 09` (no active or confirmed DTCs)
- Diagnostic tester configured for physical addressing to target ECU

## Generic Monitor Parameters

| Parameter | Generic Value | Description |
| :--- | :--- | :--- |
| Monitor period | 100 ms | Task rate for sampling fault condition |
| Fail step (`step_up`) | +4 | Counter increment on failed sample |
| Pass step (`step_down`) | -2 | Counter decrement on passed sample |
| Maturation threshold | +12 | Counter value where `testFailed` sets (3 failed samples from 0) |
| Dematuration threshold | -8 | Counter value where `testFailed` clears (4 passed samples from 0) |
| Jump-down / Jump-up | enabled (reset to 0) | Counter snaps to 0 before moving in the opposite direction |
| Operation cycles to confirm | 2 | Failed cycles required to latch `confirmedDTC` |
| Healing cycles to clear confirmed | 3 | Consecutive fault-free cycles to clear `confirmedDTC` |

## Test Procedure and Acceptance Criteria

| Case | Scenario | Stimulus | Expected Status Byte / Result |
| :--- | :--- | :--- | :--- |
| TC-01 Clean baseline | Init | Clear DTCs (`14 FF FF FF`), read `19 02 09` | Counter 0, status `0x00` |
| TC-02 Sub-threshold glitch | Transient fault | Inject 2 failed samples (+8), then 1 passed sample | Jump-down resets counter to 0 then -2; no `testFailed` (`0x00`) |
| TC-03 First maturation | Cycle 1 fault | Inject 3 consecutive failed samples (+12) | `testFailed` (bit 0), `testFailedThisOperationCycle` (bit 1), `pendingDTC` (bit 2) set (`0x07`) |
| TC-04 Dematuration | Cycle 1 recovery | Inject 4 consecutive passed samples (-8) | Counter reaches -8; `testFailed` clears, `testFailedThisOperationCycle` and `pendingDTC` stay latched (`0x06`) |
| TC-05 Second cycle confirm | Cycle 2 fault | Start new op cycle, mature fault again | `confirmedDTC` (bit 3) latches alongside bits 0, 1, 2 (`0x0F`) |
| TC-06 Enable condition guard | Low voltage | Drop battery to 9.0 V and inject 5 failed samples | Monitor inhibited; counter does not move, status unchanged |
| TC-07 Healing cycles | Clean cycles | Run 3 consecutive fault-free operation cycles | `pendingDTC` clears after cycle 1 clean; `confirmedDTC` clears after 3 clean cycles (`0x00`) |
| TC-08 Diagnostic clear | Tester clear | Re-mature fault, send `14 FF FF FF` | Counter resets to 0 and status byte returns to `0x00` |

## Systems-Level Verification Notes

- Always verify the exact ISO 14229 status mask used in `19 02 <mask>` queries. A mask of `0x08` hides pending and active-only faults, while `0x09` returns both `testFailed` and `confirmedDTC`.
- Confirm whether your ECU specification expects jump-to-zero behavior on pass/fail transitions or continuous stepping. Mixed implementations often cause intermittent glitch tests to fail in HIL.
- Test operation-cycle boundaries explicitly (ignition OFF/ON or sleep/wake) rather than calling clear routines between cycles, because `pendingDTC` and `confirmedDTC` transitions depend on cycle completion.
- Check that snapshot (freeze-frame) data is captured only once at maturation or first confirmation per spec, and is not overwritten on every subsequent 100 ms sample.

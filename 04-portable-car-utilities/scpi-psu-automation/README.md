# Automated Programmable Power Supply (SCPI over USB)

Python helper and bench checklist for automating programmable DC power supplies via PyVISA and SCPI commands over USB. Supports `--mode mock` on macOS or Linux for offline verification and `--mode live` once connected to a VISA-compatible bench PSU.

## Problem

Manually dialing supply voltage, current limits, and output enables during cranking-dip, undervoltage, or sleep-current checks slows down ECU bench testing and introduces inconsistent dwell times.

## Simplified Solution

Wrap core SCPI commands (`*IDN?`, `VOLT`, `CURR`, `OUTP`, `MEAS:VOLT?`, `MEAS:CURR?`) inside a small Python runner (`scpi_psu_runner.py`) with hard software bounds checking before any live write. Run a mock sequence first to verify setpoints and generate `RESULTS.md`.

## Prerequisites (Live Bench Mode)

- Programmable PSU powered ON and connected over USB (for example, SCPI-capable ITECH, Keysight E36300/E36xx, or GW Instek bench supplies)
- VISA backend/driver installed (such as NI-VISA or compatible runtime) and device visible
- `pyvisa` installed in the bench Python environment
- Output leads wired correctly to the DUT with appropriate fuse protection and polarity verified

## Test Procedure and Acceptance Criteria

| Case | Target Voltage (V) | Current Limit (A) | Output | Expected Readback Window |
| :--- | :--- | :--- | :--- | :--- |
| TC-01 Nominal 12V wake | 12.6 | 5.0 | ON | 12.4 V to 12.8 V, I <= 5.0 A |
| TC-02 Low-voltage warning | 9.0 | 5.0 | ON | 8.8 V to 9.2 V, I <= 5.0 A |
| TC-03 Overvoltage guard reject | 18.5 | 5.0 | BLOCKED | Software guard rejects > 16.0 V setpoint |
| TC-04 Safe shutdown | 0.0 | 0.5 | OFF | Output disabled cleanly |

## Systems-Level Verification Notes

- Always enforce an upper voltage clamp inside the test script (for example, 16.0 V max for a 12V body controller) so a typo cannot damage the DUT.
- Read back `MEAS:VOLT?` and `MEAS:CURR?` after changing setpoints rather than assuming the supply reached steady state immediately.
- Verify exact SCPI dialect per PSU model (`VOLT` vs `SOUR:VOLT`, `OUTP ON` vs `OUTP 1`) before enabling live mode.

# UDS RoutineControl (0x31) Verification Checklist

Repeatable test procedure and Python response validator for verifying UDS RoutineControl StartRoutine (`0x01`) and StopRoutine (`0x02`) services, including session preconditions, input parameter clamping, and negative response codes (NRCs).

## Problem

Actuator and EOL test routines frequently fail in late validation because teams test only the happy path inside an Extended Diagnostic Session. Common gaps include routines running in the Default Session without returning `NRC 0x7E`, out-of-range duty cycle or mode parameters causing undefined behavior instead of clamping or returning `NRC 0x31`, and actuators staying latched after exiting the session.

## Simplified Solution

Use a fixed 7-case diagnostic matrix for every generic Routine ID (`RID_EXAMPLE_01`, `0x0300`), then feed captured request/response pairs into `routine_control_check.py` to generate a pass/fail table and write `RESULTS.md` for test review.

## Preconditions

- Battery voltage stable between 12.0 V and 14.5 V
- Vehicle speed at 0 kph (`SIG_VEH_SPEED == 0`)
- Terminal 15 ON (`SIG_T15_STATUS == 1`)
- No active safe-state fault inhibiting output actuation
- Diagnostic tester configured for physical addressing to target ECU

## Test Procedure and Acceptance Criteria

| Case | Setup / Session | Request (Hex) | Expected Response |
| :--- | :--- | :--- | :--- |
| TC-01 Default session reject | Default Session (`$10 01`) | `31 01 03 00 01` | Negative response `7F 31 7E` (subFunctionNotSupportedInActiveSession or serviceNotSupportedInActiveSession per spec) |
| TC-02 Nominal start | Extended Session (`$10 03`), speed 0 kph | `31 01 03 00 01` | Positive response `71 01 03 00` within P2 timeout; output applied |
| TC-03 Parameter clamp check | Extended Session (`$10 03`) | `31 01 03 00 05` | Positive response `71 01 03 00` with internal command clamped to max `0x01`, OR `7F 31 31` if spec forbids clamping |
| TC-04 Nominal stop | Extended Session (`$10 03`), routine active | `31 02 03 00` | Positive response `71 02 03 00`; output returns to default state |
| TC-05 Precondition fail | Extended Session (`$10 03`), `SIG_VEH_SPEED > 0` | `31 01 03 00 01` | Negative response `7F 31 22` (conditionsNotCorrect) |
| TC-06 Session exit auto-stop | Start routine, then send `$10 01` | `10 01` | Positive response `50 01 ...`; actuator drops back to default state |
| TC-07 Invalid sub-function | Extended Session (`$10 03`) | `31 04 03 00` | Negative response `7F 31 12` (subFunctionNotSupported) |

## Systems-Level Verification Notes

- Check actual bus or pin state after `71 01` rather than trusting the UDS positive response alone. A routine can acknowledge immediately while an internal precondition blocks the output signal.
- Confirm the ECU exits active routine output cleanly on both `$10 01` (return to Default Session) and TesterPresent (`$3E`) timeout.
- Lock in one documented rule per RID for out-of-range inputs: either clamp to the maximum valid value or reject with `NRC 0x31`. Do not mix behaviors silently across sibling routines.
- Verify that ECU reset (`$11`) and communication control (`$28`) / DTC setting (`$85`) preconditions share the same vehicle-speed and ignition-state guard logic where required by your diagnostic specification (CDD/ODX).

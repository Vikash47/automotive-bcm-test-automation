# Auto Re-Lock Timer Verification (BCM)

Repeatable functional test procedure and Python timing checker for verifying BCM auto re-lock logic after a key fob unlock event.

## Problem

Auto re-lock bugs usually hide in edge conditions rather than the happy path. A manual bench check confirms that doors re-lock after 30 seconds, yet misses cases where a door-ajar glitch resets the timer, ignition turns ON mid-countdown, or a second fob press cancels the pending lock. Running those permutations by hand eats up bench time and produces inconsistent pass/fail notes.

## Simplified Solution

Split verification into two parts: a short signal-level test matrix covering nominal, cancel, and inhibit cases, and a small Python evaluator that checks event timestamps from a CAN trace or automated runner against the expected re-lock window.

## Preconditions

- Battery voltage stable in nominal range (12.0 V to 14.5 V)
- All doors, hood, and liftgate closed (`SIG_DOOR_AJAR_* == 0`)
- Terminal 15 OFF (`SIG_T15_STATUS == 0`)
- Vehicle initially locked (`SIG_LOCK_STATE == LOCKED`)
- No active diagnostic session overriding body outputs

## Test Procedure and Acceptance Criteria

| Case | Trigger / Stimulus | Expected BCM Output | Tolerance |
| :--- | :--- | :--- | :--- |
| TC-01 Nominal re-lock | Send `SIG_FOB_UNLOCK_CMD`, keep all doors closed and T15 OFF | `SIG_LOCK_STATE` transitions to `LOCKED` at configured timeout (e.g. 30.0 s) | +/- 500 ms |
| TC-02 Door-open cancel | Unlock via fob, open driver door (`SIG_DOOR_AJAR_FL == 1`) at 5 s, close at 8 s | Timer cancels on door open; vehicle stays `UNLOCKED` past 30.0 s | No lock command emitted |
| TC-03 Ignition cancel | Unlock via fob, switch `SIG_T15_STATUS == 1` at 10 s | Timer cancels immediately; vehicle stays `UNLOCKED` past 30.0 s | No lock command emitted |
| TC-04 Manual lock override | Unlock via fob, send `SIG_FOB_LOCK_CMD` at 12 s | Locks immediately on manual command; no duplicate lock pulse at 30.0 s | One lock actuation only |
| TC-05 Repeated unlock | Unlock via fob at 0 s, send second `SIG_FOB_UNLOCK_CMD` at 15 s | Verify per spec whether countdown reloads from 15 s or finishes from 0 s | +/- 500 ms from expected anchor |

## Systems-Level Verification Notes

- Check both the bus command (`MSG_DOOR_STATUS` / lock state signal) and physical latch feedback if the test rig measures actuator current. A CAN signal saying `LOCKED` does not guarantee the latch driver actually energized.
- If the BCM uses a shared wake-up or network management fallback timer (for example, 30 s after T15 OFF), keep that timer separate from the auto re-lock window in logs so a bus-sleep transition is not misread as a re-lock trigger.
- Watch for contact bounce on `SIG_DOOR_AJAR_*` inputs. A brief glitch shorter than the debounce window should not cancel an active auto re-lock countdown.
- Confirm the exact re-lock timeout and repeated-unlock behavior against your program calibration sheet before locking tolerances into CI.

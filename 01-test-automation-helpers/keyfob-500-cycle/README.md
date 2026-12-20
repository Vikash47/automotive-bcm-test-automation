# Key Fob 500-Cycle Lock/Unlock Automation (CANoe / CAPL)

This helper runs a repeatable 500-cycle remote key fob lock and unlock endurance
sequence in Vector CANoe. It exists because naive back-to-back button loops break
fast on real body control modules (BCMs).

## Why naive loops fail on a real BCM

When you fire lock and unlock commands in a tight timer loop, four things usually
trip the test before you reach cycle 500:

1. Play protection lockouts.
   Most BCMs maintain an activation counter that increments on every lock or unlock
   command (internal or external). If the counter crosses a threshold, new commands
   are silently blocked until enough idle time passes (often 5 seconds per decrement,
   so 10 seconds idle to release after hitting the cap), with at most one emergency
   unlock allowed while locked.

2. Actuator busy windows.
   Door lock motors take time to drive and brake (for example, around 250 ms drive
   plus 50 ms brake, plus mechanical settle time). Commands sent while the central
   locking state machine is still driving the motors are ignored, causing false failures.

3. Single-press vs. double-press ambiguity.
   On many platforms, a single unlock press unlocks only the driver door, while two
   presses within 3 seconds unlock all doors and the tailgate. A second lock press
   within 3 seconds skips the motor drive and only triggers an acknowledgement horn chirp.

4. Rolling counter and wakeup handling.
   RF command frames typically carry a 32-bit rolling counter (with wrap-around
   handling) and a command byte (`0x01` lock, `0x02` unlock, `0x03` front trunk,
   `0x04` panic, `0x05` pre-condition). If a bench script replays a static counter,
   the BCM drops it after the first cycle. If the counter jumps outside the valid
   window (commonly +1 to +256), the module requires consecutive resync frames
   before accepting commands again.

## What this script does

- Runs a configurable cycle count (default: 500 lock/unlock cycles).
- Uses a state machine instead of blocking waits so CANoe stays responsive.
- Increments a 32-bit rolling counter on every simulated RF command frame.
- Supports both single-press driver unlock and double-press all-door unlock inside the 3-second window.
- Models the BCM play-protection counter and automatically inserts cooldown delays so the run finishes cleanly.
- Includes an optional stress flag (`kTestPlayProtection = 1`) if you want to test lockout behavior intentionally.
- Verifies actual lock status feedback after the actuator drive/brake settle window and flags open-circuit/unavailable (`0x3`) states separately from timeouts.
- Optionally checks optical acknowledgement flash counts (lock: 2 short flashes; unlock: 1 pulse).
- Logs cycle-by-cycle results to the CANoe Write window and exports a CSV summary (`keyfob_500_cycle_results.csv`).

## Preconditions before starting

1. Connect the BCM on a 12 V bench setup (nominal 9 V to 16 V) with valid CAN termination.
2. Keep ignition OFF (terminal 15 off), vehicle in Park, and all doors/closures reported closed.
3. Load your own DBC into CANoe and replace the generic message, signal, and enum placeholders at the top of `keyfob_500_cycle.can`.
4. Confirm the simulated key fob ID is already paired in your test setup if you are injecting raw RF-equivalent frames rather than using a gateway/bench interface.

## Bench controls

- `s` : Start the 500-cycle run
- `p` : Pause or resume the current run
- `x` : Abort the run and print the summary
- `r` : Reset counters and return to idle (when stopped)

## How to verify a clean run

- Pass count equals target cycles (500/500) with zero feedback timeouts.
- Zero `UNAVAILABLE (0x3)` door lock status reports (which point to open-circuit wiring or a dropped actuator feed on the bench).
- Rolling counter increments monotonically with zero skipped or stalled commands.
- CSV output (`keyfob_500_cycle_results.csv`) shows consistent lock/unlock response latencies across all 500 cycles.

## Adapting to your DBC

All placeholders are grouped at the top of `keyfob_500_cycle.can` and inside `sendKeyFobCommand` and the `on message *` handler. Replace:

- `kIdKeyFobCmd` and payload encoding in `sendKeyFobCommand`
- `kIdDoorLockStatus` and `this.byte(0)` lock state decoding
- `kIdAckFlash` and `this.byte(0)` flash edge check (optional)

Keep the timing constants tuned to your spec sheet:

- `kMotorSettleMs` (drive + brake + margin)
- `kDoublePressGapMs` (must stay under the double-press window, typically 3000 ms)
- `kPlayProtThreshold` and `kPlayProtDecMs` (idle decrement period, typically 5000 ms)
- `kFeedbackTimeoutMs` (maximum wait for lock-state feedback)

# automotive-bcm-test-automation

Personal notes, templates, and small scripts for Body Control Module (BCM) testing,
UDS diagnostics, and bench checks. All signal names, IDs, and message examples here
are generic placeholders.

## Folders

- 01-test-automation-helpers/: small Python and CAPL-style test runners
- 02-uds-dtc-checklists/: DTC maturation, dematuration, and RoutineControl steps
- 03-ears-coverage-and-truth-tables/: requirement mapping notes and timing edge cases
- 04-portable-car-utilities/: 12V bench logging and DIY vehicle scripts

## Added so far

- 01-test-automation-helpers/auto-relock-timer/: BCM auto re-lock timer test matrix, Python timing validator (`auto_relock_timer_check.py`), and computed `RESULTS.md`
- 01-test-automation-helpers/can-checksum-check/: CAN `0x103` -> `0x203` application-level 8-bit checksum validation guide (CRC vs checksum notes), Python validator (`can_checksum_check.py`), and computed `RESULTS.md`
- 01-test-automation-helpers/canoe-restbus-automation/: class-based Python CANoe COM Restbus runner (`canoe_restbus_runner.py`) with `--mode live` (Windows) and `--mode mock` (macOS/Linux), CSV analyzer (`analyze_results.py`), and sample `RESULTS.md`
- 01-test-automation-helpers/capl-timers-and-sequencing/: sanitized CAPL timers and sequential `MSG_A` -> `MSG_B` transmission script (`sequential_tx_demo.can`), Python sequence verifier (`sequential_tx_check.py`), and computed `RESULTS.md`
- 01-test-automation-helpers/keyfob-500-cycle/: CAPL 500-cycle key fob lock/unlock script, play-protection and rolling-counter notes, Python CSV analyzer (`analyze_results.py`), and sample `RESULTS.md`
- 02-uds-dtc-checklists/dtc-maturation-dematuration/: counter-based DTC maturation/dematuration checklist, ISO 14229-1 status byte simulator (`dtc_debounce_check.py`), and computed `RESULTS.md`
- 02-uds-dtc-checklists/routine-control-31/: UDS RoutineControl (`0x31`) precondition and NRC checklist, Python response validator (`routine_control_check.py`), and computed `RESULTS.md`
- 03-ears-coverage-and-truth-tables/wakeup-fallback-race-condition/: EARS spec and parallel wake-up fallback race-condition truth table, Python evaluator (`evaluate_wakeup_truth_table.py`), and computed `RESULTS.md`
- 04-portable-car-utilities/portable-12v-can-bench-logger.md: quick bench checklist for wake/sleep timing and cyclic frame checks
- 04-portable-car-utilities/can_timeout_watch.py: parses frame timestamps and flags cyclic gaps in a CSV
- 04-portable-car-utilities/relay-feedback-bench-check/: 12V relay feedback wiring guide, fault classifier (`relay_feedback_check.py`), and computed `RESULTS.md`
- 04-portable-car-utilities/scpi-psu-automation/: SCPI programmable power supply automation guide, Python runner with voltage/current guards and mock mode (`scpi_psu_runner.py`), and computed `RESULTS.md`

## How I usually structure checks

- Check the hardware path first (feedback pin, sense input, relay state) before writing automated assertions.
- Rewrite vague requirements into clear trigger and state rules before scripting.
- Keep test notes simple: precondition, action, expected result.

Vikash Lekkala
https://github.com/Vikash47

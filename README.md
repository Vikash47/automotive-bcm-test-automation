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

- 01-test-automation-helpers/canoe-restbus-automation/: class-based Python CANoe COM Restbus runner (`canoe_restbus_runner.py`) with `--mode live` (Windows) and `--mode mock` (macOS/Linux), CSV analyzer (`analyze_results.py`), and sample `RESULTS.md`
- 01-test-automation-helpers/keyfob-500-cycle/: CAPL 500-cycle key fob lock/unlock script, play-protection and rolling-counter notes, Python CSV analyzer (`analyze_results.py`), and sample `RESULTS.md`
- 04-portable-car-utilities/portable-12v-can-bench-logger.md: quick bench checklist for wake/sleep timing and cyclic frame checks
- 04-portable-car-utilities/can_timeout_watch.py: parses frame timestamps and flags cyclic gaps in a CSV

## How I usually structure checks

- Check the hardware path first (feedback pin, sense input, relay state) before writing automated assertions.
- Rewrite vague requirements into clear trigger and state rules before scripting.
- Keep test notes simple: precondition, action, expected result.

Vikash Lekkala
https://github.com/Vikash47

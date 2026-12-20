# Automotive BCM Test Automation

A public portfolio of sanitized, systems-first automotive Body Control Module (BCM)
test automation frameworks, diagnostic checklists, requirements-coverage guides,
and portable 12V bench utilities.

> All examples use generic automotive placeholders (e.g., `REQ-BCM-001`,
> `MSG_HMI_Status`, `DTC_EXAMPLE_COMM`) with no proprietary or employer-specific data.

## Repository Structure

| Folder | Focus Area |
| :--- | :--- |
| `01-test-automation-helpers/` | Reusable Python and CAPL-style test-step runners |
| `02-uds-dtc-checklists/` | DTC maturation/dematuration, RoutineControl, and precondition templates |
| `03-ears-coverage-and-truth-tables/` | EARS requirements-to-test-case gap analysis and race-condition logic |
| `04-portable-car-utilities/` | Portable 12V CAN/OBD-II bench loggers and DIY vehicle utility guides |

## Current Contents
- **Portable 12V CAN / OBD-II Bench Logger** (`04-portable-car-utilities/portable-12v-can-bench-logger.md`): Bench checklist and safety notes for quick wake/sleep timing and cyclic-frame spot-checks.
- **CAN Timeout Checker** (`04-portable-car-utilities/can_timeout_watch.py`): Lightweight Python script that flags inter-frame timing gaps against expected cyclic periods and exports a CSV report.

## Approach
1. **Systems understanding first:** Verify hardware feedback paths, terminal states (`T15`), and fallback timers before scripting checks.
2. **Testable requirements:** Translate functional rules into EARS patterns (`WHEN`, `WHILE`, `IF`) to eliminate ambiguity early.
3. **Repeatable automation:** Structure test procedures as explicit Precondition -> Procedure -> Acceptance Criteria tables paired with minimal helper scripts.

## Author
Vikash Lekkala — [GitHub](https://github.com/Vikash47)

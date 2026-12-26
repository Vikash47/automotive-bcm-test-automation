# 12V Relay Feedback Bench Results

Total cases: 6 | Passed: 6 | Failed: 0

| Case | Cmd | Sense (V) | Current (A) | Expected | Computed | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | OFF | 0.1 | 0.00 | OK_OFF | OK_OFF | PASS |
| TC-02 | ON | 12.2 | 3.10 | OK_ON | OK_ON | PASS |
| TC-03 | ON | 12.1 | 0.02 | OPEN_LOAD_OR_BLOWN_FUSE | OPEN_LOAD_OR_BLOWN_FUSE | PASS |
| TC-04 | ON | 0.2 | 0.00 | RELAY_NOT_ENERGIZED | RELAY_NOT_ENERGIZED | PASS |
| TC-05 | OFF | 12.3 | 3.05 | STUCK_ON_RELAY | STUCK_ON_RELAY | PASS |
| TC-06 | ON | 0.0 | 3.08 | SENSE_LINE_FAULT | SENSE_LINE_FAULT | PASS |

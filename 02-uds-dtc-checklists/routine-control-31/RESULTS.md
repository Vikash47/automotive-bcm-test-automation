# RoutineControl (0x31) Computed Test Results

Total cases: 7 | Passed: 7 | Failed: 0 | Negative responses checked: 3

| Case | Check | Request | Expected | Actual | Latency (ms) | Status | Note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | Default session reject | `31 01 03 00 01` | `7F 31 7E` | `7F 31 7E` | 12.4 | PASS | OK |
| TC-02 | Nominal start | `31 01 03 00 01` | `71 01 03 00` | `71 01 03 00` | 18.2 | PASS | OK |
| TC-03 | Parameter clamp | `31 01 03 00 05` | `71 01 03 00` | `71 01 03 00` | 19.0 | PASS | OK |
| TC-04 | Nominal stop | `31 02 03 00` | `71 02 03 00` | `71 02 03 00` | 14.8 | PASS | OK |
| TC-05 | Speed precondition fail | `31 01 03 00 01` | `7F 31 22` | `7F 31 22` | 11.6 | PASS | OK |
| TC-06 | Session exit auto-stop | `10 01` | `50 01` | `50 01 00 32 01 F4` | 9.5 | PASS | OK |
| TC-07 | Invalid sub-function | `31 04 03 00` | `7F 31 12` | `7F 31 12` | 10.1 | PASS | OK |

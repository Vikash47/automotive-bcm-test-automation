# Wake-Up Fallback Truth Table Results

Total cases: 9 | Passed: 9 | Failed: 0

| Case | Peer Standby | Elapsed (s) | Expected | Computed | Status | Note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | `0x1` | 35.0 | ACTIVE | ACTIVE | PASS | T15 ON blocks release |
| TC-02 | `0x1` | 35.0 | ACTIVE | ACTIVE | PASS | Power state active blocks release |
| TC-03 | `0x1` | 35.0 | ACTIVE | ACTIVE | PASS | Charging blocks release |
| TC-04 | `0x1` | 35.0 | ACTIVE | ACTIVE | PASS | Preconditioning blocks release |
| TC-05 | `0x1` | 35.0 | ACTIVE | ACTIVE | PASS | 12V top-up blocks release |
| TC-06 | `0x0` | 12.0 | ACTIVE | ACTIVE | PASS | Waiting on standby or timer |
| TC-07 | `0x1` | 4.2 | RELEASED | RELEASED | PASS | Released early on peer standby |
| TC-08 | `0x0` | 30.2 | RELEASED | RELEASED | PASS | Released on 30 s fallback |
| TC-09 | `Invalid` | 30.3 | RELEASED | RELEASED | PASS | Missing peer signal fallback |

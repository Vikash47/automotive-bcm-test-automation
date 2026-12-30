# SCPI Power Supply Automation Results

Mode: mock | Total steps: 4 | Passed: 4 | Failed: 0

| Case | Set (V) | Limit (A) | Output | Meas (V) | Meas (A) | Status | Note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 Nominal 12V wake | 12.6 | 5.0 | ON | 12.60 | 0.85 | PASS | Mock SCPI: VOLT 12.60; CURR 5.00; OUTP ON |
| TC-02 Low-voltage warning | 9.0 | 5.0 | ON | 9.00 | 0.85 | PASS | Mock SCPI: VOLT 9.00; CURR 5.00; OUTP ON |
| TC-03 Overvoltage guard reject | 18.5 | 5.0 | BLOCKED | - | - | PASS | Rejected voltage 18.5 V (limit 0.0 to 16.0 V). |
| TC-04 Safe shutdown | 0.0 | 0.5 | OFF | 0.00 | 0.00 | PASS | Mock SCPI: VOLT 0.00; CURR 0.50; OUTP OFF |

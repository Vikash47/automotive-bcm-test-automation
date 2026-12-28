# CAN Payload Checksum Validation Results

Total cases: 4 | Assertions matched: 4 | Mismatched: 0

| Case | ID | Payload | Checksum Check | Expected | Result | Detail |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 Valid 8-byte payload | `0x203` | `10 20 05 01 00 02 04 3C` | PASS | PASS | PASS | Valid checksum: expected 0x3C, got 0x3C. |
| TC-02 Corrupted checksum byte | `0x203` | `10 20 05 01 00 02 04 3D` | FAIL | FAIL | PASS | Checksum mismatch: expected 0x3C, got 0x3D. |
| TC-03 Overflow wrap (mod 256) | `0x203` | `FF 02 00 00 00 00 00 01` | PASS | PASS | PASS | Valid checksum: expected 0x01, got 0x01. |
| TC-04 Short frame (< 2 bytes) | `0x203` | `10` | FAIL | FAIL | PASS | Payload too short (need at least 1 data byte and 1 checksum byte). |

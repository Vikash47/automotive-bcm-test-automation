# CAPL Sequential Transmission Results

Total cycles: 13 | MSG_A (0x110): 10 | MSG_B (0x120): 3 | Switch on cycle 11: PASS

| Cycle | Time (ms) | Arb ID | Byte 0 | Expected Frame |
| :--- | :--- | :--- | :--- | :--- |
| 1 | 1000 | `0x110` | `0x01` | MSG_A |
| 2 | 2000 | `0x110` | `0x02` | MSG_A |
| 3 | 3000 | `0x110` | `0x03` | MSG_A |
| 4 | 4000 | `0x110` | `0x04` | MSG_A |
| 5 | 5000 | `0x110` | `0x05` | MSG_A |
| 6 | 6000 | `0x110` | `0x06` | MSG_A |
| 7 | 7000 | `0x110` | `0x07` | MSG_A |
| 8 | 8000 | `0x110` | `0x08` | MSG_A |
| 9 | 9000 | `0x110` | `0x09` | MSG_A |
| 10 | 10000 | `0x110` | `0x0A` | MSG_A |
| 11 | 11000 | `0x120` | `0x0B` | MSG_B |
| 12 | 12000 | `0x120` | `0x0C` | MSG_B |
| 13 | 13000 | `0x120` | `0x0D` | MSG_B |

# Test Results Summary

Source: sanitized live Windows CANoe bench run (attached mode, 3 ON/OFF cycles)

| Metric | Value |
| --- | --- |
| Total steps | 6 |
| Passed | 3 |
| Failed | 3 |
| Pass rate | 50.0% |
| Avg readback latency | 2159.57 ms |
| Max readback latency | 2217.94 ms |

## Live bench observations

- Attached to a running CANoe session via `win32com.client.Dispatch("CANoe.Application")` without triggering `User interface is busy` on `Open()` or `Quit()`.
- Read a live Body CAN status signal alongside the toggled system variable on every step.
- Steps targeting `1` failed because the system variable read back `0` immediately (`0 ms`), at `200 ms`, and at `1200 ms` while the supply feed variable stayed `1`. This indicates the variable is overwritten or constrained by Restbus or node logic during active measurement.

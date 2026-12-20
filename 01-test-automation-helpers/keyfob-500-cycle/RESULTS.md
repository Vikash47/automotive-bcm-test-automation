# Key Fob 500-Cycle Test Results

Source: `sample_results.csv` (Synthetic 500-cycle sample data to show report format)

## Summary

| Metric | Value |
| :--- | :--- |
| Total cycles | 500 |
| Passed | 500 |
| Failed | 0 |
| Pass rate | 100.00% |
| Feedback timeouts | 0 |
| Unavailable (0x3) faults | 0 |
| Rolling counter non-monotonic steps | 0 |

## Response latency (ms)

| Action | Min | Avg | P95 | Max |
| :--- | :--- | :--- | :--- | :--- |
| Lock | 290 | 344.0 | 381 | 403 |
| Unlock | 310 | 368.7 | 412 | 457 |

## How to regenerate

Run: `python3 analyze_results.py <your_canoe_export.csv>`

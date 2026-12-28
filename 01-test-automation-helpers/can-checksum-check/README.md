# CAN Application-Level Checksum Validation

Lightweight Python check and test matrix for validating a request/response CAN exchange (`0x103` -> `0x203`) and verifying an 8-bit application-level payload checksum. Includes a mock mode so you can run and verify the logic on macOS or Linux before plugging into a live bus via `python-can`.

## Problem

When validating cyclic or request/response ECU frames, teams often assume a frame passed integrity checks simply because the CAN controller accepted it without error frames. That only proves the physical CAN frame CRC was valid, not that the application payload bytes inside the message are internally consistent.

## Technical Distinction: CAN Frame CRC vs Payload Checksum

- Physical CAN CRC is handled automatically by the CAN controller hardware (15-bit CRC on Classical CAN; 17-bit or 21-bit CRC on CAN FD depending on payload length). Libraries like `python-can` do not expose raw frame CRC fields.
- Application-level checksum lives inside the data bytes (for example, the last byte carrying an 8-bit sum modulo 256 of the preceding bytes) to catch stale buffers, torn updates, or serialization bugs at the software layer.

## Simplified Solution

Send a generic request frame (`0x103`), capture the matching response frame (`0x203`), compute the expected 8-bit additive checksum over bytes `0..N-2`, and compare against the last byte `N-1`. Run `can_checksum_check.py` to produce a pass/fail table and write `RESULTS.md`.

## Preconditions

- Nominal 12 V supply on the bench ECU (or mock mode enabled for offline logic checks)
- CAN interface configured at target bitrate (for example, 500 kbps) with proper 120-ohm bus termination
- Request ID `0x103` and response ID `0x203` mapped to a non-safety bench channel

## Test Procedure and Acceptance Criteria

| Case | Response Frame (`0x203`) | Checksum Rule | Expected Result |
| :--- | :--- | :--- | :--- |
| TC-01 Valid 8-byte payload | `[0x10, 0x20, 0x05, 0x01, 0x00, 0x02, 0x04, 0x3C]` | `sum(bytes[:-1]) & 0xFF == 0x3C` | PASS |
| TC-02 Corrupted checksum byte | `[0x10, 0x20, 0x05, 0x01, 0x00, 0x02, 0x04, 0x3D]` | `sum(bytes[:-1]) & 0xFF != 0x3D` | FAIL (checksum mismatch) |
| TC-03 Overflow wrap (mod 256) | `[0xFF, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0x01]` | `(0xFF + 0x02) & 0xFF == 0x01` | PASS |
| TC-04 Short frame (< 2 bytes) | `[0x10]` | Cannot separate data and checksum | FAIL (payload too short) |

## Systems-Level Verification Notes

- Check whether your program uses simple 8-bit sum, two's complement, or CRC-8 (SAE J1850 / AUTOSAR E2E Profile 1/2/5) before reusing the helper on a production ECU.
- Pair checksum checks with alive-counter/rolling-counter continuity checks when testing real controllers so a frozen frame with a valid checksum is still caught.
- When integrating into Robot Framework, expose `validate_payload_checksum` as a single keyword returning `(passed, detail)` so bus setup and reporting stay decoupled.

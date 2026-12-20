# Portable 12V CAN / OBD-II Bench Logger

A lightweight setup for logging vehicle bus traffic, verifying wake/sleep timing,
and running quick diagnostic spot-checks on a portable 12V bench or in-vehicle.

## Problem
Running full HIL rigs for quick functional checks slows down daily debugging
(e.g., confirming ignition-off sleep delay, cyclic frame presence, or DTC clearing).

## Simplified Solution
Pair a USB-to-CAN adapter and regulated 12V bench supply (or OBD-II breakout cable)
with a single Python logger that timestamps frames, flags dropped cyclic IDs,
and exports a clean CSV report.

## Bench Checklist (Precondition -> Procedure -> Acceptance Criteria)

| Step | Action | Expected Result |
| :--- | :--- | :--- |
| 1 | Verify 12V supply current limit (e.g., 2A) and 120-ohm bus termination | Clean CAN-H/CAN-L resistance (~60 ohm with two ends) |
| 2 | Connect USB-CAN interface at target bitrate (e.g., 500 kbps) | Adapter opens with zero error frames |
| 3 | Power terminal `T15 ON` and start frame logger | Target cyclic IDs appear at nominal period |
| 4 | Stop a simulated peer message or toggle input | Timeout/missing-frame flag logged with timestamp |
| 5 | Switch `T15 OFF` and monitor bus activity | Bus enters sleep within configured fallback timer |
| 6 | Export CSV summary for ticket or test report | Zero unhandled errors; delta times match spec |

## Safety Notes
- Always fuse the 12V feed when tapping a vehicle OBD-II or accessory circuit.
- Never transmit unverified raw frames onto a live vehicle safety bus.

# 12V Relay Feedback and Load-State Bench Check

Portable wiring guide and Python evaluator for verifying whether a switched 12V accessory or auxiliary lamp relay actually energized, instead of assuming output state from a control pin or CAN command alone.

## Problem

A common mistake in both DIY vehicle wiring and body controller harnesses is feeding a physical switch and 5-pin relay from a constant or ignition-switched output pin with zero feedback line returning to the controller. When the switch toggles downstream, the controller has no way to detect coil failure, blown fuse, open bulb, or stuck relay contacts. Cluster indicators and automated bench scripts end up trusting a command bit instead of the real load voltage.

## Simplified Solution

Use one of two closed-loop topologies on your bench or portable vehicle kit, then run `relay_feedback_check.py` against logged command, sense voltage, and load current readings to flag open loads, stuck relays, and blind-output setups in a computed `RESULTS.md` table.

Option A (controller-driven relay, preferred):
`Switch (low-current input) -> Controller Input -> Logic Check -> Controller Output (PIN_DRV_OUT) -> Relay Coil -> Load`

Option B (sense-pin feedback on downstream switch):
`Power Output -> Switch -> Relay Coil -> Load`, with a fused/divider tap from relay terminal 87 back to `PIN_SENSE_IN`

## Preconditions

- Regulated 12V bench supply with current limit set for target load (for example, 5A for single auxiliary lamp test)
- In-line fuse rated slightly above nominal load current on the relay feed (terminal 30)
- Sense tap protected with appropriate voltage divider and clamping diode before entering any 5V or 3.3V microcontroller ADC pin
- Relay coil flyback diode or suppression resistor verified across terminals 85 and 86

## Test Procedure and Acceptance Criteria

| Case | Command | Sense Voltage (V) | Load Current (A) | Expected Diagnosis |
| :--- | :--- | :--- | :--- | :--- |
| TC-01 Nominal OFF | OFF | 0.1 | 0.00 | OK_OFF |
| TC-02 Nominal ON | ON | 12.2 | 3.10 | OK_ON |
| TC-03 Blown fuse or open load | ON | 12.1 | 0.02 | OPEN_LOAD_OR_BLOWN_FUSE |
| TC-04 Relay coil failed open | ON | 0.2 | 0.00 | RELAY_NOT_ENERGIZED |
| TC-05 Welded relay contact | OFF | 12.3 | 3.05 | STUCK_ON_RELAY |
| TC-06 Grounded sense wire | ON | 0.0 | 3.08 | SENSE_LINE_FAULT |

## Systems-Level Verification Notes

- Check both voltage at terminal 87 and measured load current when diagnosing lighting circuits. Voltage alone can read 12V on an open-circuit lamp socket while zero current flows.
- Keep sense thresholds buffered with hysteresis (for example, ON > 9.0 V, OFF < 2.0 V) so low-voltage cranking dips or wiring drop do not flicker the reported status.
- Avoid transmitting raw unverified frames on a live vehicle bus when testing downstream relays; isolate the bench harness or verify power via a dedicated fuse tap.
- If a vehicle market variant eliminates a legacy interlock (for example, daytime running lamp cutout when fog lamps engage), verify the simplified rule against your target region regulation before removing the relay inhibit wire.

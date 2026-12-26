# EARS Spec and Race-Condition Truth Table: Auxiliary Wake-Up Feed Release

Reusable requirements-to-test-case template for validating a BCM wake-up feed release when multiple vehicle power preconditions clear in parallel with a peer ECU standby handshake and a fallback timeout.

## Problem

Wake-up release bugs show up when two shutdown paths race each other. For example, a BCM waits for a peer controller to report Standby (`0x1`) while five independent keep-awake requests clear at slightly different times. If the requirement is written in loose prose, test cases miss the case where the peer signal gets stuck or arrives after the fallback timer expires, leaving an auxiliary feed latched ON and draining the 12V battery.

## Simplified Solution

Rewrite the rule in EARS syntax so every trigger and timer boundary is unambiguous, map the 5 preconditions plus peer standby and fallback timer into a small truth table, and run `evaluate_wakeup_truth_table.py` to check each scenario and generate `RESULTS.md`.

## EARS Requirement Formulation

- Nominal release (`REQ-BCM-NM-010`):
  WHILE `SIG_AUX_WAKE_FEED == ACTIVE`, WHEN all five keep-awake criteria are inactive AND (`SIG_PEER_STANDBY == 0x1` OR `T_FALLBACK >= 30.0 s`), THEN the BCM shall set `SIG_AUX_WAKE_FEED = RELEASED`.
- Re-assertion during countdown (`REQ-BCM-NM-011`):
  WHILE `T_FALLBACK` is running, WHEN any of the five keep-awake criteria becomes active again, THEN the BCM shall cancel and reset `T_FALLBACK` and maintain `SIG_AUX_WAKE_FEED = ACTIVE`.
- Unwanted behavior / missing peer signal (`REQ-BCM-NM-012`):
  IF `SIG_PEER_STANDBY` is missing, invalid, or never reaches `0x1` while all five keep-awake criteria are inactive, THEN the BCM shall still release `SIG_AUX_WAKE_FEED` once `T_FALLBACK` reaches 30.0 s.

## Preconditions

- Battery voltage stable in nominal range (12.0 V to 14.5 V)
- Bus active with all five keep-awake signals simulated cleanly
- `SIG_AUX_WAKE_FEED` initially `ACTIVE`
- Fallback timer calibration configured to 30.0 s (tolerance +/- 0.5 s)

## Truth Table and Test Cases

| Case | T15 | Power State | Charging | Precon | Top-Up | Peer Standby | Elapsed (s) | Expected Feed | Note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | 1 | Active | 0 | 0 | 0 | 0x1 | 35.0 | ACTIVE | T15 still ON blocks release |
| TC-02 | 0 | Active | 0 | 0 | 0 | 0x1 | 35.0 | ACTIVE | Power state active blocks release |
| TC-03 | 0 | Off | 1 | 0 | 0 | 0x1 | 35.0 | ACTIVE | Charging active blocks release |
| TC-04 | 0 | Off | 0 | 1 | 0 | 0x1 | 35.0 | ACTIVE | Preconditioning active blocks release |
| TC-05 | 0 | Off | 0 | 0 | 1 | 0x1 | 35.0 | ACTIVE | 12V top-up active blocks release |
| TC-06 | 0 | Off | 0 | 0 | 0 | 0x0 | 12.0 | ACTIVE | Timer running, standby not yet 0x1 |
| TC-07 | 0 | Off | 0 | 0 | 0 | 0x1 | 4.2 | RELEASED | Early release via peer standby |
| TC-08 | 0 | Off | 0 | 0 | 0 | 0x0 | 30.2 | RELEASED | Fallback timer forces release |
| TC-09 | 0 | Off | 0 | 0 | 0 | Invalid | 30.3 | RELEASED | Missing peer signal cannot deadlock feed |

## Systems-Level Verification Notes

- Test both physical wake-line voltage and CAN bus status where applicable. A bus frame indicating sleep request does not confirm the hardwired wake-up output actually dropped below threshold.
- Keep `T_FALLBACK` anchored to the moment the last of the five keep-awake criteria goes inactive, not the earlier moment `T15` turns OFF. If charging or preconditioning finishes after `T15 OFF`, starting the timer early will drop the feed while a subsystem still needs it.
- Verify timer reset behavior when a keep-awake signal toggles back ON at 29.0 s and clears again. The countdown must restart cleanly from 0 s rather than expiring 1.0 s later.

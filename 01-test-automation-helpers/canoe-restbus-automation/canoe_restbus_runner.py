"""Generic Python automation runner for Vector CANoe Restbus simulations.

Uses win32com.client on Windows (--mode live) to open a CANoe configuration,
toggle a system variable, read back a CAN signal, and log repeatable test
results to CSV. Includes a built-in --mode mock backend so the test logic
and CSV output can be verified on macOS or Linux before running on a bench.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import time
from typing import Protocol


@dataclass
class StepResult:
    step: int
    timestamp_utc: str
    sysvar_target: int
    sysvar_readback: int
    signal_readback: int
    latency_ms: float
    status: str


class CANoeBackend(Protocol):
    def open(self, cfg_path: str) -> None: ...
    def start_measurement(self) -> None: ...
    def set_sysvar(self, namespace: str, variable: str, value: int) -> None: ...
    def get_sysvar(self, namespace: str, variable: str) -> int: ...
    def get_signal(self, bus: str, channel: int, message: str, signal: str) -> int: ...
    def stop_and_quit(self) -> None: ...


class LiveCANoeBackend:
    """Windows COM backend for Vector CANoe using win32com.client."""

    def __init__(self) -> None:
        try:
            import win32com.client  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "win32com.client is required for --mode live on Windows. "
                "Install it with: py -m pip install pywin32"
            ) from exc

        self._app = win32com.client.DispatchEx("CANoe.Application")

    def open(self, cfg_path: str) -> None:
        self._app.Open(cfg_path)
        time.sleep(3.0)

    def start_measurement(self) -> None:
        self._app.Measurement.Start()
        deadline = time.time() + 10.0
        while not self._app.Measurement.Running and time.time() < deadline:
            time.sleep(0.25)
        if not self._app.Measurement.Running:
            raise RuntimeError("CANoe measurement did not enter Running state within 10s.")

    def set_sysvar(self, namespace: str, variable: str, value: int) -> None:
        sys_var = self._app.System.Namespaces(namespace).Variables(variable)
        sys_var.Value = value

    def get_sysvar(self, namespace: str, variable: str) -> int:
        sys_var = self._app.System.Namespaces(namespace).Variables(variable)
        return int(sys_var.Value)

    def get_signal(self, bus: str, channel: int, message: str, signal: str) -> int:
        sig = self._app.GetBus(bus).GetSignal(channel, message, signal)
        return int(sig.Value)

    def stop_and_quit(self) -> None:
        if self._app.Measurement.Running:
            self._app.Measurement.Stop()
            time.sleep(1.5)
        self._app.Quit()


class MockCANoeBackend:
    """Cross-platform dry-run backend for verifying test steps without CANoe."""

    def __init__(self) -> None:
        self._sysvars: dict[tuple[str, str], int] = {}
        self._running = False

    def open(self, cfg_path: str) -> None:
        print(f"[mock] Opened configuration: {cfg_path}")

    def start_measurement(self) -> None:
        self._running = True
        print("[mock] Measurement started (Simulated Bus)")

    def set_sysvar(self, namespace: str, variable: str, value: int) -> None:
        if not self._running:
            raise RuntimeError("Measurement is not running.")
        self._sysvars[(namespace, variable)] = value

    def get_sysvar(self, namespace: str, variable: str) -> int:
        return self._sysvars.get((namespace, variable), 0)

    def get_signal(self, bus: str, channel: int, message: str, signal: str) -> int:
        # Mirror the generic Restbus bridge rule for dry-run verification.
        if self._sysvars:
            return next(reversed(self._sysvars.values()))
        return 0

    def stop_and_quit(self) -> None:
        if self._running:
            self._running = False
            print("[mock] Measurement stopped")
        print("[mock] CANoe session closed")


def run_sequence(
    backend: CANoeBackend,
    cfg_path: str,
    namespace: str,
    variable: str,
    bus: str,
    channel: int,
    message: str,
    signal: str,
    cycles: int,
    settle_sec: float,
) -> list[StepResult]:
    results: list[StepResult] = []
    step_num = 0

    try:
        backend.open(cfg_path)
        backend.start_measurement()

        for _ in range(cycles):
            for target in (1, 0):
                step_num += 1
                t0 = time.perf_counter()
                backend.set_sysvar(namespace, variable, target)
                if settle_sec > 0:
                    time.sleep(settle_sec)

                sysvar_val = backend.get_sysvar(namespace, variable)
                signal_val = backend.get_signal(bus, channel, message, signal)
                latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                status = "PASS" if (sysvar_val == target and signal_val == target) else "FAIL"

                row = StepResult(
                    step=step_num,
                    timestamp_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    sysvar_target=target,
                    sysvar_readback=sysvar_val,
                    signal_readback=signal_val,
                    latency_ms=latency_ms,
                    status=status,
                )
                results.append(row)
                print(
                    f"step={row.step} target={target} "
                    f"{namespace}::{variable}={sysvar_val} "
                    f"{message}.{signal}={signal_val} "
                    f"latency_ms={latency_ms} status={status}"
                )
    finally:
        backend.stop_and_quit()

    return results


def write_csv(results: list[StepResult], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "step",
            "timestamp_utc",
            "sysvar_target",
            "sysvar_readback",
            "signal_readback",
            "latency_ms",
            "status",
        ])
        for row in results:
            writer.writerow([
                row.step,
                row.timestamp_utc,
                row.sysvar_target,
                row.sysvar_readback,
                row.signal_readback,
                row.latency_ms,
                row.status,
            ])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automate a generic CANoe Restbus simulation toggle test via COM or mock mode."
    )
    parser.add_argument(
        "--mode",
        choices=("live", "mock"),
        default="mock",
        help="Use 'live' on Windows with Vector CANoe, or 'mock' for dry-run verification.",
    )
    parser.add_argument(
        "--cfg",
        default=r"C:\CANoe\GenericRestbusDemo.cfg",
        help="Path to the CANoe .cfg file (used directly in live mode).",
    )
    parser.add_argument("--namespace", default="BCM_Sim", help="System variable namespace.")
    parser.add_argument("--sysvar", default="FeatureEnable", help="System variable name.")
    parser.add_argument("--bus", default="CAN", help="Bus type name in CANoe.")
    parser.add_argument("--channel", type=int, default=1, help="Bus channel number.")
    parser.add_argument("--message", default="BCM_Status_Frame", help="DBC message name.")
    parser.add_argument("--signal", default="BCM_State_Flag", help="DBC signal name.")
    parser.add_argument("--cycles", type=int, default=3, help="Number of ON/OFF toggle cycles.")
    parser.add_argument(
        "--settle",
        type=float,
        default=0.05,
        help="Wait time in seconds after writing the system variable before reading the signal.",
    )
    parser.add_argument(
        "--out",
        default="sample_results.csv",
        help="Output CSV path for recorded step results.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    backend: CANoeBackend = LiveCANoeBackend() if args.mode == "live" else MockCANoeBackend()
    results = run_sequence(
        backend=backend,
        cfg_path=args.cfg,
        namespace=args.namespace,
        variable=args.sysvar,
        bus=args.bus,
        channel=args.channel,
        message=args.message,
        signal=args.signal,
        cycles=args.cycles,
        settle_sec=args.settle,
    )
    output_path = Path(args.out)
    write_csv(results, output_path)
    passed = sum(1 for r in results if r.status == "PASS")
    print(f"Saved {len(results)} steps to {output_path} ({passed}/{len(results)} PASS)")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

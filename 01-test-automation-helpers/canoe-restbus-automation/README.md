# canoe-restbus-automation

Generic Python runner for automating a Vector CANoe Restbus simulation over Windows COM (`win32com.client`), plus a dry-run `--mode mock` backend so you can test the script flow and CSV reporting on macOS or Linux before moving to a Windows bench.

All namespaces, messages, and signals here are generic placeholders.

## Files

- `canoe_restbus_runner.py`: class-based runner with `LiveCANoeBackend` (Windows COM, including `--attach`) and `MockCANoeBackend` (dry run)
- `analyze_results.py`: reads the generated CSV and writes `RESULTS.md`
- `sample_results.csv`: output from running `--mode mock`
- `RESULTS.md`: sanitized summary from live Windows bench testing

## Dry-run verification (macOS / Linux / Windows)

```bash
python3 canoe_restbus_runner.py --mode mock --cycles 3 --out sample_results.csv
python3 analyze_results.py sample_results.csv RESULTS.md
```

## Live Windows setup (Vector CANoe bench)

`win32com.client` is Windows-only and cannot be installed on macOS.

1. Open Command Prompt (`cmd`) on the Windows machine where Vector CANoe is installed:
   ```cmd
   py --version
   py -m pip install pywin32
   ```
2. Open your `.cfg` in CANoe (Simulated Bus mode works for smoke tests) and confirm:
   - System variable exists under `Environment > System Variables` (default placeholder: `BCM_Sim::FeatureEnable`, integer `0`/`1`).
   - A `.dbc` assigned to your target channel defines the message and signal (default placeholder: `BCM_Status_Frame` / `BCM_State_Flag`).
   - A CAPL node, IG block, or symbol mapping updates the signal when the system variable changes. Example CAPL bridge:
     ```c
     on sysvar BCM_Sim::FeatureEnable
     {
       $BCM_Status_Frame::BCM_State_Flag = @sysvar::BCM_Sim::FeatureEnable;
     }
     ```
3. To attach to an already-open, running CANoe session (avoids `User interface is busy` on `Open()` / `Quit()`), press `F9` in CANoe and run:
   ```cmd
   py canoe_restbus_runner.py --mode live --attach --check sysvar --channel 2 --namespace BCM_Sim --sysvar FeatureEnable --message BCM_Status_Frame --signal BCM_State_Flag --settle 2.0 --out C:\temp\live_results.csv
   py analyze_results.py C:\temp\live_results.csv RESULTS.md
   ```
4. To launch and close CANoe automatically instead, omit `--attach` and pass `--cfg "C:\path\to\your.cfg"`.

## Common Windows COM issues

- Invalid class string (`-2147221005`): CANoe COM server is not registered. Launch CANoe once as Administrator or check Vector COM registration.
- `User interface is busy` on `Open()`, `Start()`, or `Quit()`: close open dialogs or editors in CANoe, or pass `--attach` after starting measurement manually.
- `GetSignal` error: confirm the bus name, 1-based channel index, message name, and signal name match the active `.dbc` on that channel.
- System variable resets immediately after write: check whether Restbus node logic or a panel binding overwrites the variable during active measurement.

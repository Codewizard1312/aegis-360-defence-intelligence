# AEGIS 360 — Tableau Desktop 2026.2 Runtime Validation Report

**Date**: 2026-12-27
**Installed Tableau**: `Tableau Desktop 2026.2` (`20262.26.0603.1643`), `C:\Program Files\Tableau\Tableau 2026.2\bin\tableau.exe`
**Candidate Tested**: `tableau/AEGIS_360_FINAL_POLISHED.twbx` (`2,953,785` bytes, 20 ZIP entries, 19 `.hyper` extracts)
**Automation Script**: `automation/tableau_runtime_validation.ps1`
**Screenshot Evidence**: `screenshots/tableau/01_global_strategic_command_live.png` (`1360×768`) *(local only, gitignored)*

## Result Summary

| Check | Result | Evidence |
|---|---|---|
| Process launch & initialization | **PASS** | `PID=16812`, `t=12.3s`, title `Tableau - AEGIS_360_FINAL_POLISHED`, `595.7 MB` RAM |
| XML parsing & schema validation | **PASS** | `0` XML parser errors; loaded all 19 data sources, 28 worksheets, 12 dashboards |
| `log.txt` new error/fatal entries | **PASS (0)** | Zero new `"sev":"error"` / `"fatal"` / `detailed-error-msg` entries |
| Hyper engine startup inside `Documents` | **BLOCKED (Host Security)** | Error Code **`AC0843EA`**: `SetFileInformationByHandle(): Access is denied` on `hyperd.log` |
| 12-dashboard visual GUI sweep | **BLOCKED** | Blocked by the same Windows Defender Controlled Folder Access rule |

## Exact Forensic Root Cause (Read-Only Windows Defender Event Log)

```text
EnableControlledFolderAccess : 1
2026-12-27 13:00:46  Event ID 1123  hyperd.exe  blocked from modifying %userprofile%\Documents\My Tableau Repository\Logs\hyperd.log
2026-12-27 13:00:32  Event ID 1123  tableau.exe blocked from modifying %userprofile%\Documents\My Tableau Repository\Logs\...
```

Windows Defender Controlled Folder Access (`CFA`) is **ON** and actively protected `%USERPROFILE%\Documents\My Tableau Repository\Logs\` during automation. **CFA was NOT disabled or bypassed.**

## Unavoidable User Step to Finish Live GUI Check
1. Open **Windows Security → Virus & threat protection → Ransomware protection → Manage ransomware protection → Allow an app through Controlled folder access**.
2. Add `C:\Program Files\Tableau\Tableau 2026.2\bin\tableau.exe` and `C:\Program Files\Tableau\Tableau 2026.2\bin\hyper\hyperd.exe`.
3. Open `tableau\AEGIS_360_FINAL_POLISHED.twbx` in Tableau Desktop 2026.2, inspect all 12 tabs (especially `WS_01_Global_Map` showing full world incl. USA, `WS_03_Top_Spenders` Amber/Cyan descending bars, `WS_06` Somalia outlier excluded, and Dashboard 12 at `1280×720`), then **File → Save**.

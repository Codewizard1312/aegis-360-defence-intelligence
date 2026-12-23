# DIAGNOSTIC_WORKBOOK_RESULTS.md — Isolated Diagnostic Candidates

Created in `tableau/diagnostics/` for instant binary isolation if needed:

| Candidate | File Path | Purpose | Status |
|---|---|---|---|
| **TEST 01** | `tableau/diagnostics/TEST_01_native_csv.twb` | 1 CSV (`aegis_global_summary.csv`), 1 bar worksheet, 0 dashboards/calcs | Generated (awaiting GUI test only if V4 fails) |
| **TEST 02** | `tableau/diagnostics/TEST_02_native_hyper.twbx` | 1 Hyper extract (`aegis_global_summary.hyper`), 1 bar worksheet, 0 dashboards | Generated (note: `hyperd.log` already proved Hyper extracts load cleanly!) |
| **TEST 05** | `tableau/diagnostics/TEST_05_dashboard_2ws.twbx` | 1 Hyper extract, 2 worksheets + 1 dashboard **with both hidden `<window class="worksheet">` entries** | Generated (isolates the exact V4 `0x2805CF18` fix!) |
| **V4 RECOVERY** | **`tableau/AEGIS_360_V4_RECOVERY.twbx`** | Full 19 Hyper extracts, 28 WS, 12 dashboards, 90 calcs, all 28 WS windows + viewpoints + UUIDs | **PRIMARY TEST TARGET** |
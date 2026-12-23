# TABLEAU_RUNTIME_DIAGNOSTICS.md — Actual Tableau Desktop 2026.2 Log Evidence

**Log Source**: `C:\Users\Ayush Bhushan\Documents\My Tableau Repository\Logs\`  
**Primary Log Files Inspected**: `log_1.txt` (`3,196,195 bytes`, `12/23/2026 1:43:05 PM`), `log.txt` (`729,520 bytes`, `12/23/2026 1:37:54 PM`), `hyperd.log` (`175,963 bytes`, `12/23/2026 1:43:05 PM`)  
**Backup Created**: `backups/v3_pre_runtime_repair/`  
**Environment Check**: Tableau Desktop `2026.2` (`20262.26.0603.1643`, Pro edition), C: free disk **`226.67 GB`**, `TEMP` writable (`C:\Users\AYUSHB~1\AppData\Local\Temp`).

---

## Timeline of Actual Events (From Logs)

1. **`log.txt` L2003 (`2026-12-23T13:37:44.304`)** — Earlier V2 attempt (`0xBAD0A3FA`) logged the original 136 XML errors (`Error(4827,32): value 'Map' not in enumeration`, `<detail>`, etc.).
2. **`log_1.txt` (`2026-12-23T13:37:30–32`)** — V3 SAFE attempt:
   - **0 XML validation errors!** (`end-actions.parse-workbook-action.do` succeeded cleanly!)
   - **`hyperd.log` loaded our `.hyper` files cleanly** (`aegis_country_year_master.hyper`, `aegis_global_summary.hyper`, `aegis_regional_summary.hyper`, read-only mode, 0 Hyper errors!).
   - **`tabdoc:get-device-preview-layout`** for `01 Global Strategic Command Centre` succeeded cleanly!
   - **FATAL ASSERT at `log_1.txt` L8683 (`2026-12-23T13:37:32.709`)**:
     ```json
     {
       "excp-error-code": "0x2805CF18",
       "k": "logic-assert",
       "v": {
         "condition": "m_windowDoc->HasVisualDoc(doc->GetLocator())",
         "filename": "D:\\_bazel\\eacfjubr\\execroot\\monolith\\modules\\platform\\tabdoc\\main\\dashboard\\controller\\visualcontroller\\DashboardController_VisualControllers.cpp",
         "linenumber": 357
       }
     }
     ```
   - **Exact C++ Callstack**:
     - `tabdoc!DashboardController::CreateIVisualController`
     - `tabdoc!DashboardController::EnsureVisualControllerForViz`
     - `tabdoc!DashboardController::InitZoneControllersFromZones`
     - `tabui!CentralWidget::CreateDashboardWidget`
     - `tabui!Workspace::SetupSheetTabsAndActiveSheet`
3. **`hyperd.log` L321/L324 (`13:43:05`)** — Pipe close & shutdown signal occurred only *after* Tableau closed the failed dialog. Not a Hyper error.
4. **Harmless Warnings Observed**: 3× `connection-info-mismatch` (`:locale` / `:thread-session` not persisted in synthetic XML; normal on fresh open) and unrelated WebPage CSP telemetry logs.
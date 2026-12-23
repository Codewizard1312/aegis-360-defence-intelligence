# TABLEAU_NATIVE_RECOVERY_GUIDE.md — Testing Order & Native Fallback

## Primary Acceptance Test (Do This First!)
1. Double-click **`tableau\AEGIS_360_V4_RECOVERY.twbx`** in **Tableau Desktop 2026.2**.
2. Wait 5–10 seconds for the 19 bundled `.hyper` extracts to load.
3. **Expected**: No XML errors, no `0x2805CF18` dialog, and **12 clickable dashboard tabs** along the bottom strip!
4. Check `01 Global Strategic Command Centre` → `WS_01_Global_Map` (switch **Map → Background Maps → Dark** if desired) and click through Tabs `01`–`12`.
5. If it opens cleanly: **File → Save As** → save a genuine Tableau-saved master copy `tableau\AEGIS_360_V4_TABLEAU_SAVED.twbx`.

## If ANY Error Still Appears (Fallback Sequence)
1. Open **`tableau\diagnostics\TEST_05_dashboard_2ws.twbx`** → **`TEST_02_native_hyper.twbx`** → **`TEST_01_native_csv.twb`**.
2. Check the newest log in `C:\Users\Ayush Bhushan\Documents\My Tableau Repository\Logs\` and paste the exact error code/line.
3. **Only if programmatic XML still hits an assertion**, create a minimal native workbook directly in Tableau Desktop using `data/tableau_csv/aegis_country_year_master.csv` (1 bar chart, 1 calculated field, 1 dashboard), save as `tableau/AEGIS_NATIVE_BASE.twbx`, and we will clone its exact native XML object graph verbatim.
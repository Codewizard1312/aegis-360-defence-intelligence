# TABLEAU_MANUAL_STEPS_V3.md — Acceptance Test & Reference Fixture Guide

## Checkpoint 1: Open the V3 SAFE Workbook First (Required!)
1. Double-click **`tableau\AEGIS_360_V3_SAFE.twbx`** (or open **Tableau Desktop 2026.2** → **File → Open** → select `tableau\AEGIS_360_V3_SAFE.twbx`).
2. **Expected**: Opens cleanly without the 136 XML validation errors, loads all 19 `.hyper` extracts, and shows **12 clickable dashboard tabs** along the bottom bar.
3. **If ANY new error dialog appears**: Copy the full error text/line numbers and paste it back — **do not** modify anything else until resolved!
4. **If it opens cleanly**:
   - Check `WS_01_Global_Map` (if Tableau warns about unrecognized country names like `Russian Federation` → click **Map → Edit Locations** or click **Unknown** at bottom-right).
   - Switch **Map → Background Maps → Dark** for the Midnight Navy theme.
   - Click through all 12 dashboard tabs (`01` to `12`) and verify charts show real data and zero red `!` field pills.
   - **File → Save As** → save a genuine Tableau-written copy (e.g., `tableau\AEGIS_360_V3_TABLEAU_SAVED.twbx`)!

## Optional: Adding Native Navigation Buttons Inside Tableau Desktop GUI
Because Tableau 2026.2 sample workbooks lack native button XML:
1. On each dashboard, drag a **Navigation** object from the **Objects** pane (bottom left) into the header strip.
2. Double-click it → **Navigate to** target dashboard (`◀ Prev`, `⌂ Home`, `Next ▶`).
3. Style button: Background `#162032`, Border `#22D3EE`, Font `#F1F5F9` Bold 9pt.
4. Repeat across dashboards, then save!

## Optional: Creating a Minimal Reference Fixture (Only If Any Error Persists)
If Tableau reports any further schema error, create a tiny workbook in Tableau Desktop 2026.2 with: (1) 1 bar chart, (2) 1 geographic map, (3) 1 field on Detail, (4) 2 dashboards, (5) 1 native Navigation object, (6) 1 filter, (7) 1 parameter, (8) 1 action. Save as `tableau\reference\authentic_nav_ref.twb` so our generator can mirror Tableau's exact 2026.2 navigation XML verbatim to build `AEGIS_360_V3_FULL.twbx`!
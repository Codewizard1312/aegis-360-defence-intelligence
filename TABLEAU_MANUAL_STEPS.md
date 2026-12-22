# TABLEAU_MANUAL_STEPS.md — Beginner-Friendly Tableau Desktop 2026.2 Guide

Your packaged workbook is ready at:
- **`tableau/AEGIS_360.twbx`** *(recommended — contains ALL 19 native `.hyper` extracts bundled inside!)*
- **`tableau/AEGIS_360.twb`** *(standalone XML pointing to `tableau/extracts/*.hyper`)*
- **CSV Fallback**: `data/tableau_csv/*.csv` (19 clean flat CSVs if you ever connect manually)

---

## Step 1: Open & Visually Validate in Tableau Desktop 2026.2
1. Double-click **`tableau\AEGIS_360.twbx`** (or launch **Tableau 2026.2** → **File → Open** → select `tableau\AEGIS_360.twbx`).
2. Wait 5–10 seconds for Tableau to load the bundled `.hyper` extracts.
3. Click through the **12 dashboard tabs** along the bottom bar (`01 Global Strategic Command Centre` through `12 Data Intelligence and Governance`).
4. **If Tableau prompts to verify any calculated field or font**:
   - All 90 formulas are documented in `tableau/specs/calculated_fields_catalogue.json`.
   - Note: `AEGIS_360.twb` was generated programmatically using Tableau 2026.2's `World Indicators.twb` XML schema and passed XML + ZIP verification (`test_14`), **not** yet opened inside the Tableau Desktop GUI. Check every worksheet visually for any minor field formatting or axis label truncation.

## Step 2: Polish Visuals & Interactivity (Optional GUI Enhancements)
Because Tableau GUI polish elevates a portfolio workbook from good to unforgettable:
1. **Worksheet Formatting (Midnight Navy Theme)**:
   - Canvas: `#0B1220` | Panels: `#162032` | Gridlines: `#26354D` (dashed, subtle) | Primary Marks: `#22D3EE` (Muted Cyan) | Risk/Amber: `#F59E0B` | Stress/Red: `#EF4444` | Positive/Emerald: `#10B981`.
   - Hide field labels on horizontal/vertical axes where the title is already self-explanatory.
2. **Global Map (`WS_01_Global_Map`)**:
   - Click **Map → Background Maps → Dark**.
   - Confirm `[country_name]` geographic role is **Country/Region**; click **Unknown** (bottom right) if any WB names differ (e.g., `Russian Federation` → `Russia`).
   - Add a **Year filter** (`year = 2025`, click dropdown → **Apply to Worksheets → All Using Related Data Sources**).
3. **Add Dual-Axis Forecast Confidence Band (`WS_19_Forecast_Bands`)**:
   - Drag `[lower_95]` and `[upper_95]` to Measure Values, change mark type to **Area** (transparent `#F59E0B` at 18%), dual-axis with `[value_bn]` line, then **Synchronize Axis**.
4. **Add Viz-in-Tooltip**:
   - On `WS_01_Global_Map`, click **Tooltip** → **Insert → Sheets → `WS_02_Global_Trend`**.
5. **Add Navigation Buttons Across All 12 Dashboards**:
   - Drag **Navigation** object into the header strip of each dashboard → set **Navigate to** target dashboard, fill `#162032`, border `#22D3EE`, text `#F1F5F9`.
6. **Add Reset Filters Button**:
   - Create a calculated field `"RESET FILTERS"` → place on a tiny sheet → add **Dashboard → Actions → Filter** sending all dimensions on click to reset selections.
7. **Expose Interactive Stress-Test Parameters (`10 Economic Stress Testing`)**:
   - In the Data pane right-click each parameter (`Param_Scenario`, `Param_Sim_GDP_Growth`, `Param_Sim_Inflation`, `Param_Sim_Def_Growth`) → **Show Parameter** → dock neatly along the left panel.
8. **Save & Export High-Resolution Screenshots**:
   - For each dashboard: **Dashboard → Export Image…** → overwrite the companion previews in `screenshots/` so GitHub shows real Tableau Desktop captures!

## Step 3: Save Packaged Copy Before Publishing
- **File → Save** (`tableau/AEGIS_360.twbx`).
- **Data → Refresh All Extracts** (optional after re-running `scripts/run_pipeline.ps1`).
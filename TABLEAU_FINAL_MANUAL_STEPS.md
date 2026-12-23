# TABLEAU_FINAL_MANUAL_STEPS.md — Minimal Remaining GUI-Only Steps

Everything safe to automate has already been applied inside **`tableau\AEGIS_360_V6_ENTERPRISE.twbx`**. Only **these quick native GUI touches** remain inside Tableau Desktop `2026.2`:

1. **Open & Verify**: Double-click **`tableau\AEGIS_360_V6_ENTERPRISE.twbx`** → confirm zero errors and check all 12 tabs fit comfortably on `1280×720`.
2. **Fix the 2 Unknown Map Locations (`WS_01_Global_Map`)**: Click **bottom-right `2 unknown` → Edit Locations…** → match to Tableau's standard country name. Hide `Lat`/`Lon` headers if still visible (**uncheck Show Header**). Confirm **Map → Background Maps → Dark**.
3. **Assign India Highlight Colours (`WS_03_Top_Spenders`)**: Click **Color → Edit Colors…** → `India (Focus)` = **`#F59E0B` (Amber)**, `Other Economies` = **`#22D3EE` (Cyan)**.
4. **Add Colour to `WS_02_Global_Trend`**: `Nominal` = **`#22D3EE` (Cyan)**, `Real 2015 USD` = **`#F59E0B` (Amber dashed)**.
5. **Expose Optional Interactive Controls**:
   - Dashboard 01: Right-click `year` / `region_name` / `country_name` → **Show Filter** (Apply to Worksheets → Selected Worksheets).
   - Dashboard 09 (`WS_19_Forecast_Bands`): Add dual-axis `lower_95`/`upper_95` Area band (`#F59E0B`, 18% opacity).
   - Dashboard 10: Right-click `country_iso3` / `scenario_id` / parameters → **Show Parameter** (label clearly as precomputed scenario selector unless wired to custom calc).
   - Add **6 tiny KPI tile sheets** on Dashboard 01 (exact verified 2025 values in `ANALYTICAL_RECONCILIATION_REPORT.md`).
   - Optional native **Navigation** buttons from the **Objects** pane (bottom-left) + **Viz-in-Tooltip** on `WS_01_Global_Map`.
6. **Save Final Release**: **File → Save As… → `tableau\AEGIS_360_FINAL.twbx`**, close & reopen once to verify!
7. **Export 12 Genuine Tableau Screenshots**: **Dashboard → Export Image…** → save to `screenshots/` (and `docs/screenshots/`), then follow `DEPLOYMENT_GUIDE.md` for Tableau Public + GitHub Pages!
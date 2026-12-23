# TABLEAU_FINAL_POLISH_GUIDE.md — Native Tableau Desktop 2026.2 Visual Polish & Release Playbook

> **CRITICAL RULE**: Work **ONLY inside Tableau Desktop 2026.2**. Do **NOT** regenerate the workbook with Python XML scripts.
> - **Working backup created at**: `backups/v5_working_master/AEGIS_360_V5_HOTFIX.twbx` (`2,772,670 bytes`, Tableau-saved!)
> - **First click right now**: Open `tableau\AEGIS_360_V5_HOTFIX.twbx` → **File → Save As…** → save as **`tableau\AEGIS_360_NATIVE_MASTER.twbx`** (keep untouched as your safe master!), then **File → Save As…** again as **`tableau\AEGIS_360_FINAL.twbx`** and perform all polish steps below on **`AEGIS_360_FINAL.twbx`**.

---

## 1. Visual Design System (Apply Consistently Across All 12 Dashboards)

| Token | Hex | Exact Tableau Usage |
|---|---|---|
| Midnight Navy (Canvas) | `#0B1220` | Dashboard shading, Map dark base, outer background |
| Slate Card (Panels) | `#131F32` | Worksheet shading, KPI card background, header strip |
| Subtle Border | `#26354D` | `1px` solid borders around cards & charts |
| Primary Cyan | `#22D3EE` | Primary series, Top bars, positive/focus highlights, `USA`/`IND` focus |
| Amber (Risk / Real) | `#F59E0B` | Real USD line, Forecast line/PI bands, Moderate Risk tier, warnings |
| Red (Stress / High Risk) | `#EF4444` | High Risk tier, Recession scenario, Net Importer/Deficit alerts |
| Emerald (Positive) | `#10B981` | High Growth scenario, Exports, `PASS` checks, India Capital Outlay |
| Primary Text | `#F8FAFC` | Titles, KPI values, headers (`Tableau Bold` / `Tableau Semibold`) |
| Secondary Text | `#94A3B8` | Subtitles, axis labels, footers, source attribution (`Tableau Regular` 8–9pt) |

**HP Laptop Sizing (Eliminates Horizontal Scrolling)**
- On every dashboard (`01`–`12`): Left **Dashboard** pane → **Size** → **Fixed size** → **`1366 × 768`** (or `1280 × 720` if taskbar/zoom is tight).
- Click each chart container → dropdown `▾` → **Fit → Entire View**.
- **Hide Worksheet Tabs**: Keep only the 12 dashboard tabs visible (the 28 worksheets are already hidden inside `<windows>`!).

**Global Formatting Sweep (Remove Clutter)**
- Right-click worksheet → **Format…** → **Lines (grid icon)**:
  - **Rows / Columns**: Grid Lines → **Subtle dashed `#26354D`** (or **None** on bars/maps!).
  - **Axis Rulers / Zero Lines**: **None** (except `0` line on diverging bars like `WS_28_Macro_Regression_Coefs` and `WS_06`).
- **Replace Technical Field Names**: Right-click any axis/header → **Edit Axis…** or **Edit Alias…** to give clean business titles (e.g., `milex_current_usd_bn` → `Defence Expenditure (USD Billions)`).

---

## 2. Exact Fix for `WS_01_Global_Map` (Dark Filled World Choropleth)

*(Currently renders raw marks over lat/lon axes & sums all 36 years!)*

1. Unhide/open worksheet **`WS_01_Global_Map`** (right-click it from Dashboard 01 → **Go to Sheet**).
2. **Geographic Role Check**: In the Data pane (`aegis_country_year_master`), verify `country_name` has the **globe icon** → right-click → **Geographic Role → Country/Region**.
3. **Single-Year Filter (Critical!)**: Drag `year` to **Filters** → select **`2025`** only → click dropdown `▾` → **Apply to Worksheets → Selected Worksheets…** (link to `WS_03_Top_Spenders`, `WS_05_Pct_GDP_Rank`, `WS_06_Budget_Fiscal_Scatter`). Show Filter → set to **Single Value (dropdown)**.
4. **Add Metric / Color**: On **Marks** card, change dropdown from `Automatic` / `Polygon` to **`Map`** (Filled Map). Ensure:
   - `country_name` → **Detail**
   - `SUM(milex_current_usd_bn)` → **Color**
   - `AVG(milex_pct_gdp)` → **Tooltip**
   - `AVG(global_share_pct)` → **Tooltip**
   - `AVG(milex_yoy_real_pct)` → **Tooltip**
5. **Resolve Unknown Countries**: Look at bottom-right corner (`XX unknown`). Click **Edit Locations…** and match these known World Bank names:
   - `Egypt, Arab Rep.` → `Egypt` | `Korea, Rep.` → `South Korea` | `Iran, Islamic Rep.` → `Iran` | `Turkiye` → `Turkey` | `Viet Nam` → `Vietnam` | `Congo, Dem. Rep.` → `Democratic Republic of the Congo` | `Congo, Rep.` → `Republic of the Congo` | `Slovak Republic` → `Slovakia` | `Czechia` → `Czech Republic` | `Kyrgyz Republic` → `Kyrgyzstan` | `Gambia, The` → `Gambia` | `Somalia, Fed. Rep.` → `Somalia` | `Cabo Verde` → `Cape Verde` | `Eswatini` → `Swaziland` (if unrecognized).
6. **Dark Background Map**: Top menu **Map → Background Maps → Dark**. Then **Map → Background Layers…** → set **Washout `20%`**, keep Country/Region Borders ON, uncheck unnecessary Streets/Cities.
7. **Sequential Colour Legend**: Click **Color → Edit Colors…** → Palette: custom sequential `#162B47` (low) → **`#22D3EE`** (mid) → **`#F59E0B`** (high, or `Blue-Teal` stepped 5 colours; note USA `$954B` compresses others — set **Advanced → End** or use `milex_pct_gdp` / log color scale option!). Position legend cleanly as a floating horizontal strip in bottom-left of the map.
8. **Remove Axes & Gridlines**: Right-click `Longitude (generated)` and `Latitude (generated)` → uncheck **Show Header**. Format → Lines → Grid Lines **None**.
9. **Clean Tooltip**: Click **Tooltip** and paste:
   ```text
   <country_name>  (<year>)
   Defence Spend: $<SUM(milex_current_usd_bn)>B  (<AVG(global_share_pct)>% of global)
   Share of GDP : <AVG(milex_pct_gdp)>%
   Real YoY     : <AVG(milex_yoy_real_pct)>%
   Source: SIPRI via World Bank WDI
   ```

---

## 3. Executive Dashboard (`01 Global Strategic Command Centre`) Redesign

Build a clean **5-card KPI strip** right below the header banner (`h ~ 85px`, background `#131F32`, cyan top accent line, `Tableau Bold 20pt #22D3EE` value, `9pt #94A3B8` label). Every value below is verified from DuckDB for **`year = 2025`** (create 1 tiny KPI sheet each using `aegis_global_summary` filtered to `year = 2025`, or dynamic Year filter!):

| KPI Card | Sheet Field Formula (Filtered to `year = 2025`) | Verified 2025 Reference Value | Format |
|---|---|---|---|
| **Global Spend (Nominal)** | `SUM([global_milex_current_bn])` | **`$2,837.6B`** *(WB/SIPRI WLD: `$2,856.0B`)* | `$#,##0.0"B"` |
| **Global Spend (Real 2015 USD)** | `SUM([global_milex_const2015_bn])` | **`$2,085.6B`** | `$#,##0.0"B"` |
| **Global % of GDP** | `AVG([global_milex_pct_gdp])` | **`2.46%`** | `0.00"%"` |
| **Real YoY Growth** | Table Calc YoY on `global_milex_const2015_bn` | **`+4.10%`** *(nominal `+7.01%`)* | `+0.00%;-0.00%` |
| **Reporting Economies** | `AVG([reporting_countries])` | **`149`** *(milex-reporting)* | `#,##0` |

**4-Panel Body Layout (`1366 × 768`)**:
- Top-Left (55% width): **`WS_01_Global_Map`** (Dark Filled World Choropleth, 2025 filter)
- Top-Right (45% width): **`WS_03_Top_Spenders`** (Top 10 Horizontal Bars, sorted desc, `USA $954.4B` → `JPN $62.2B`)
- Bottom-Left (50% width): **`WS_02_Global_Trend`** (Dual-line: **Nominal `#22D3EE` AND Real 2015 USD `#F59E0B`**!)
- Bottom-Right (50% width): **`WS_04_Regional_Share`** (Stacked Area or Horizontal Region Bar, 1995–2025)

---

## 4. Exact Worksheet-by-Worksheet Semantic & Formatting Fixes (ALL 28!)

> **CRITICAL**: Fixes #1–#8 below correct **real issues discovered by inspecting your saved `AEGIS_360_V5_HOTFIX.twbx`!**

| Worksheet | Critical Filter / Fix Discovered in Inspection | Layout / Format Polish |
|---|---|---|
| **`WS_01_Global_Map`** | **Filter `year = 2025`**; Mark = **`Map`**; Edit Locations (15 WB names) | Dark basemap, hide lat/lon headers, clean tooltip |
| **`WS_02_Global_Trend`** | **FIX**: Move `global_milex_current_bn` off Detail → drag **`Measure Values`** to Rows (`SUM(global_milex_current_bn)` + `SUM(global_milex_const2015_bn)`); **`Measure Names`** on Color | Cyan `#22D3EE` (Nominal) + Amber `#F59E0B` dashed (Real), Y-axis `$0B–$3.2T`, tick every 5 yrs |
| **`WS_03_Top_Spenders`** | **Filter `year = 2025`**, `country_name` **Top 10** by `SUM(milex_current_usd_bn)` | **Swap Rows/Cols → Horizontal Bars**, Sort Descending, label `$954B (3.1%)` |
| **`WS_04_Regional_Share`** | Filter `year >= 1995` | Stacked Area `#22D3EE / #38BDF8 / #F59E0B / #10B981 / #A78BFA / #EF4444 / #64748B`; legend bottom 2 rows |
| **`WS_05_Pct_GDP_Rank`** | Filter `year = 2025`, `milex_pct_gdp IS NOT NULL`, Top 15 | **Horizontal Bars**, `AVG(milex_pct_gdp)` (NEVER `SUM`!), format `0.0"%"` |
| **`WS_06_Budget_Fiscal_Scatter`** | **FIX**: Drag **`country_name` onto Detail** (otherwise only 7 region dots!) + filter `year = 2025` | Circle marks, size = `SUM(milex_current_usd_bn)`, zero ref lines at `0%` fiscal / `2%` GDP |
| **`WS_07_India_Budget_Stack`** | Color by `reporting_basis` *(shows FY20–21 break clearly!)* | Add annotation: *"Basis shifted FY20-21 (unified 4-demand incl. pensions)"*; format `₹#,##0" Cr"` |
| **`WS_08_India_Prod_Exports`** | **FIX**: Filter `data_status != 'policy_target'` (or show Target distinctly!); **Dual Axis** `SUM(production_total_inr_cr)` Bars + `SUM(exports_inr_cr)` Amber Line | Synchronize? NO — keep independent axes clearly labeled (`₹ Crore`) |
| **`WS_09_India_Vs_Peers`** | Filter `country_iso3 IN ('IND','CHN','PAK','JPN','KOR','USA')` & `year >= 2005` | Multi-line, **India `#22D3EE` thick (`3px`)**, others muted/distinct |
| **`WS_10_Inflation_Gap`** | **FIX**: Move `milex_yoy_real_pct` off Detail → **`Measure Values`** (Nominal vs Real YoY bars) + filter `year >= 2020`, Top 12 countries | Horizontal grouped bars, format `+0.0%;-0.0%` |
| **`WS_11_GPR_Timeline`** | **CRITICAL FIX**: Filter **`country_iso3 = 'WLD'`** (prevents mixing WLD + 44 countries!); put `gpr_index_mean`, `gpr_threats_mean`, `gpr_acts_mean` via `Measure Values` | Red `#EF4444` headline, Amber dashed Threats, Cyan dotted Acts; tick every 5 yrs |
| **`WS_12_Risk_Ranking`** | Filter `risk_balanced IS NOT NULL`, Top 15 | **Horizontal Bars**, `AVG(risk_balanced)` (0–100 axis), Red ≥70 / Amber 50–69; **put `data_coverage_pct` & `coverage_confidence` in Tooltip!** |
| **`WS_13_Industry_Total`** | **CRITICAL FIX**: Filter **`is_aggregate = TRUE`** *(prevents double-counting cited companies with Top 100 total!)* | Vertical bars 2019–2025 (`$524B` → `$766B`), label `$#,##0"B"` |
| **`WS_14_Industry_Subset`** | **CRITICAL FIX**: Filter **`is_aggregate = FALSE`** and **`year = 2025`** | **Horizontal Bars**, sort desc (`Lockheed Martin $68.3B` → `BEL $2.7B`); subtitle *"Cited subset — NOT full Top 100"* |
| **`WS_15_Arms_Imports_TIV`** | **CRITICAL FIX**: Filter **`source_system = 'SIPRI_TIV'`**, `year BETWEEN 2015 AND 2025`, Top 10 | **Horizontal Bars**, Amber, label `TIV (1990 USD M)` — NEVER call it sale price! |
| **`WS_16_Arms_Exports_TIV`** | **CRITICAL FIX**: Filter **`source_system = 'SIPRI_TIV'`**, `year BETWEEN 2015 AND 2025`, Top 10 | **Horizontal Bars**, Emerald, label `TIV (1990 USD M)` |
| **`WS_17_Critical_Minerals_NIR`** | Filter `record_type = 'us_net_import_reliance_pct'`, `is_strategic_mineral = TRUE`, Top 18 | **Horizontal Bars**, axis `0–100%`, Red ≥90% / Amber ≥50% / Cyan `<50%` |
| **`WS_18_Mineral_Suppliers`** | Filter `record_type = 'us_import_source_share_pct'`, `is_strategic_mineral = TRUE`, Top 12 | **Horizontal Bars** (`CNTD(commodity)` = minerals supplied; `AVG(value_numeric)` in tooltip) |
| **`WS_19_Forecast_Bands`** | **CRITICAL FIX**: Filter **`entity_id = 'WLD'`** (or Country selector param!) AND **`is_selected_model = TRUE`** | **Dual Axis**: `lower_95` / `upper_95` transparent Area band (`#F59E0B`, 18% opacity) + `value_bn` Line (Cyan Observed / Amber Forecast) |
| **`WS_20_Forecast_MAPE`** | Sort `AVG(best_mape_pct)` ascending (or desc to highlight conflict shocks) | **Horizontal Bars**, format `0.0"%"`; add **`val_cv_mape_pct`** in Tooltip! Subtitle *"Untouched 2022–2025 final test"* |
| **`WS_21_Stress_Affordability`** | **CRITICAL FIX**: Filter **`country_iso3 = 'IND'`** (or Country filter) AND **`projection_step = 5`** (Year 5 = 2030) | **Horizontal Bars**, ref line at `65` (Baseline), label *"HYPOTHETICAL"* in title! |
| **`WS_22_Stress_Import_Shock`** | **Filter `projection_step = 5` AND `scenario_id = 'currency_depreciation'`**, Top 12 | **Horizontal Bars**, convert `$` → `$#,##0.0"B"` (calc `/ 1e9`), Amber/Red |
| **`WS_23_Country_Clusters`** | **FIX**: Drag **`country_name` onto Detail** | Log X-axis (`gdp_per_capita_usd`), 5 distinct colors (`cluster_label`), Tooltip shows country + cluster + `missing_feature_count` |
| **`WS_24_DQ_Matrix`** | **FIX**: Replace `SUM(metric_value)` with **`COUNT(check_name)`** (or Table text grid!) | Highlight table: `table_name` rows × `status` columns (`PASS` Emerald / `INFO` Cyan / `FAIL` Red) |
| **`WS_25_Anomaly_Flags`** | **FIX**: Drag **`country_name` onto Detail** | Circle marks (`consensus_anomaly = TRUE` in Red size 10, `FALSE` in muted slate 20% opacity) |
| **`WS_26_India_Industrial_FC`** | **CRITICAL FIX**: Split/color by `metric_name` (DO NOT stack production + exports!) | Side-by-side bars or filter selector (`Production ₹ Cr` vs `Exports ₹ Cr`); note *"Small-N trend scenarios"* |
| **`WS_27_India_Cap_Vs_Exports`** | Move `exports_inr_cr` off Detail → **Dual Axis** (Capital bars + Exports line) | Clean `₹ Crore` format |
| **`WS_28_Macro_Regression_Coefs`** | Remove `const` row if scaling dominates; add zero reference line | **Horizontal Bars** grouped by `model` (`Model_2A_Broad_Macro` vs `Model_2B_Fiscal_GPR`); label *"Non-Causal Associations"* |

---

## 5. Native Tableau Interactivity Checklist (Zero Fabricated XML!)

1. **Native Navigation Buttons (All 12 Dashboards)**:
   - Objects pane (bottom-left) → drag **Navigation** into top-right header strip.
   - Double-click → **Navigate to** (`◀ Prev`, `⌂ Home`, `Next ▶`) → Style `#131F32`, border `#22D3EE`, text `#F8FAFC` 9pt.
2. **Global Filters**: On Dashboard 01 expose `year` (single value dropdown), `region_name` (multi-select dropdown), `country_name` (wildcard search). Right-click → **Apply to Worksheets → Selected Worksheets…**.
3. **Parameters**: Show `Param_Metric`, `Param_TopN`, `Param_Country_A`, `Param_Country_B` on Dashboard 01/11, and `Param_Scenario` + Sim sliders on Dashboard 10.
4. **Filter & Highlight Actions** (**Dashboard → Actions…**):
   - `WS_01_Global_Map` select → **Filter** `WS_03`, `WS_05`, `WS_06`.
   - `WS_04_Regional_Share` hover → **Highlight** matching region on `WS_01` & `WS_05`.
5. **Viz-in-Tooltip**: On `WS_01_Global_Map` → **Tooltip → Insert → Sheets → `WS_09_India_Vs_Peers`** (remove fixed country filter so it dynamically shows hovered country trend!).
6. **Reset Filters Button**: Create a tiny sheet with text `"↺ Reset"`, add **Dashboard → Actions → Filter** clearing selections on click.

---

## 6. Final Release Checklist (After Completing GUI Polish)

1. Save **`tableau\AEGIS_360_FINAL.twbx`** directly from Tableau Desktop (`File → Save As…`).
2. Close & **reopen `AEGIS_360_FINAL.twbx`** once to verify clean loading, zero warnings, zero red `!` fields.
3. Export real Tableau screenshots (**Dashboard → Export Image…**) for all 12 dashboards into `screenshots/` (and mirror to `docs/screenshots/`).
4. Update `README.md` & `docs/index.html` to reflect final Tableau screenshots & Tableau Public embed code.
5. Publish to **Tableau Public** (`Server → Tableau Public → Save to Tableau Public…`), verify the live public URL, then push GitHub & enable **Settings → Pages (`/docs`)**.
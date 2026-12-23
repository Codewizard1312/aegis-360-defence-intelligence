# AEGIS 360 — V6 Short Manual Sorting & India Colour Guide

Use this 2-minute native Tableau Desktop checklist **only after** `tableau\AEGIS_360_V6_HOTFIX.twbx` opens cleanly.

## 1. Native Descending Sort (13 Horizontal Bar Sheets)
On each worksheet below, click the **Sort Descending** toolbar icon (or right-click the **Rows** dimension pill → **Sort…** → **Field** → **Descending** by the corresponding measure):

| Worksheet | Rows Dimension | Sort By Measure (Descending) |
|---|---|---|
| `WS_03_Top_Spenders` | `country_name` | `SUM(milex_current_usd_bn)` |
| `WS_05_Pct_GDP_Rank` | `country_name` | `AVG(milex_pct_gdp)` |
| `WS_10_Inflation_Gap` | `country_name` | `AVG(milex_yoy_nominal_pct)` |
| `WS_12_Risk_Ranking` | `country_name` | `AVG(risk_balanced)` |
| `WS_14_Industry_Subset` | `company_name` | `SUM(arms_revenue_usd_bn)` |
| `WS_15_Arms_Imports_TIV` | `country_name` | `SUM(arms_imports_tiv_m)` |
| `WS_16_Arms_Exports_TIV` | `country_name` | `SUM(arms_exports_tiv_m)` |
| `WS_17_Critical_Minerals_NIR` | `commodity` | `AVG(net_import_reliance_pct)` |
| `WS_18_Mineral_Suppliers` | `country_name` | `AVG(value_numeric)` |
| `WS_20_Forecast_MAPE` | `entity_name` | `AVG(best_mape_pct)` |
| `WS_21_Stress_Affordability` | `scenario_label` | `AVG(affordability_index)` |
| `WS_22_Stress_Import_Shock` | `country_name` | `SUM(est_import_cost_impact_usd)` |
| `WS_28_Macro_Regression_Coefs` | `term` | `AVG(coef)` |

## 2. Highlight India on `WS_03_Top_Spenders`
1. Open sheet **`WS_03_Top_Spenders`**.
2. Go to **Analysis → Create Calculated Field…**
   - Name: `India Highlight Group`
   - Formula: `IF [country_iso3] = 'IND' THEN 'India (Focus)' ELSE 'Other Economies' END`
3. Drag **`India Highlight Group`** onto the **Color** Marks card (replacing `AVG(milex_pct_gdp)`).
4. Click **Color → Edit Colors…**:
   - `India (Focus)` → **`#F59E0B`** (Amber)
   - `Other Economies` → **`#22D3EE`** (Cyan)

## 3. Quick Post-Open Checks (Optional)
- **`WS_01_Global_Map`**: If any countries show as unknown (bottom-right indicator), click **Map → Edit Locations…** to map WB country names (e.g., `Turkiye`, `Viet Nam`, `Korea, Rep.`, `Egypt, Arab Rep.`, `Czechia`, `Slovak Republic`, `Iran, Islamic Rep.`).
- **`WS_06_Budget_Fiscal_Scatter`**: Confirm the Somalia raw WB outlier (`+4,131%`) is excluded; if still visible, drag `fiscal_balance_pct_gdp` onto **Filters → All Values → Range `-30` to `30`**.
- **Save**: Press **File → Save As…** and save natively as `tableau\AEGIS_360_FINAL.twbx` (keep `V5_HOTFIX` untouched).

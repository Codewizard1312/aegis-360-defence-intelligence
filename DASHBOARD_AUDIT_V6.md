# DASHBOARD_AUDIT_V6.md — V5 → V6 Enterprise Transformation Log

**Base Workbook Preserved**: `backups/v5_pre_v6_enterprise/tableau/AEGIS_360_V5_HOTFIX.twbx` (Tableau-saved, untouched)  
**V6 Working Copy**: **`tableau/AEGIS_360_V6_ENTERPRISE.twbx`** (`2,922,876 bytes`, 20 entries, `19/19` Hyper extracts byte-for-byte identical)  
**Upgrade Script**: `src/aegis/upgrade_v5_to_v6.py` *(read-modify-write on Tableau's own saved XML — preserves `<document-format-change-manifest>`, `<simple-id>`, `<metadata-records>`, and `<relation>` verbatim!)*

## Actual Changes Applied Automatically in V6
| Dashboard | Key Automated Repairs Applied in `AEGIS_360_V6_ENTERPRISE.twbx` |
|---|---|
| **All 12 Dashboards** | Resized to **`1280×720`** (`sizing-mode="range"`, fixed contradictory `maxheight='600'`); palette upgraded to **`#0B1220` / `#131F32` / `#334155` / `#F8FAFC` / `#94A3B8`**; column gridlines disabled; clean business titles & axis titles; KPI/methodology subtitles refreshed. |
| **01 Global Strategic Command** | `WS_01_Global_Map`: **`year = 2025`** filter + `<mapsources>` + **`map-style='dark'`** (`washout=0.15`). `WS_02_Global_Trend`: **dual-series `Measure Names` / `Measure Values`** (Nominal + Real 2015 USD, `[:Measure Names]` filter). `WS_03_Top_Spenders`: **`year = 2025`** + exact **Top 10 horizontal bars** sorted desc + **`Calc_India_Highlight`** (`India (Focus)` vs `Other Economies`). `WS_04_Regional_Share`: clean business title. |
| **02 Defence Budget Intel** | `WS_05_Pct_GDP_Rank`: **`year = 2025`** horizontal desc bars. `WS_06_Budget_Fiscal_Scatter`: **`year = 2024`** (`87` economies vs only `19` in 2025!), **`country_name` on `<lod>`**, quantitative range **`[-30, +30]`** excluding raw WB Somalia HIPC outlier (`+4,131.74%`). |
| **03 Indian Defence Intel** | Clean titles disclosing **FY26–27 BE ₹7.85L Cr**, **FY25–26 Prod ₹1.78L Cr**, **Exports ₹38,424 Cr**, and **FY20–21 4-demand reporting break**. |
| **04 Global Defence Econ** | `WS_02` dual-series Nominal vs Real; `WS_10_Inflation_Gap` horizontal desc; `WS_28_Macro_Regression_Coefs` horizontal desc labeled **Non-Causal HC3 OLS**. |
| **05 Geopolitical Risk** | `WS_11_GPR_Timeline`: filtered to **`country_iso3 = 'WLD'`** (eliminates mixing WLD + 44 countries!). `WS_12_Risk_Ranking`: horizontal desc. `WS_25_Anomaly_Flags`: **`country_name` on `<lod>`**. |
| **06 Defence Industrial** | `WS_13_Industry_Total`: filtered **`is_aggregate = TRUE`** (zero double-counting!). `WS_14_Industry_Subset`: filtered **`is_aggregate = FALSE` & `year = 2025`**, horizontal desc. |
| **07 Arms Trade Economics** | `WS_15` / `WS_16`: filtered **`source_system = 'SIPRI_TIV'`**, horizontal desc, labeled **volume index (1990 USD M — NOT revenue)**. |
| **08 Strategic Resources** | `WS_17`: `record_type = 'us_net_import_reliance_pct'` & `is_strategic_mineral = TRUE`, horizontal desc. `WS_18`: `us_import_source_share_pct` & `is_strategic_mineral = TRUE`, horizontal desc. |
| **09 Forecasting** | `WS_19_Forecast_Bands`: filtered **`entity_id = 'WLD'`** & **`is_selected_model = TRUE`**. `WS_20_Forecast_MAPE`: horizontal desc labeled **untouched 2022–2025 test**. |
| **10 Economic Stress Testing** | `WS_21`: filtered **`country_iso3 = 'IND'`** & **`projection_step = 5`**, horizontal desc (**HYPOTHETICAL**). `WS_22`: **`scenario_id = 'currency_depreciation'`** & **`projection_step = 5`**, horizontal desc. |
| **11 Benchmarking** | `WS_23_Country_Clusters`: **`country_name` on `<lod>`** (shows 151 individual economies instead of 5 averages!). |
| **12 Data Governance** | `WS_24_DQ_Matrix`: replaced misleading `SUM(metric_value)` with **`COUNT(check_name)`** (`[cnt:check_name:qk]`). |
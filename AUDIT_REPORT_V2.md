# AUDIT_REPORT_V2.md — Independent Enterprise Audit & Remediation Log

**Audit Date**: 2026-12-23  
**Backup Location**: `backups/v1_pre_audit/`  
**Scope**: Full independent inspection of Python ETL, DuckDB warehouse (20 tables / 7 views), 65 SQL queries, 19 native `.hyper` extracts, 90 Tableau calculated fields, `AEGIS_360.twb`/`.twbx` XML, 5 ML/statistical model families, 8-pillar risk engine, stress-testing engine, licensing, and Git hygiene.

---

## Summary of Defects Found & Remediated

| # | Severity | Area | Defect Found in V1 | Root Cause | Remediation Applied in V2 | Proof |
|---|---|---|---|---|---|---|
| **D1** | **CRITICAL** | Tableau Formulas | **13 calculated fields used SQL `NULLIF()`** (invalid syntax in Tableau Desktop!) | SQL idiom leaked into Tableau formula catalogue | Rewrote all 13 formulas to valid Tableau `IF ZN(denom) = 0 THEN NULL ELSE num / denom END` | `deep_audit_v2.py`: **0 syntax defects**; `test_15` **PASS** |
| **D2** | **CRITICAL** | Tableau Datasources | Most of the 90 calcs were attached to `aegis_country_year_master` even when referencing columns in `india_budget`, `risk_scores`, `data_quality`, etc. | Single-flag `include_calcs` placement | Added `owner_ds` to all 90 calcs; attached each calculation strictly to its owning datasource | `build_tableau_workbook.py` V2; `test_15` **PASS** |
| **D3** | **HIGH** | Model Validation | Model 1 **selected winning forecasting model using the 2021–2025 holdout** and reported that same holdout MAPE (selection bias!) | Single train/holdout split reused for selection + scoring | Implemented **3-fold rolling-origin CV (≤2021)** strictly for selection + **untouched 2022–2025 final test set** | `model1_backtest_summary.csv`; `test_18` **PASS** |
| **D4** | **HIGH** | Data Accuracy | `fact_india_budget.yoy_total_growth_pct` showed an **artificial +47.80% YoY jump** at FY 2019–20 → FY 2020–21 | Legacy headline excluded Civil/Pensions; FY20–21 switched to unified 4-demand MoD BE | Added `reporting_basis` + `comparable_yoy_pct` (**NULL** at FY20–21 break; raw values preserved untouched) | `test_17` **PASS** |
| **D5** | **MEDIUM** | Tableau Coverage | **4 unused datasources** (`aegis_anomalies`, `aegis_india_industrial_fc`, `aegis_india_strategic`, `aegis_regression_coefs`) | No worksheet bound to those 4 Hyper extracts | Added 4 real worksheets (`WS_25`–`WS_28`, **28 total**); **0 unused datasources** | `deep_audit_v2.py`; `test_16` **PASS** |
| **D6** | **MEDIUM** | Tableau UX | **0 navigation button zones**; only 2 actions | V1 relied on bottom sheet tabs only | Added **36 genuine Tableau `dashboard-object` Navigation buttons** (`◀ Prev`, `⌂ Home`, `Next ▶`) + **5 actions** | `deep_audit_v2.py`; `test_16` **PASS** |
| **D7** | **MEDIUM** | Coverage Disclosure | `vw_global_annual_summary.reporting_countries` counted 171 in 2020 vs 153 actual spenders | 18 countries reported personnel (`MS.MIL.TOTL.P1`) without `milex_current_usd` | Split into `reporting_countries` (milex-only: `153` in 2020 → `149` in 2025) & `total_panel_countries` | `02_analytical_views.sql`; SQL `Q01` |
| **D8** | **MEDIUM** | Risk Transparency | Risk table lacked explicit coverage-confidence tier & low-coverage warning flag | Numeric `data_coverage_pct` only | Added `coverage_confidence` (`High >=80%`, `Medium 60-79%`, `Limited <60%`) + `coverage_warning` boolean | `risk_composite_scores.csv`; `test_20` **PASS** |
| **D9** | **LOW** | Anomaly Robustness | Single fixed threshold (`|Z|>=3.5`) without sensitivity check | Missing diagnostic sweep | Added threshold sweep (`2.5→71`, `3.0→62`, `3.5→48`, `4.0→42`) to `model4_diagnostics.json` | `model4_diagnostics.json` |
| **D10** | **INFO** | GDP Denominator Audit | 1 row/yr (`South Sudan`, ~$0.06–0.18B) had `milex_usd` with NULL WB GDP; `Burundi 2025` differed by `2.96 pp` between SIPRI `% GDP` (`3.24%`) and derived `milex/WB_GDP` (`6.20%`) | Fragile-state GDP revision/FX timing differences | Matched numerator & denominator sets in `vw_global_annual_summary` (`matched_pct_gdp = 2.462%`); documented Burundi transparently | `deep_audit_v2.py` |

---

## Independent Source Reconciliation (WB/SIPRI Official `WLD` vs Sum of `dim_country`)

| Year | Official WB/SIPRI `WLD` | Our Sum (Reporting Economies) | Difference | Diff % | Reason |
|---|---:|---:|---:|---:|---|
| 2015 | \$1,652.43B (2.23% GDP) | \$1,642.6B (2.22% GDP, n=154) | \$9.8B | 0.59% | Non-WB territories (e.g., Taiwan) included in SIPRI `WLD` |
| 2020 | \$1,939.93B (2.29% GDP) | \$1,927.8B (2.29% GDP, n=153) | \$12.1B | 0.62% | Exact % GDP match; zero aggregate double-counting |
| 2023 | \$2,390.34B (2.27% GDP) | \$2,373.9B (2.27% GDP, n=152) | \$16.4B | 0.69% | Exact % GDP match |
| 2024 | \$2,667.01B (2.44% GDP) | \$2,651.6B (2.44% GDP, n=151) | \$15.4B | 0.58% | Exact % GDP match |
| **2025** | **\$2,856.01B (2.48% GDP)** | **\$2,837.59B (2.46% GDP, n=149)** | **\$18.42B** | **0.64%** | Zero double-counting confirmed |

---

## Honest Unresolved Limitations (Cannot Be Automated Without GUI / Auth)
1. **Tableau Desktop 2026.2 GUI Visual Inspection**: XML, calc syntax, schema, and `.twbx` ZIP passed automated verification (`20/20` pytest), **but live visual rendering in Tableau Desktop GUI still requires manual user opening** (also needed to expose interactive filter/parameter cards visually on dashboards).
2. **Public Deployment**: GitHub push, GitHub Pages activation, and Tableau Public upload require user account authentication.
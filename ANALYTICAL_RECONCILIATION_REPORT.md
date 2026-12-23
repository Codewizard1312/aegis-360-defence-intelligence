# ANALYTICAL_RECONCILIATION_REPORT.md — DuckDB vs Tableau V6 Reconciliation

## 1. Dashboard 01 Verified 2025 KPIs (DuckDB Source of Truth)
| KPI | Exact Value | Notes |
|---|---:|---|
| Global Nominal Defence Expenditure (`149` economies) | **`$2,837.59B`** | Official WB/SIPRI `WLD`: **`$2,856.01B`** (`0.64%` gap for non-WB territories like Taiwan) |
| Global Real Defence Expenditure (`2015 USD`, US-CPI/GDP-deflator chained) | **`$2,085.60B`** | 2025 deflator chained via observed US GDP deflator (`+2.801%`) |
| Real YoY Growth (`2024 → 2025`) | **`+4.10%`** | Nominal YoY: **`+7.01%`** |
| Global Defence % of GDP (matched set) | **`2.46%`** | Official WB/SIPRI `WLD`: **`2.48%`** |
| Reporting Economies (milex-reporting) | **`149`** | Down from `154` in 2021; `151` in 2024 |
| Top 10 Global Expenditure Share | **`73.03%`** | `USA #1 ($954.39B)` … `JPN #10 ($62.16B)` |
| India (`#5` globally, 2025) | **`$92.06B`** | `2.30% GDP`, `8.18% govt exp`, `+7.55%` nom YoY, **`+4.62%` real YoY** |

## 2. Extreme Fiscal Balance Outlier Investigated (Dashboard 02)
- **Raw World Bank WDI `GC.NLD.TOTL.GD.ZS` Range**: `min = -22,550.33%`, **`P05 = -8.57%`**, **`Median = -2.01%`**, **`P95 = +5.71%`**, `max = +413,116.4%`.
- **Root Cause Verified Directly in `data/raw/world_bank/wdi_panel_1990_2025.csv`**: **Somalia (`SOM`)** reports extreme IMF GFS / HIPC debt-relief accounting ratios (`2024: +4,131.74%` fiscal balance, `+345,062.8%` debt; `2023: +413,116.4%`).
- **Action**: Raw rows preserved untouched in DuckDB; `WS_06_Budget_Fiscal_Scatter` applies an explicit **`[-30%, +30%]`** quantitative range filter and uses **`year = 2024` (`87` matched countries vs only `19` in `2025`!)**.

## 3. India Budget & Industrial Reconciliation (Dashboard 03)
- **Union Budget BE**: `FY 2024–25: ₹6,21,941 Cr` → `FY 2025–26: ₹6,81,210.27 Cr (+9.53%)` → **`FY 2026–27: ₹7,84,678 Cr (+15.19% BE)`** | Capital Outlay **`₹2,19,306 Cr`**.
- **Series Break Guarded**: `FY 2019–20` (legacy excl. pensions/civil) → `FY 2020–21` (unified 4-demand incl. pensions) has `comparable_yoy_pct = NULL`.
- **Observed Production & Exports**: `FY 2025–26` Production **`₹1,78,000 Cr (+15.58%)`** | Exports **`₹38,424 Cr (+62.66%)`**. Policy targets (`FY 2028–29`: `₹3,00,000 Cr` / `₹50,000 Cr`) tagged `policy_target` and never mixed with actuals.

## 4. Warehouse Data Quality Status (`WS_24_DQ_Matrix`)
- **`27 PASS` | `1 INFO` (structural debt missingness) | `0 FAIL`**
- **`65 / 65` analytical SQL queries PASSED** | **`28 / 28` Pytest checks PASSED** | **`19 / 19` Hyper extracts byte-for-byte identical**.
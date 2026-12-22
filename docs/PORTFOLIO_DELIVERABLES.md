# AEGIS 360 — Enterprise Portfolio Deliverables Compendium

## 1. Executive Summary
AEGIS 360 integrates **8 authoritative public data sources** covering **213 economies (1990–2025)** into a dimensional **DuckDB analytical warehouse** (20 tables, 7 views), validated with **65 analytical SQL queries**, **5 statistical/predictive model families**, a **sensitivity-tested 8-pillar risk framework**, a **Fisher-equation economic stress-testing engine**, **19 native Tableau `.hyper` extracts**, **90 documented Tableau calculated fields**, and a **12-dashboard Tableau 2026.2 workbook (`AEGIS_360.twbx`)**.

Key verified finding: Global military expenditure reached **$2,837.6B nominal ($2,085.6B constant 2015 USD)** in 2025 (**2.46% of GDP**), while India's defence budget rose to **₹7.85 lakh cr (FY 2026–27 BE)** and defence exports scaled from **₹686 cr (FY 2013–14)** to **₹38,424 cr (FY 2025–26)**.

---

## 2. Business & Functional Requirements Summary (BRD / FRD)
- **Stakeholders**: Strategic policy researchers, defence economists, sovereign macro analysts, industrial strategy teams.
- **Core Business Questions**: All 14 questions answered quantitatively via DuckDB views, SQL catalogue (`Q01–Q65`), statistical models, and 12 Tableau dashboards.
- **Functional Requirements**:
  - `FR-01`: Automated legal ingestion with SHA-256 manifest (`src/aegis/ingest.py`).
  - `FR-02`: ISO3 standardization, exclusion of aggregate codes, dual deflation, separate trade methodologies (`src/aegis/etl.py`).
  - `FR-03`: Grain-safe star/constellation schema in DuckDB (`sql/ddl/01_schema.sql`) + PostgreSQL DDL (`sql/postgres/`).
  - `FR-04`: Reproducible 5-family ML/econometric engine (`src/aegis/models.py`).
  - `FR-05`: Configurable YAML risk weights & stress-test scenarios (`config/*.yaml`).
  - `FR-06`: Native `.hyper` extracts + CSV fallback + packaged `.twbx` workbook.
  - `FR-07`: Automated Pytest QA & independent reconciliation (`tests/test_aegis_pipeline.py`).
- **Non-Functional**: Windows / Intel i5 11th Gen / 8 GB RAM / no GPU (<60s full ETL+ML rebuild, zero paid cloud costs, 100% public non-sensitive data).

---

## 3. Data Warehouse ER Diagram & Dictionary

```mermaid
erDiagram
    dim_region ||--o{ dim_country : contains
    dim_country ||--o{ fact_defence_expenditure : reports
    dim_date ||--o{ fact_defence_expenditure : year
    dim_source ||--o{ fact_defence_expenditure : sourced_from
    dim_country ||--o{ fact_macroeconomics : reports
    dim_date ||--o{ fact_macroeconomics : year
    dim_country ||--o{ fact_defence_trade : trades
    dim_country ||--o{ fact_governance : scored
    dim_industry ||--o{ dim_company : classifies
    dim_company ||--o{ fact_industry_revenue : earns
    dim_date ||--o{ fact_geopolitical_risk : year
    dim_country ||--o{ fact_scenarios : simulated
```

| Table | Grain | Key Columns | Rows |
|---|---|---|---|
| `dim_region` | 1 row / region | `region_code` (PK) | 7 |
| `dim_country` | 1 row / ISO3 economy | `country_iso3` (PK), NATO/BRICS/G7/G20 flags | 213 |
| `dim_date` | 1 row / calendar year | `year` (PK, 1990–2035), `india_fy_label` | 46 |
| `dim_indicator` | 1 row / indicator | `indicator_code` (PK) | 20 |
| `dim_currency` | 1 row / currency | `currency_code` (PK) | 10 |
| `dim_source` | 1 row / source | `source_id` (PK), license, URL | 8 |
| `dim_industry` | 1 row / sector | `industry_id` (PK) | 7 |
| `dim_company` | 1 row / contractor | `company_id` (PK), `is_aggregate` | 7 |
| `fact_defence_expenditure` | `(country_iso3, year)` | USD, constant 2015 USD, LCU, % GDP, % govt | 5,923 |
| `fact_macroeconomics` | `(country_iso3, year)` | GDP, CPI, debt, fiscal bal, FX, energy imports | 7,632 |
| `fact_defence_trade` | `(country_iso3, year, source_system)` | SIPRI TIV vs UN Comtrade HS-93 (strictly split) | 4,121 |
| `fact_industry_revenue` | `(company_id, year)` | SIPRI Top 100 aggregate + cited subset | 17 |
| `fact_geopolitical_risk` | `(country_iso3, year)` | Global `WLD` + 44 countries (`GPR`, `GPRT`, `GPRA`) | 1,665 |
| `fact_governance` | `(country_iso3, year)` | WGI v2025/2026 (`GOV_WGI_*.EST` & `PV.SC`) | 5,481 |
| `fact_india_budget` | `(fiscal_year, budget_stage)` | BE FY14-15 to FY26-27 (₹ Cr) | 13 |
| `fact_india_production` | `(fiscal_year, data_status)` | FY13-14 to FY25-26 + FY28-29 policy target | 14 |
| `fact_resource_economics` | commodity-country-type-yr | USGS MCS 2026 production, reserves, NIR % | 3,399 |
| `fact_forecasts` | `(entity_id, metric, model, year)` | 2026–2030 point + 80%/95% PI + MAPE | 325 |
| `fact_scenarios` | `(country_iso3, scenario_id, step)` | 30 countries × 6 scenarios × 5 yrs | 900 |
| `fact_data_quality` | `(table_name, check_name)` | Automated PASS/WARN/FAIL/INFO log | 28 |

---

## 4. Model Cards (All 5 Analytical Families)

### Model 1 — Defence Expenditure Forecasting
- **Method**: Compares `Naive_Drift`, `Holt_Damped` (ETS), and `ARIMA_Log` (AIC-selected `(1,1,0)/(0,1,1)/(1,1,1)/(0,1,0)` on `log1p`).
- **Validation**: Strict chronological 5-year holdout (2021–2025) across 21 entities (Global Aggregate + Top 20 including India).
- **Verified Results**: `ARIMA_Log` won 9 entities (avg MAPE **12.75%**), `Naive_Drift` won 8 (**24.46%**), `Holt_Damped` won 4 (**5.41%**).
- **Uncertainty**: Residual-scaled 80% and 95% intervals widening with horizon $\sqrt{h/2.5}$.

### Model 2 — Macroeconomic Defence Spending Panel Regression
- **Method**: OLS with HC3 heteroskedasticity-robust standard errors; VIF, Breusch-Pagan, Jarque-Bera, Durbin-Watson diagnostics.
- **Verified Results**: Broad Macro `Model_2A` (`N=3,556, R²=0.889`); Fiscal+GPR `Model_2B` (`N=401, R²=0.9187`).
- **Limitation**: Observational associations only — **NOT causal estimates**.

### Model 3 — Country Economic Profile Clustering
- **Method**: Standardized K-Means (`n_init=30`, `random_state=42`) on 7 economic/defence indicators (2021–2025 avg).
- **Verified Results**: Optimal **K=5**, Silhouette **0.3283**, 5-seed ARI stability **0.8266** across 151 countries.
- **Interpretation**: Neutral economic groupings (never military threat labels).

### Model 4 — Defence Expenditure Anomaly Detection
- **Method**: Consensus of country-level Modified Z-score (`|Z| >= 3.5`) AND Isolation Forest (`contamination=0.03`).
- **Verified Results**: **48 consensus anomaly flags** across **4,515** country-year observations (1995–2025).
- **Interpretation**: Flags shifts needing historical/methodological review (NOT misconduct).

### Model 5 — Indian Defence Industrial Growth Scenarios
- **Method**: Transparent small-N log-linear damped trend scenarios (`N=7` production yrs, `N=13` export yrs) rather than overfitting complex ML/ARIMA.
- **Benchmark**: Compared against official FY 2028–29 targets (₹3,00,000 Cr production, ₹50,000 Cr exports).

---

## 5. Risk Methodology Report
8-pillar composite indicator (winsorized 5th–95th percentile scaled 0–100, higher = higher risk; min 4 observed pillars; missing values renormalized, never filled with 0):
- Fiscal Vulnerability (16%), Public Debt Exposure (14%), Inflation Exposure (12%), Growth Volatility (10%), Energy Import Dependency (12%), External Arms/Trade Exposure (10%), Political Instability — inverted WGI `PV.EST` (12%), Geopolitical Risk Trend — Caldara-Iacoviello GPR (14%).
- **Sensitivity (Spearman ρ vs Balanced)**: Equal-weight **0.9872**, Macro/Fiscal-heavy **0.9454**, Geopolitical-heavy **0.9296**.
- **Scored**: **155 / 155 countries** (avg coverage **78.1%**).

---

## 6. Research Findings Report (Answers to Objectives 1–14)
- **30-Year Shift**: Global spending grew from $714.4B nominal ($1,111.1B real 2015 USD) in 1995 to **$2,837.6B ($2,085.6B real)** in 2025.
- **Highest GDP Burden (2025)**: Ukraine (39.56%), Russia (7.50%), Saudi Arabia (6.48%).
- **India**: Rose from $9.75B (1995) to **$92.06B (2025, 2.30% GDP, 8.18% govt exp)**; Union Budget BE reached **₹7.85 lakh cr (FY 2026–27 BE)**; exports jumped >56× since FY 2013–14.
- **Inflation/FX**: 2021–2024 inflation widened nominal vs real spending gaps sharply; 2025 deflator chained from observed US GDP deflator (`+2.80%`).
- **Industry & Trade**: Top 100 reached **$766B (2025)**; USA holds leading share of cumulative SIPRI TIV exports (2015–2025).
- **Critical Minerals**: USGS MCS 2026 highlights multiple strategic minerals at **90–100% U.S. net import reliance** with high single-supplier concentration.
- **Stress Testing (India 2030, Hypothetical)**: Currency depreciation creates the steepest estimated import cost hit (**$6.72B**); recession cuts affordability from **65.99 → 38.94**.

---

## 7. Interview Prep, Resume Bullets, LinkedIn & 3-Minute Demo Script

### Honest Resume Bullet Points (100% Verified Work)
- **Engineered AEGIS 360**, an end-to-end strategic economics & geopolitical risk platform integrating **8 public data sources** (SIPRI via WB WDI, WGI, GPR, USGS MCS 2026, UN Comtrade HS-93, India MoD/PIB) across **213 economies (1990–2025)** into a **20-table DuckDB star/constellation warehouse** with SHA-256 provenance manifests.
- **Authored 65 analytical SQL queries** (CTEs, window functions, `LAG`/`LEAD`, HHI, Pareto, Fisher reconciliation) and **14 automated Pytest QA checks** (`65/65` SQL & `14/14` tests passing; `27 PASS / 0 FAIL` warehouse checks).
- **Built 5 reproducible statistical/ML model families**: chronological-backtest forecasting (`ARIMA_Log`, `Holt_Damped`, `Naive_Drift`), HC3 panel regression (`R²=0.889 / 0.919`), K-Means clustering (`K=5`, `ARI=0.827`), consensus anomaly detection (`48 flags / 4,515 obs`), and small-N India industrial trend scenarios.
- **Designed an 8-pillar composite risk index** (155 countries, Spearman sensitivity `0.930–0.987`) and a **Fisher-equation economic stress-testing engine** (900 country-scenario-year rows), delivering **19 native Tableau `.hyper` extracts**, **90 calculated fields**, and a **12-dashboard packaged workbook (`AEGIS_360.twbx`)**.

### LinkedIn Project Summary
> Just shipped **AEGIS 360** — a zero-cost, enterprise-grade Global Defence, Geopolitical Risk & Strategic Economic Intelligence Platform built with **Tableau 2026.2, DuckDB, Python & SQL**.  
> Unlike conventional retail/sales dashboards, AEGIS 360 unifies 35 years of real public data across 213 economies — SIPRI military expenditure & TIV transfers, World Bank macro/WGI governance, Caldara-Iacoviello GPR, USGS 2026 critical minerals, UN Comtrade HS-93, and India's Union Budget & defence production releases.  
> Highlights: 20-table DuckDB warehouse • 65 analytical SQL queries • 5 ML/econometric model families • 8-pillar sensitivity-tested risk index • Economic stress-testing simulator • 19 native `.hyper` extracts • 12 Tableau dashboards • 14/14 automated Pytest QA checks.  
> Open-source & reproducible — check out the repo here: `<link>`.

### 3-Minute Demo Script
1. **0:00–0:35 (Hook & Architecture)**: Explain why AEGIS 360 moves beyond typical sales dashboards into strategic economics using 8 verified public sources → DuckDB → `.hyper` → Tableau.
2. **0:35–1:15 (Global & India Intelligence)**: Walk through the $2.84T nominal ($2.09T real) 2025 global peak, top spenders, and India's FY14–27 Union Budget & >56× export surge.
3. **1:15–1:55 (Risk, Minerals & Industry)**: Show SIPRI Top 100 ($766B), strict SIPRI TIV vs HS-93 separation, USGS MCS 2026 supplier concentration, and 8-pillar risk uncertainty bars.
4. **1:55–2:35 (Models & Stress Testing)**: Show chronological backtesting (2026–2030 intervals), K-Means clusters (`ARI=0.83`), and India's 2030 hypothetical recession vs FX-depreciation affordability shock.
5. **2:35–3:00 (Engineering Rigor)**: Close with `14/14` pytest, `65/65` SQL checks, SHA-256 manifest, honest limitations, and reproducible one-command refresh (`run_pipeline.ps1`).

### Top 6 Expected Interview Questions (Quick Angles)
1. *Why DuckDB instead of PostgreSQL?* — Zero-cost, columnar OLAP, blazing fast on 8 GB RAM Windows, native Parquet integration (plus Postgres DDL included!).
2. *Why didn't you sum SIPRI TIV and UN Comtrade HS-93?* — TIV is a 1990-USD military volume index; HS-93 is current-USD customs value. Mixing them corrupts every aggregate.
3. *How did you handle 2025 real USD when US CPI index ended in 2024?* — Chained using observed 2025 US GDP deflator ratio (`122.36 / 119.03`) and explicitly documented the methodology.
4. *Why simple trend scenarios for India production instead of ARIMA/XGBoost?* — Only `N=7` unified annual observations; complex ML would overfit and fabricate precision.
5. *How did you avoid double-counting inflation in stress testing?* — Used the exact Fisher equation: `(1 + nominal_def_growth) / (1 + inflation) - 1`.
6. *What does your R²=0.89 regression prove?* — Strong observational association with economic scale (`log GDP`), **not** causation.
# AEGIS 360 — Global Defence, Geopolitical Risk & Strategic Economic Intelligence Platform

![AEGIS 360 Banner](assets/thumbnails/AEGIS_360_GitHub_Banner.png)

[![CI](https://github.com/Codewizard1312/aegis-360-defence-intelligence/actions/workflows/aegis-validation.yml/badge.svg)](https://github.com/Codewizard1312/aegis-360-defence-intelligence/actions)
[![Portfolio](https://img.shields.io/badge/Portfolio-GitHub_Pages-22D3EE)](https://codewizard1312.github.io/aegis-360-defence-intelligence/)
![Tableau](https://img.shields.io/badge/Tableau-2026.2-E97627?logo=tableau)
![DuckDB](https://img.shields.io/badge/Warehouse-DuckDB_2.0-FFF000?logo=duckdb)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python)
![License](https://img.shields.io/badge/License-MIT-10B981)

> **Enterprise-grade, zero-cost, reproducible strategic economics & geopolitical risk analytics platform** powered by a 20-table DuckDB star/constellation warehouse, 5 statistical/ML model families, 65 verified analytical SQL queries, 90 documented Tableau calculated fields, 19 native `.hyper` extracts, and a 12-dashboard Tableau workbook (`tableau/AEGIS_360_FINAL_POLISHED.twbx`).

*Scope & Safety Notice*: Exclusively uses **legally accessible, publicly available, non-sensitive aggregate economic and historical data**. Contains zero classified locations, operational vulnerabilities, tactical intelligence, or fabricated figures. Observed data, derived indicators, model forecasts, and hypothetical scenarios are explicitly separated throughout.

---

## Executive Highlights (100% Verified from Real Pipeline Outputs)

- **Global Defence Spending (2025)**: **$2,837.6B nominal** (**$2,085.6B constant 2015 USD**, US-CPI/GDP-deflator chained), equivalent to **2.46% of global GDP** across **149** reporting economies (official WB/SIPRI `WLD` aggregate: **$2,856.0B**, **0.64%** gap for non-WB entities) — up from **$714.4B nominal / $1,111.1B real in 1995**.
- **Top 5 Economies (2025)**: USA **$954.4B** (3.12% GDP, 33.6% global share), China **$335.5B** (1.72% GDP, 11.8%), Russia **$190.4B** (7.50% GDP, 6.7%), Germany **$113.6B** (2.27% GDP, 4.0%), **India $92.1B** (2.30% GDP, 3.2%).
- **India Strategic Trajectory**: Union Budget Defence BE expanded from **₹2.29 lakh cr (FY 2014–15)** to **₹7.85 lakh cr (FY 2026–27 BE, +15.19% YoY)**; domestic defence production reached **₹1.78 lakh cr (FY 2025–26)** and defence exports climbed from **₹686 cr (FY 2013–14)** to **₹38,424 cr (FY 2025–26)**.
- **Global Arms Industry**: SIPRI Top 100 aggregate arms revenues climbed from **$524B (2019)** to a record **$766B (2025, +7.7% real YoY)**; Indian DPSUs HAL (#48, $4.01B) and BEL (#62, $2.70B) featured among cited Top 100 primes.
- **Arms Trade Concentration (SIPRI TIV, 2015–2025 cumulative)**: Top 5 exporters led by USA (**125,734M TIV**), Russia (**45,535M**), France (**29,742M**), China (**18,185M**), Germany (**18,101M**). Top importers led by Saudi Arabia (**28,859M**), **India (28,585M)**, Qatar (**15,174M**), Ukraine (**15,057M**), Egypt (**13,717M**).
- **Predictive & Risk Modelling**:
  - Forecasting (V2 3-fold rolling-origin CV <=2021 + untouched 2022–2025 final test, 21 entities): mean CV MAPE **8.98%** -> untouched test mean MAPE **21.39%** (peacetime: USA **3.49%**, WLD **5.15%**, IND **8.10%**; wartime shocks: UKR **87.49%**, RUS **39.28%**).
  - Macro Panel Regression (OLS w/ HC3 robust SEs): Broad macro `N=3,556, R²=0.889`; Fiscal+GPR subset `N=401, R²=0.919` (*correlation only, NOT causal*).
  - Country Economic Clustering: **K=5**, Silhouette **0.3283**, multi-seed ARI stability **0.8266**.
  - Anomaly Detection: **48 consensus anomaly flags** across **4,515** country-year observations.
  - Composite Risk Index: **155/155 countries scored** (avg coverage **78.1%**); Spearman rank stability across weighting schemes **0.9296–0.9872**.

---

## Architecture

```mermaid
flowchart LR
    A["Public APIs & Official Releases<br/>(WB WDI/SIPRI, WB WGI, GPR,<br/>USGS MCS 2026, Comtrade HS-93, India MoD/PIB)"] --> B["Python Ingestion<br/>src/aegis/ingest.py<br/>SHA-256 Manifest"]
    B --> C["ETL & Standardization<br/>ISO3, Deflation, Parquet<br/>src/aegis/etl.py"]
    C --> D["DuckDB Warehouse<br/>20 Tables & 7 Views<br/>data/warehouse/aegis360.duckdb"]
    D --> E["65 Analytical SQL Queries<br/>sql/queries/"]
    D --> F["5 Model Families<br/>src/aegis/models.py"]
    D --> G["Risk & Stress-Test Engine<br/>src/aegis/risk_and_scenarios.py"]
    F --> H["19 Native Tableau .hyper Extracts<br/>+ CSV Fallbacks"]
    G --> H
    D --> H
    H --> I["Tableau Workbook (1600x900)<br/>tableau/AEGIS_360_FINAL_POLISHED.twbx<br/>12 Dashboards • 90 Calcs"]
```

---

## Dashboard Preview Gallery

*(Python-rendered analytical companion visuals from the exact DuckDB warehouse — open `tableau/AEGIS_360_FINAL_POLISHED.twbx` in Tableau Desktop 2026.2 for interactive exploration)*

| 01 Global Strategic Command | 02 Indian Defence Intelligence |
|---|---|
| ![Global Command](screenshots/01_global_strategic_command.png) | ![India Intelligence](screenshots/02_india_defence_intelligence.png) |

| 03 GPR, Industry & Arms Trade | 04 Critical Minerals (USGS MCS 2026) |
|---|---|
| ![GPR Industry Trade](screenshots/03_gpr_industry_trade.png) | ![Critical Minerals](screenshots/04_critical_minerals_usgs2026.png) |

| 05 Forecasting & Clustering | 06 Risk & Economic Stress Testing |
|---|---|
| ![Forecasting Clustering](screenshots/05_forecasting_and_clustering.png) | ![Risk Stress](screenshots/06_risk_and_stress_testing.png) |

---

## Quick Start & Reproduction (Windows PowerShell)

```powershell
# 1. Install dependencies (Python 3.11+ tested on 3.14, 8 GB RAM friendly)
pip install -r requirements.txt

# 2. Run full reproducible end-to-end refresh (ingestion -> DuckDB -> models -> Hyper -> TWBX -> pytest)
powershell -ExecutionPolicy Bypass -File scripts/run_pipeline.ps1

# Or rebuild from existing raw downloads offline:
powershell -ExecutionPolicy Bypass -File scripts/run_pipeline.ps1 -SkipIngest
```

### Verification Results
- **Pytest QA & Reconciliation Suite**: `20 / 20 PASSED`
- **Analytical SQL Audit**: `65 / 65 PASSED`
- **Automated Warehouse Data Quality Checks**: `27 PASS`, `1 INFO` (structural debt missingness disclosed), `0 FAIL`
- **Tableau Packaging**: `tableau/AEGIS_360_FINAL_POLISHED.twbx` validated ZIP containing `AEGIS_360.twb` + 19 native `.hyper` extracts

---

## Key Documentation & Deliverables

- [DATA_LICENSES.md](DATA_LICENSES.md) — Source registry, URLs, licensing & manual drop guide
- [docs/PORTFOLIO_DELIVERABLES.md](docs/PORTFOLIO_DELIVERABLES.md) — Executive Summary, BRD, FRD, Data Dictionary, ER Diagram, Model Cards, Risk Methodology, Research Report, Interview Guide, Resume Bullets & 3-Min Demo Script
- [TABLEAU_MANUAL_STEPS.md](TABLEAU_MANUAL_STEPS.md) — Beginner-friendly Tableau Desktop click-by-click validation & enhancement guide
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) — Free GitHub, GitHub Pages & Tableau Public deployment steps
- [FINAL_VALIDATION_REPORT_V2.md](FINAL_VALIDATION_REPORT_V2.md) — Verification matrix, test evidence & honest limitations
- [PROJECT_STATUS.md](PROJECT_STATUS.md) — Phase-by-phase tracker

## Live Tableau Public Link
*Pending user upload — see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) to publish `tableau/AEGIS_360_FINAL_POLISHED.twbx` and insert your verified public URL here.*

## Key Limitations & Disclosures
1. **Constant-USD Deflation**: Real series use US-CPI (chained with observed 2025 US GDP deflator ratio `122.36 / 119.03`), which differs from SIPRI's native LCU-deflation methodology.
2. **Trade Unit Separation**: SIPRI TIV (volume index, 1990 USD prices) and UN Comtrade HS-93 (customs USD) are strictly separated by `source_system` and never summed.
3. **Top 100 Coverage**: Company-level dataset contains verified aggregate totals (2019–2025) plus cited prime/Indian DPSU highlights; full 100-firm spreadsheet can be dropped into `data/raw/manual/`.
4. **Statistical Caution**: Regression outputs show correlations/associations, not causal effects. Composite risk scores are analytical research indicators, not official sovereign ratings or military capability assessments.
5. **Tableau GUI Validation**: `.twb`/`.twbx` XML and `.hyper` extracts passed automated integrity tests; final visual inspection in Tableau Desktop 2026.2 is required prior to Tableau Public publishing.

## Author
**Ayush Bhushan** — Data Analytics & AI Portfolio Project  
LinkedIn: https://www.linkedin.com/in/ayush-bhushan-408174320/ • GitHub: https://github.com/Codewizard1312 • Email: ayushbhushan132004@gmail.com
---
## V2 Audit & Research Reports
- [AUDIT_REPORT_V2.md](AUDIT_REPORT_V2.md) — Full remediation log (10 defects found & fixed)
- [MODEL_VALIDATION_REPORT.md](MODEL_VALIDATION_REPORT.md) — Rolling-origin CV & untouched 2022–2025 test results
- [RESEARCH_FINDINGS.md](RESEARCH_FINDINGS.md) — 16 SQL-backed strategic economic findings
- [INTERVIEW_PREPARATION.md](INTERVIEW_PREPARATION.md) — 3 resume bullets, LinkedIn post, 3-min script & Q&A


---

## Verified Links & Release Status

- **GitHub Repository**: https://github.com/Codewizard1312/aegis-360-defence-intelligence
- **Portfolio Showcase (GitHub Pages)**: https://codewizard1312.github.io/aegis-360-defence-intelligence/
- **Final Tableau Workbook**: `tableau/AEGIS_360_FINAL_POLISHED.twbx` (`2,953,785` bytes, 19 embedded `.hyper` extracts, uniform `1280×720` layout, full-world map bounds, Cyan/Amber India highlight, 13 native descending sorts)
- **Automated Checks**: **`36/36` Pytest PASS** (`tests/test_aegis_pipeline.py`), **`65/65` SQL PASS** (`scripts/audit_sql_65.py`), **`19/19` Hyper API verified**, **`27 PASS / 1 INFO / 0 FAIL`** in `fact_data_quality`.
- **Tableau Public Live Embed**: Pending interactive Tableau Public account sign-in (and local Windows Defender Controlled Folder Access allow-listing for automated `hyperd.exe` GUI screenshot capture — see `TABLEAU_RUNTIME_VALIDATION.md`).
- **LinkedIn Thumbnail**: `assets/thumbnails/AEGIS_360_LinkedIn_Thumbnail.png` (`1200×627`)

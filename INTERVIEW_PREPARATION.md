# INTERVIEW_PREPARATION.md — AEGIS 360 Portfolio Guide

## 3 Strong Verified Resume Bullet Points
1. **Engineered AEGIS 360**, an end-to-end strategic economics & geopolitical risk platform ingesting **8 public sources** (SIPRI via WB WDI, WGI, GPR, USGS MCS 2026, UN Comtrade HS-93, India MoD/PIB) across **213 economies (1990–2025)** into a **20-table DuckDB warehouse** (`40.06s` full rebuild on i5 / 8 GB RAM), validated with **65/65 SQL queries**, **20/20 Pytest QA tests**, and SHA-256 provenance manifests.
2. **Eliminated forecast selection bias and data-integrity breaks** by upgrading univariate time-series evaluation to **3-fold rolling-origin CV (≤2021) + untouched 2022–2025 final test set** (separating `8.98%` CV MAPE from `21.39%` conflict-impacted test MAPE), guarding India's FY 2020–21 Union Budget reporting break, chaining the 2025 US deflator (`\$2,085.6B` real), and reconciling global spend (`\$2,837.59B` vs `\$2,856.01B` WB/SIPRI `WLD`, `0.64%` gap).
3. **Built an interactive 12-dashboard Tableau 2026.2 workbook (`AEGIS_360.twbx`, 2.67 MB)** backed by **19 native `.hyper` extracts**, **90 pure-Tableau calculated fields** (0 SQL `NULLIF` errors, 0 unused datasources), **36 navigation buttons**, **5 actions**, an **8-pillar sensitivity-tested risk index** (155 countries, Spearman `0.930–0.987`), and a **Fisher-equation economic stress-testing engine** (`900` scenario rows).

## Professional LinkedIn Announcement
> Excited to share **AEGIS 360** — an open-source Global Defence, Geopolitical Risk & Strategic Economic Intelligence Platform built with **Tableau 2026.2, DuckDB, Python & SQL** using 100% real, public, non-sensitive data (1990–2025).  
> Instead of another retail/sales dashboard, AEGIS 360 tackles sovereign fiscal burden, inflation-adjusted purchasing power, arms-trade concentration, critical-mineral dependencies (USGS 2026), and India's defence industrial growth — audited end-to-end with **65 SQL queries**, **20/20 Pytest QA checks**, **rolling-origin CV forecasting**, an **8-pillar sensitivity-tested risk index**, and **Fisher-equation economic stress testing**.  
> Repo & documentation: `<your-github-url>` | Tableau Public: `<your-tableau-public-url>` *(pending upload)*.

## 3-Minute Live Demo Script
- **0:00–0:35**: Architecture & why AEGIS 360 stands out (8 public sources → DuckDB 20 tables → 19 native `.hyper` extracts → 12 Tableau dashboards, `40.06s` rebuild on 8 GB RAM).
- **0:35–1:15**: Global & India headline insights (`\$2,837.6B` nominal / `\$2,085.6B` real across 149 economies; 0.64% exact reconciliation vs WB/SIPRI `WLD`; India FY26–27 BE `₹7.85L Cr` + FY20–21 reporting-break guard; exports `>56×` since FY13–14).
- **1:15–1:55**: Trade & Critical Minerals (strict SIPRI TIV vs UN Comtrade HS-93 separation; USGS MCS 2026 supplier concentration; SIPRI Top 100 `\$766B` record).
- **1:55–2:35**: Audit Rigor & Honest ML (why rolling-origin CV revealed `8.98%` pre-2022 CV vs `21.39%` untouched 2022–2025 conflict-shocked test — `USA 3.49%`, `IND 8.10%` vs `UKR 87.49%`; why stress testing fills the gap!).
- **2:35–3:00**: Engineering quality (`20/20` pytest, `65/65` SQL, `0` Tableau syntax defects, `0` unused datasources, `19/19` Hyper parity, zero paid infrastructure).

## Top 8 Technical & Domain Interview Questions
1. *What critical bugs did your own audit catch?* — 13 invalid SQL `NULLIF()` calls in Tableau calcs, 4 unused datasources, single-holdout forecast selection bias, missing 2025 US CPI index (chained via observed US GDP deflator), and India's artificial `+47.80%` FY20–21 reporting-basis break.
2. *Why did untouched test MAPE jump from 8.98% CV to 21.39%?* — Acute 2022+ structural wartime breaks (`UKR 87.49%`, `RUS 39.28%`, `ISR 22.10%`, `DEU 20.27%`), whereas peacetime series stayed accurate (`USA 3.49%`, `WLD 5.15%`, `IND 8.10%`).
3. *Why does your global sum (`\$2,837.59B`) differ slightly from WB/SIPRI `WLD` (`\$2,856.01B`)?* — `0.64%` (`\$18.42B`) reflects non-WB territories (e.g., Taiwan) included in SIPRI's global aggregate; confirms zero double-counting of regional aggregates!
4. *Why separate SIPRI TIV and UN Comtrade HS-93?* — TIV measures volume in 1990-USD prices; HS-93 measures customs USD merchandise value. Summing them is mathematically meaningless.
5. *How did you prevent double-counting inflation in stress testing?* — Used exact Fisher equation: `((1 + g_def) / (1 + inflation)) - 1`.
6. *Why DuckDB instead of Postgres for local analytics?* — Zero-cost embedded columnar OLAP, ~4.8s ETL on 8 GB RAM, native Parquet support; Postgres DDL is still supplied for enterprise deployment.
7. *Why simple trend scenarios for India defence production?* — Only `N=7` unified annual observations; complex ML/ARIMA would overfit and fabricate false confidence.
8. *What does `R² = 0.889` mean in Model 2?* — Observational variance explained largely by economic scale (`log GDP`), **not** a causal policy effect.
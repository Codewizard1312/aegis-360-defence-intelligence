# RESEARCH_FINDINGS.md — 16 Verified Strategic Economic Findings (AEGIS 360)

Every finding below is backed by real public data, reproducible DuckDB SQL (`sql/queries/03_advanced_analytics_65_queries.sql`), and explicit methodological limitations. Zero speculative geopolitical predictions; zero conflation of expenditure with military capability.

---

### Finding 1 — 30-Year Global Defence Expenditure Expansion (Nominal & Real)
- **Question**: How has global defence expenditure changed over the past three decades?
- **Verified Observation**: Across reporting economies, spending climbed from **$714.4B nominal ($1,111.1B constant 2015 USD, 2.32% GDP, 141 spenders)** in 1995 to **$2,837.6B nominal ($2,085.6B constant 2015 USD, 2.46% GDP, 149 spenders)** in 2025 (**+87.7% real over 30 years**). Official WB/SIPRI `WLD` aggregate totals **$2,856.01B (2.48% GDP)** — a **0.64% gap ($18.42B)** attributable to non-WB territories (e.g., Taiwan) included in SIPRI's global total.
- **SQL / Visual**: `Q01`, `Q08`, `Q10` | Dashboard `01 Global Strategic Command Centre` (`WS_02_Global_Trend`)
- **Source**: SIPRI via World Bank WDI (`MS.MIL.XPND.CD`, `NY.GDP.DEFL.ZS`)
- **Limitation**: Constant-2015 USD uses US CPI (chained in 2025 via observed US GDP deflator `+2.801%`), differing from SIPRI's native LCU deflation.
- **Policy Implication**: Post-2021 acceleration reflects structural budget expansion rather than pure inflation.

### Finding 2 — Extreme Global Concentration Among Top Spenders
- **Question**: How concentrated is global defence spending?
- **Verified Observation**: In 2025, the **USA ($954.39B, 33.63%)**, **China ($335.52B, 11.82%)**, **Russia ($190.42B, 6.71%)**, **Germany ($113.59B, 4.00%)**, and **India ($92.06B, 3.24%)** together account for **59.4% of reporting-country global expenditure**.
- **SQL / Visual**: `Q02`, `Q12`, `Q13` | Dashboard `01` (`WS_03_Top_Spenders`)
- **Source**: SIPRI via World Bank WDI (2025)
- **Limitation**: Official exchange-rate USD conversions understate local purchasing power in lower-wage economies.
- **Policy Implication**: Aggregate global shocks are disproportionately driven by fiscal policy decisions in the top 5–10 economies.

### Finding 3 — Economies Bearing the Highest GDP Burden
- **Question**: Which economies allocate the largest share of GDP to defence?
- **Verified Observation**: In 2025, **Ukraine (39.56% GDP, $84.11B)**, **Russia (7.50% GDP, $190.42B)**, and **Saudi Arabia (6.48% GDP, $83.18B)** lead major spenders in GDP share, far above global GDP-weighted average (**2.46%**).
- **SQL / Visual**: `Q03`, `Q23`, `Q24` | Dashboard `02 Defence Budget Intelligence` (`WS_05_Pct_GDP_Rank`)
- **Source**: SIPRI via World Bank WDI (`MS.MIL.XPND.GD.ZS`)
- **Limitation**: Conflict-period GDP contractions amplify percentage-of-GDP ratios independently of budget outlays.
- **Policy Implication**: High GDP-share economies face sharper crowding-out trade-offs with health, education, and capital formation.

### Finding 4 — Divergent Purchasing Power: Nominal vs Real Growth Gaps
- **Question**: How do inflation and exchange rates affect defence purchasing power?
- **Verified Observation**: Between 2020 and 2025, global nominal spending grew **+47.2%** (`$1,927.8B → $2,837.6B`), whereas US-CPI/GDP-deflator real spending rose **+18.1%** (`$1,765.5B → $2,085.6B`) — **inflation absorbed over 60% of nominal headline expansion**.
- **SQL / Visual**: `Q19`, `Q20` | Dashboard `04 Global Defence Economics` (`WS_10_Inflation_Gap`)
- **Source**: World Bank WDI (`FP.CPI.TOTL`, `NY.GDP.DEFL.ZS`, `PA.NUS.FCRF`)
- **Limitation**: Defence-specific procurement inflation often differs from consumer-basket CPI.
- **Policy Implication**: Multi-year procurement budgets evaluated purely in nominal currency systematically overstate real equipment purchasing power.

### Finding 5 — India's 30-Year Macro Defence Trajectory (SIPRI Basis)
- **Question**: How has India's defence expenditure evolved?
- **Verified Observation**: India grew from **$9.75B nominal ($15.17B real, 2.58% GDP, 10.50% govt exp)** in 1995 to **$92.06B nominal ($67.66B real, 2.30% GDP, 8.18% govt exp)** in 2025 — ranking **5th globally** in nominal USD while lowering its relative share of central/general government expenditure.
- **SQL / Visual**: `Q11`, `Q32`, `Q33` | Dashboard `03 Indian Defence Intelligence` (`WS_09_India_Vs_Peers`)
- **Source**: SIPRI via World Bank WDI
- **Limitation**: SIPRI includes defence pensions and paramilitary definitions that differ from India's narrower MoD Service Demand headlines.
- **Policy Implication**: Rapid GDP expansion allowed India to grow absolute defence budgets materially while containing fiscal share.

### Finding 6 — India Union Budget Structural Reporting Break (FY 2020–21)
- **Question**: Are pre-2020 and post-2020 Indian defence budget headline YoY percentages directly comparable?
- **Verified Observation**: No. Legacy pre-FY2020-21 headlines excluded MoD (Civil) & Defence Pensions (`₹3,18,931 Cr` in FY19-20 vs `₹4,71,378 Cr` unified 4-demand BE in FY20-21, an *artificial* **+47.80%** jump). After our audit fix, `comparable_yoy_pct` is set to **NULL** at the break; unified FY2024–25 → FY2026–27 BE grew genuinely from **₹6,21,941 Cr → ₹6,81,210 Cr (+9.53%) → ₹7,84,678 Cr (+15.19%)**.
- **SQL / Visual**: `Q26`, `Q27` | Dashboard `03` (`WS_07_India_Budget_Stack`)
- **Source**: Union Budget of India, PIB, PRS Legislative Research
- **Limitation**: Values represent Budget Estimates (BE), not final audited Actuals.
- **Policy Implication**: Serious fiscal comparisons must align budget scope (4-demand unified vs service-only) before interpreting growth rates.

### Finding 7 — India's Domestic Production & Export Surge
- **Question**: How has India's domestic defence manufacturing evolved?
- **Verified Observation**: Unified domestic production scaled from **₹79,071 Cr (FY19–20)** to **₹1,78,000 Cr (FY25–26, +15.6% YoY; 76% DPSU / 24% private)**. Defence exports expanded **>56×** from **₹686 Cr (FY13–14)** to **₹38,424 Cr (FY25–26, +62.7% YoY; 54.8% DPSU / 45.2% private)**. Official FY2028–29 policy targets sit at **₹3,00,000 Cr** production and **₹50,000 Cr** exports.
- **SQL / Visual**: `Q28`, `Q29`, `Q30`, `Q31` | Dashboard `03` (`WS_08_India_Prod_Exports`, `WS_26_India_Industrial_FC`)
- **Source**: Department of Defence Production (DDP) / PIB official releases
- **Limitation**: Short unified production time series (`N=7`) warrants transparent trend scenarios rather than complex ML.
- **Policy Implication**: Rising private-sector export share (45.2% in FY25–26) signals maturing industrial diversification.

### Finding 8 — Global Arms Industry Revenue Record (SIPRI Top 100)
- **Question**: How concentrated is the global defence industry?
- **Verified Observation**: Combined arms revenues of the SIPRI Top 100 hit **$766B in 2025 (+7.7% real YoY)**, climbing from **$524B (2019)**, **$597B (2022)**, **$632B (2023)**, and **$679B (2024)**. Cited primes include Lockheed Martin (#1, **$68.29B**), RTX (#2, **$46.07B**), BAE Systems (#4, **$37.70B**), Northrop Grumman (#5, **$37.18B**), and Indian DPSUs HAL (#48, **$4.01B**) and BEL (#62, **$2.70B**).
- **SQL / Visual**: `Q34`, `Q35`, `Q36`, `Q37` | Dashboard `06 Defence Industrial Intelligence`
- **Source**: SIPRI Arms Industry Database public press releases
- **Limitation**: Company-level extract contains verified public press-release highlights (`press_release_subset`), not all 100 firms.
- **Policy Implication**: Top 100 revenues equal ~**27% of global military expenditure** (`$766B / $2,838B`), highlighting substantial prime-contractor scale advantages.

### Finding 9 — Extreme Supply Concentration in International Arms Exports (SIPRI TIV)
- **Question**: How concentrated are global major conventional arms transfers?
- **Verified Observation**: Across 2015–2025 cumulative SIPRI TIV exports, **USA (125,734M TIV)** dominates, followed by **Russia (45,535M)**, **France (29,742M)**, **China (18,185M)**, and **Germany (18,101M)**.
- **SQL / Visual**: `Q39`, `Q42` | Dashboard `07 Global Arms Trade Economics` (`WS_16_Arms_Exports_TIV`)
- **Source**: SIPRI Arms Transfers via World Bank WDI (`MS.MIL.XPRT.KD`)
- **Limitation**: **TIV measures delivery volume in 1990-USD constant prices — NOT financial sale price or contract value.**
- **Policy Implication**: High supplier concentration exposes import-dependent economies to export-control and supply-chain lead-time risks.

### Finding 10 — Import Dependency Shift & India's Top Importer Position
- **Question**: How dependent are countries on international defence imports?
- **Verified Observation**: Top 5 cumulative TIV importers (2015–2025) are **Saudi Arabia (28,859M TIV)**, **India (28,585M)**, **Qatar (15,174M)**, **Ukraine (15,057M)**, and **Egypt (13,717M)**.
- **SQL / Visual**: `Q38`, `Q40`, `Q41` | Dashboard `07` (`WS_15_Arms_Imports_TIV`)
- **Source**: SIPRI Arms Transfers via World Bank WDI (`MS.MIL.MPRT.KD`)
- **Limitation**: UN Comtrade HS-93 customs data (`2,104` preview records) is strictly separated and captures only small arms/ammunition merchandise values.
- **Policy Implication**: Sustained import exposure reinforces the fiscal rationale for India's domestic procurement earmarks (`₹1.39L Cr` in FY26–27 BE).

### Finding 11 — Geopolitical Risk & Governance Associations (Non-Causal)
- **Question**: What relationships exist between geopolitical risk, governance, and defence spending?
- **Verified Observation**: In our HC3-robust panel OLS (`Model_2A`, `N=3,556, R²=0.889`; `Model_2B`, `N=401, R²=0.9187`), economic scale (`log GDP`) dominates variance in real spending levels, while governance/GPR enter with modest conditional associations alongside macro controls.
- **SQL / Visual**: `Q44–Q49` | Dashboards `04` (`WS_28_Macro_Regression_Coefs`) & `05` (`WS_11_GPR_Timeline`)
- **Source**: Caldara & Iacoviello GPR, World Bank WGI (`GOV_WGI_*.EST`)
- **Limitation**: Observational correlation only — endogeneity and omitted conflict variables prevent causal claims.
- **Policy Implication**: Long-run fiscal capacity (`GDP`) remains the strongest statistical predictor of sustained defence expenditure levels.

### Finding 12 — Critical Mineral Import Reliance & Single-Supplier Bottlenecks
- **Question**: How do critical mineral dependencies affect industrial economic resilience?
- **Verified Observation**: USGS Mineral Commodity Summaries 2026 identifies multiple aerospace/electronics/battery minerals with **90–100% U.S. net import reliance** and heavy single-supplier shares (>=50% from leading exporters such as China, Brazil, Canada, and South Africa across specific commodities).
- **SQL / Visual**: `Q51`, `Q52`, `Q53`, `Q54` | Dashboard `08 Strategic Resource Intelligence`
- **Source**: USGS MCS 2026 Data Release (DOI: `10.5066/P1WKQ63T`, CC0)
- **Limitation**: U.S. import-reliance figures reflect U.S. market structure; global production rows cover multi-country supply.
- **Policy Implication**: Industrial sovereignty policies must address upstream mineral refining bottlenecks alongside final platform assembly.

### Finding 13 — Neutral Economic Profile Clustering Across 151 Economies
- **Question**: Which structural economic profiles characterize global defence spenders?
- **Verified Observation**: K-Means (`K=5`, Silhouette `0.3283`, 5-seed **ARI stability `0.8266`**) cleanly separates high-income moderate-burden economies, elevated GDP-share economies, high-inflation macro-pressured economies, middle-income diversified economies, and developing lower-income bases.
- **SQL / Visual**: `model3_country_clusters.csv` | Dashboard `11 International Benchmarking` (`WS_23_Country_Clusters`)
- **Source**: Derived from WB WDI / SIPRI / WGI (2021–2025 avg)
- **Limitation**: Median imputation used where energy/fiscal series are sparse (`missing_feature_count` tracked per row).
- **Policy Implication**: Peer benchmarking is most meaningful within comparable fiscal and income clusters.

### Finding 14 — Historical Expenditure Anomalies Require Contextual Review
- **Question**: Which historical country-years exhibit unusual real spending shifts?
- **Verified Observation**: Consensus of Modified Z-score (`|Z|>=3.5`) AND Isolation Forest flags **48 anomaly observations out of 4,515 country-years (1.06%)** between 1995 and 2025.
- **SQL / Visual**: `model4_anomalies.csv` | Dashboard `05` (`WS_25_Anomaly_Flags`)
- **Source**: Derived from SIPRI via WB WDI
- **Limitation**: Statistical outliers reflect acute conflicts, one-time procurement deliveries, FX crises, or accounting reclassifications — **not** evidence of misconduct.
- **Policy Implication**: Automated anomaly screening accelerates analyst triage of revision/shock events.

### Finding 15 — Economic Stress Testing (India 2030 Hypothetical Scenarios)
- **Question**: How would economic shocks affect national defence budget affordability?
- **Verified Observation**: Using the exact Fisher real-growth equation (zero inflation double-counting):
  - **High Growth**: `+3.88%` real growth, `2.10%` GDP share, affordability **`81.37`**
  - **Baseline**: `+1.93%` real growth, `2.30%` GDP share, affordability **`65.99`**
  - **High Inflation**: `-2.30%` real growth, `\$5.32B` import shock, affordability **`61.16`**
  - **Currency Depreciation**: `-0.47%` real growth, **`\$6.72B` import shock**, affordability **`58.25`**
  - **Economic Recession**: `-0.69%` real growth, `2.41%` GDP share, affordability **`38.94`**
- **SQL / Visual**: `Q58`, `Q59`, `Q60`, `Q65` | Dashboard `10 Economic Stress Testing`
- **Source**: Hypothetical simulation anchored to 2025 observed baseline
- **Limitation**: Explicitly **hypothetical** deterministic paths; no dynamic macro feedback loop.
- **Policy Implication**: Recession severely compresses fiscal headroom, while FX depreciation dominates imported-equipment cost exposure.

### Finding 16 — Data Reliability, Structural Missingness & Fragile-State Divergence
- **Question**: How reliable are the underlying data and predictive models?
- **Verified Observation**: Automated warehouse checks pass `27/27` (`0 FAIL`, `1 INFO`). `public_debt_pct_gdp` is structurally unreported in WB WDI for several major economies (disclosed explicitly). For **Burundi (2025)**, SIPRI `% GDP` (`3.24%`) diverges from derived `milex_usd / WB_gdp_usd` (`6.20%`) by `2.96 pp` due to FX/GDP revision timing. Average 8-pillar risk coverage is `78.1%` (`155/155` countries scored, with `coverage_confidence` flags).
- **SQL / Visual**: `Q61–Q64` | Dashboard `12 Data Intelligence and Governance`
- **Source**: `fact_data_quality`, audit logs
- **Limitation**: Forecast accuracy fluctuates sharply for conflict-shocked economies; wide 95% intervals reflect honest uncertainty.
- **Policy Implication**: Transparent coverage badges prevent decision-makers from over-interpreting scores built on sparse fiscal reporting.
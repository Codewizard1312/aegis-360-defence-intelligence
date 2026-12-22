# MODEL_VALIDATION_REPORT.md — Rigorous Evaluation of All 5 Model Families (V2)

**Key V2 Upgrade**: Eliminated V1's single-holdout selection bias in Model 1 by separating **model selection (3-fold rolling-origin CV ≤ 2021)** from **final unbiased out-of-sample evaluation (untouched 2022–2025 test set)**.

---

## Model 1 — Defence Expenditure Forecasting (21 Entities, 2026–2030 Horizon)

- **Protocol**: `rolling_origin_cv_pre2022_untouched_test_2022_2025`
  - Training/validation pool: `1990–2021` (3 expanding origins predicting 3 years ahead).
  - Untouched final test set: `2022–2025` (4 years — evaluated ONCE per entity).
  - Final forecasts (`2026–2030`): Re-fit on full `1990–2025` constant-2015 USD series.
- **Aggregate Metrics**:
  - Mean Pre-2022 Validation CV MAPE: **`8.98%`**
  - Mean Untouched 2022–2025 Final Test MAPE: **`21.39%`** *(honestly higher due to acute 2022+ wartime structural breaks!)*
- **Selected Model Breakdown**:
  - `ARIMA_Log`: 9 wins (mean untouched test MAPE **`26.23%`** — inflated by UKR `87.49%` wartime shock)
  - `Holt_Damped`: 6 wins (mean untouched test MAPE **`13.29%`**)
  - `Naive_Drift`: 6 wins (mean untouched test MAPE **`22.21%`**)
- **Representative Entity Results (Honest Out-of-Sample)**:
  | Entity | Selected Model | Val CV MAPE (≤2021) | Untouched Test MAPE (2022–25) | Test RMSE (\$B 2015) | Structural Context |
  |---|---|---:|---:|---:|---|
  | Global (`WLD`) | `Naive_Drift` | 3.79% | **5.15%** | 131.91 | Stable aggregate diversification |
  | USA (`USA`) | `Holt_Damped` | 4.73% | **3.49%** | 36.38 | Predictable appropriations cycle |
  | India (`IND`) | `Naive_Drift` | 4.98% | **8.10%** | 5.40 | Steady real expansion |
  | France (`FRA`) | `Holt_Damped` | 4.22% | **9.03%** | 4.66 | Multi-year LPM path |
  | UK (`GBR`) | `ARIMA_Log` | 5.08% | **9.82%** | 6.77 | Moderate step-up |
  | China (`CHN`) | `Holt_Damped` | 4.28% | **17.86%** | 43.62 | Real-growth acceleration gap |
  | Germany (`DEU`) | `Holt_Damped` | 7.52% | **20.27%** | 18.98 | Post-2022 *Zeitenwende* shift |
  | Israel (`ISR`) | `Holt_Damped` | 5.11% | **22.10%** | 9.60 | 2023–25 acute conflict surge |
  | Russia (`RUS`) | `Naive_Drift` | 12.40% | **39.28%** | 48.78 | Wartime budget regime break |
  | Ukraine (`UKR`) | `ARIMA_Log` | 15.08% | **87.49%** | 44.14 | Full-scale invasion structural break |

> **Scientific Takeaway**: Peacetime statistical extrapolation works well (`3.5%–9.8%` MAPE), whereas acute geopolitical regime breaks (`UKR`, `RUS`, `ISR`, `DEU`) cannot be anticipated from univariate history — demonstrating why scenario stress testing is essential.

---

## Model 2 — Macroeconomic Defence Spending Panel Regression (OLS + HC3)
- `Model_2A_Broad_Macro`: **`N = 3,556`**, `R² = 0.8890`
- `Model_2B_Fiscal_GPR`: **`N = 401`**, `R² = 0.9187`
- Diagnostics computed & exported (`model2_diagnostics.json`): VIF multicollinearity, Breusch-Pagan heteroskedasticity, Jarque-Bera normality, Durbin-Watson autocorrelation.
- **Caution**: Correlational associations only; **NOT causal effects**.

## Model 3 — Country Economic Profile Clustering (K-Means)
- 151 countries (2021–2025 avg, 7 standardized indicators; missingness count tracked per country).
- Optimal **`K = 5`**, Silhouette = **`0.3277`**, 5-seed Adjusted Rand Index (ARI) stability = **`0.8044`**.
- Labels describe neutral fiscal/economic profiles only (never military threats).

## Model 4 — Defence Expenditure Anomaly Detection
- Dual-method consensus: country-level Modified Z-score (`|Z| >= 3.5`) AND Isolation Forest (`contamination=0.03`, `random_state=42`).
- **4,515** country-year observations (1995–2025): `144` Z-score flags, `136` IsoForest flags, **`48` consensus anomalies**.
- **Threshold Sensitivity Sweep (Consensus Flags)**: `|Z|>=2.5 → 71`, `|Z|>=3.0 → 62`, **`|Z|>=3.5 → 48`**, `|Z|>=4.0 → 42`.
- Anomalies mark historical events/revisions requiring review — **NOT misconduct**.

## Model 5 — Indian Defence Industrial Growth Scenarios
- Transparent small-N damped log-linear trend scenarios (`N=7` unified production yrs; `N=13` export yrs) benchmarked against official FY 2028–29 policy targets (`₹3,00,000 Cr` production, `₹50,000 Cr` exports). Deliberately avoids overfitting ARIMA/XGBoost on 7 rows.
"""AEGIS 360 Advanced Risk Scoring & Economic Stress-Testing Engine.

Note:
- Composite risk scores are transparent analytical research indicators ONLY,
  NOT official sovereign ratings or military readiness assessments.
- Stress-test scenarios are HYPOTHETICAL analytical simulations using the
  exact Fisher equation to avoid double-counting inflation and FX effects.
"""

from __future__ import annotations

import yaml
import duckdb
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .common import (
    CONFIG_DIR, DUCKDB_PATH, MODEL_OUTPUTS_DIR, ensure_dirs, utc_now_iso, write_json,
)


def _norm_winsor(series: pd.Series, q_low: float = 0.05, q_high: float = 0.95, invert: bool = False) -> pd.Series:
    valid = series.dropna()
    if len(valid) < 5:
        return pd.Series(np.nan, index=series.index)
    lo, hi = valid.quantile(q_low), valid.quantile(q_high)
    if hi <= lo:
        return pd.Series(50.0, index=series.index).where(series.notna())
    clipped = series.clip(lo, hi)
    scaled = (clipped - lo) / (hi - lo) * 100.0
    return 100.0 - scaled if invert else scaled


def compute_risk_scores(con: duckdb.DuckDBPyConnection) -> tuple[pd.DataFrame, dict]:
    cfg = yaml.safe_load((CONFIG_DIR / "risk_weights.yaml").read_text(encoding="utf-8"))
    ql = float(cfg["normalization"]["winsor_lower_q"])
    qh = float(cfg["normalization"]["winsor_upper_q"])
    min_pillars = int(cfg["normalization"]["min_observed_pillars"])
    schemes = cfg["weighting_schemes"]

    # Gather 2021-2025 economic, fiscal, trade, governance & GPR metrics per country
    base = con.execute("""
        WITH gdp_vol AS (
            SELECT country_iso3, STDDEV_SAMP(gdp_growth_pct) AS gdp_growth_vol_5y
            FROM fact_macroeconomics
            WHERE year BETWEEN 2021 AND 2025 AND gdp_growth_pct IS NOT NULL
            GROUP BY country_iso3
        ),
        latest_trade AS (
            SELECT country_iso3,
                   AVG(arms_imports_tiv_usd) / 1e6 AS avg_arms_import_tiv_m
            FROM fact_defence_trade
            WHERE source_system = 'SIPRI_TIV' AND year BETWEEN 2021 AND 2025
            GROUP BY country_iso3
        ),
        hs_conc AS (
            SELECT country_iso3, AVG(hs93_top_partner_share) AS hs93_top_partner_share
            FROM fact_defence_trade
            WHERE source_system = 'UN_COMTRADE_HS93'
            GROUP BY country_iso3
        )
        SELECT
            c.country_iso3, c.country_name, c.region_name, c.income_level_name,
            AVG(d.milex_pct_gov_exp) AS def_pct_gov_exp,
            AVG(d.milex_pct_gdp) AS def_pct_gdp,
            AVG(-1.0 * m.fiscal_balance_pct_gdp) AS fiscal_deficit_pct_gdp,
            AVG(m.public_debt_pct_gdp) AS public_debt_pct_gdp,
            AVG(m.cpi_inflation_pct) AS cpi_inflation_pct,
            gv.gdp_growth_vol_5y,
            AVG(m.energy_imports_net_pct) AS energy_imports_net_pct,
            AVG(m.gdp_current_usd) / 1e9 AS avg_gdp_bn,
            tr.avg_arms_import_tiv_m,
            hc.hs93_top_partner_share,
            AVG(v.political_stability_est) AS wgi_political_stability,
            AVG(g.gpr_index_mean) AS gpr_country_index,
            AVG(g.gpr_trend_3y_pct) AS gpr_trend_3y_pct
        FROM dim_country c
        JOIN fact_defence_expenditure d ON c.country_iso3 = d.country_iso3 AND d.year BETWEEN 2021 AND 2025
        LEFT JOIN fact_macroeconomics m ON c.country_iso3 = m.country_iso3 AND d.year = m.year
        LEFT JOIN gdp_vol gv ON c.country_iso3 = gv.country_iso3
        LEFT JOIN latest_trade tr ON c.country_iso3 = tr.country_iso3
        LEFT JOIN hs_conc hc ON c.country_iso3 = hc.country_iso3
        LEFT JOIN fact_governance v ON c.country_iso3 = v.country_iso3 AND d.year = v.year
        LEFT JOIN fact_geopolitical_risk g ON c.country_iso3 = g.country_iso3 AND d.year = g.year
        WHERE d.milex_current_usd IS NOT NULL
        GROUP BY c.country_iso3, c.country_name, c.region_name, c.income_level_name,
                 gv.gdp_growth_vol_5y, tr.avg_arms_import_tiv_m, hc.hs93_top_partner_share
    """).fetchdf()

    base["arms_import_tiv_per_gdp_bn"] = np.where(
        base["avg_gdp_bn"] > 0,
        base["avg_arms_import_tiv_m"] / base["avg_gdp_bn"],
        np.nan,
    )

    # Normalize each pillar 0-100 (higher = higher risk)
    n_gov = _norm_winsor(base["def_pct_gov_exp"], ql, qh)
    n_def = _norm_winsor(base["fiscal_deficit_pct_gdp"], ql, qh)
    base["p_fiscal_vulnerability"] = pd.concat([n_gov, n_def], axis=1).mean(axis=1, skipna=True)
    base["p_public_debt_exposure"] = _norm_winsor(base["public_debt_pct_gdp"], ql, qh)
    base["p_inflation_exposure"] = _norm_winsor(base["cpi_inflation_pct"], ql, qh)
    base["p_growth_volatility"] = _norm_winsor(base["gdp_growth_vol_5y"], ql, qh)
    base["p_energy_dependency"] = _norm_winsor(base["energy_imports_net_pct"], ql, qh)
    n_tiv = _norm_winsor(base["arms_import_tiv_per_gdp_bn"], ql, qh)
    n_hhi = _norm_winsor(base["hs93_top_partner_share"], ql, qh)
    base["p_import_concentration"] = pd.concat([n_tiv, n_hhi], axis=1).mean(axis=1, skipna=True)
    base["p_political_stability"] = _norm_winsor(base["wgi_political_stability"], ql, qh, invert=True)
    n_gpr = _norm_winsor(base["gpr_country_index"], ql, qh)
    n_gprt = _norm_winsor(base["gpr_trend_3y_pct"], ql, qh)
    base["p_geopolitical_risk"] = pd.concat([n_gpr, n_gprt], axis=1).mean(axis=1, skipna=True)

    pillar_cols = {
        "fiscal_vulnerability": "p_fiscal_vulnerability",
        "public_debt_exposure": "p_public_debt_exposure",
        "inflation_exposure": "p_inflation_exposure",
        "growth_volatility": "p_growth_volatility",
        "energy_dependency": "p_energy_dependency",
        "import_concentration": "p_import_concentration",
        "political_stability": "p_political_stability",
        "geopolitical_risk": "p_geopolitical_risk",
    }
    p_list = list(pillar_cols.values())
    base["observed_pillar_count"] = base[p_list].notna().sum(axis=1)
    base["data_coverage_pct"] = (base["observed_pillar_count"] / len(p_list) * 100.0).round(1)

    # Renormalized weighted mean across observed pillars ONLY (never imputes 0 for missing!)
    for sname, weights in schemes.items():
        num = pd.Series(0.0, index=base.index)
        den = pd.Series(0.0, index=base.index)
        for pname, pcol in pillar_cols.items():
            w = float(weights[pname])
            mask = base[pcol].notna()
            num = num + base[pcol].fillna(0.0) * w * mask.astype(float)
            den = den + w * mask.astype(float)
        score = np.where((den > 0) & (base["observed_pillar_count"] >= min_pillars), num / den, np.nan)
        base[f"risk_{sname}"] = np.round(score, 2)

    s_cols = [f"risk_{k}" for k in schemes]
    base["risk_score_balanced"] = base["risk_balanced"]
    base["risk_score_min_scheme"] = base[s_cols].min(axis=1)
    base["risk_score_max_scheme"] = base[s_cols].max(axis=1)
    base["risk_uncertainty_spread"] = (base["risk_score_max_scheme"] - base["risk_score_min_scheme"]).round(2)
    base["risk_tier"] = pd.cut(
        base["risk_score_balanced"],
        bins=[-0.1, 30, 50, 70, 100.1],
        labels=["Low Risk", "Moderate Risk", "Elevated Risk", "High Risk"],
    ).astype(str).replace("nan", "Insufficient Data")
    base["data_status"] = "derived_analytical_index"
    base["coverage_confidence"] = np.where(
        base["data_coverage_pct"] >= 80, "High (>=80%)",
        np.where(base["data_coverage_pct"] >= 60, "Medium (60-79%)", "Limited (<60%)"),
    )
    base["coverage_warning"] = base["data_coverage_pct"] < 62.5
    base["disclaimer"] = "Research indicator only; NOT official rating or military readiness score."

    # Sensitivity Spearman rank correlations vs balanced scheme
    sens = {}
    ref = base.dropna(subset=["risk_balanced"])
    for sname in schemes:
        if sname == "balanced":
            continue
        sub = ref.dropna(subset=[f"risk_{sname}"])
        rho, _ = spearmanr(sub["risk_balanced"], sub[f"risk_{sname}"])
        sens[f"balanced_vs_{sname}_spearman"] = round(float(rho), 4)

    out = base.sort_values("risk_balanced", ascending=False).reset_index(drop=True)
    out.to_csv(MODEL_OUTPUTS_DIR / "risk_composite_scores.csv", index=False)
    diag = {
        "n_countries_total": int(len(out)),
        "n_countries_scored": int(out["risk_balanced"].notna().sum()),
        "avg_coverage_pct": round(float(out["data_coverage_pct"].mean()), 1),
        "sensitivity_spearman": sens,
        "generated_at": utc_now_iso(),
    }
    write_json(MODEL_OUTPUTS_DIR / "risk_sensitivity_diagnostics.json", diag)
    return out, diag


def compute_stress_scenarios(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    cfg = yaml.safe_load((CONFIG_DIR / "scenarios.yaml").read_text(encoding="utf-8"))
    horizon = int(cfg["horizon_years"])
    scenarios = cfg["scenarios"]

    # Base year 2025 for top 30 spenders + India guaranteed
    base_df = con.execute("""
        SELECT
            d.country_iso3, c.country_name, d.year AS base_year,
            d.milex_current_usd, d.milex_pct_gdp, d.milex_pct_gov_exp,
            m.gdp_current_usd, m.gov_revenue_pct_gdp, m.gov_expense_pct_gdp,
            m.interest_pct_revenue
        FROM fact_defence_expenditure d
        JOIN dim_country c ON d.country_iso3 = c.country_iso3
        JOIN fact_macroeconomics m ON d.country_iso3 = m.country_iso3 AND d.year = m.year
        WHERE d.year = 2025 AND d.milex_current_usd > 0 AND m.gdp_current_usd > 0
        ORDER BY d.milex_current_usd DESC
        LIMIT 30
    """).fetchdf()

    rows = []
    for _, br in base_df.iterrows():
        base_gdp = float(br["gdp_current_usd"])
        base_milex = float(br["milex_current_usd"])
        base_yr = int(br["base_year"])
        base_gov_share = float(br["milex_pct_gov_exp"]) if pd.notna(br["milex_pct_gov_exp"]) else (base_milex / (base_gdp * 0.28) * 100.0)
        base_gdp_share = base_milex / base_gdp * 100.0

        for sid, sc in scenarios.items():
            g_gdp = float(sc["nominal_gdp_growth_pct"]) / 100.0
            infl = float(sc["inflation_pct"]) / 100.0
            g_def = float(sc["defence_budget_growth_pct"]) / 100.0
            fx_dep = float(sc["currency_depreciation_pct"]) / 100.0
            g_rev = float(sc["gov_revenue_change_pct"]) / 100.0
            int_bps = float(sc["debt_interest_cost_bps_delta"])
            imp_cost = float(sc["import_cost_change_pct"]) / 100.0
            imp_share = float(sc["import_share_of_procurement_pct"]) / 100.0
            proc_share = float(sc["procurement_share_of_defence_pct"]) / 100.0

            # Exact Fisher equation: real defence growth avoids double-counting inflation
            real_growth_annual = ((1.0 + g_def) / (1.0 + infl) - 1.0) * 100.0

            for step in range(1, horizon + 1):
                proj_gdp = base_gdp * ((1.0 + g_gdp) ** step)
                proj_def_nom = base_milex * ((1.0 + g_def) ** step)
                proj_def_real = proj_def_nom / ((1.0 + infl) ** step)
                def_gdp_share = proj_def_nom / proj_gdp * 100.0
                # Gov exp share adjusts smoothly with revenue trajectory
                gov_exp_share = base_gov_share * (((1.0 + g_def) / max(1.0 + g_rev, 0.5)) ** step)
                # Import cost impact (FX * foreign price combined without double-counting)
                combined_imp_mult = ((1.0 + imp_cost) * (1.0 + fx_dep)) ** step - 1.0
                imp_impact_usd = proj_def_nom * proc_share * imp_share * (combined_imp_mult / (1.0 + combined_imp_mult))
                # Affordability index 0-100 (baseline ~ 65; penalized by rising share & interest bps)
                gdp_share_penalty = (def_gdp_share - base_gdp_share) * 18.0
                rev_headroom_bonus = (g_rev - g_def) * 350.0
                interest_penalty = (int_bps / 100.0) * 6.0
                afford = float(np.clip(65.0 - gdp_share_penalty + rev_headroom_bonus - interest_penalty, 0.0, 100.0))

                rows.append({
                    "country_iso3": br["country_iso3"], "country_name": br["country_name"],
                    "scenario_id": sid, "scenario_label": sc["label"],
                    "base_year": base_yr, "year": base_yr + step, "projection_step": step,
                    "projected_nominal_gdp_usd": round(proj_gdp, 2),
                    "projected_milex_nominal_usd": round(proj_def_nom, 2),
                    "projected_milex_real_usd": round(proj_def_real, 2),
                    "real_milex_growth_pct": round(real_growth_annual, 3),
                    "defence_share_of_gdp_pct": round(def_gdp_share, 3),
                    "gov_exp_share_pct": round(gov_exp_share, 3),
                    "est_import_cost_impact_usd": round(imp_impact_usd, 2),
                    "affordability_index": round(afford, 2),
                    "data_status": "hypothetical_scenario",
                })

    out = pd.DataFrame(rows)
    out.to_csv(MODEL_OUTPUTS_DIR / "stress_test_scenarios.csv", index=False)
    return out


def run_risk_and_scenarios() -> None:
    ensure_dirs()
    print("=== AEGIS 360 Risk & Stress-Testing Engine Started ===")
    con = duckdb.connect(str(DUCKDB_PATH))
    risk_df, rdiag = compute_risk_scores(con)
    print(f"  [OK] Risk scores: {rdiag['n_countries_scored']}/{rdiag['n_countries_total']} scored, avg cov={rdiag['avg_coverage_pct']}%")
    print(f"       Sensitivity Spearman: {rdiag['sensitivity_spearman']}")

    scen_df = compute_stress_scenarios(con)
    con.execute("DELETE FROM fact_scenarios")
    con.register("tmp_sc", scen_df)
    con.execute("INSERT INTO fact_scenarios SELECT * FROM tmp_sc")
    con.unregister("tmp_sc")
    con.close()
    print(f"  [OK] Stress-test scenarios: {len(scen_df)} rows persisted to DuckDB fact_scenarios")


if __name__ == "__main__":
    run_risk_and_scenarios()
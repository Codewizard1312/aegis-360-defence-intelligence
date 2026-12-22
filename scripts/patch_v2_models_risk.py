from pathlib import Path

# 1. Upgrade Model 1 in src/aegis/models.py to rolling-origin validation + untouched 2022-2025 final test set
mp = Path("src/aegis/models.py")
mt = mp.read_text(encoding="utf-8")

old_m1_start = "def run_model_1_forecasting(con: duckdb.DuckDBPyConnection) -> tuple[pd.DataFrame, Dict[str, Any]]:"
old_m1_end = "\n\ndef run_model_2_macro_regression("
i1 = mt.index(old_m1_start)
i2 = mt.index(old_m1_end)

new_m1 = '''def run_model_1_forecasting(con: duckdb.DuckDBPyConnection) -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Rolling-origin CV model selection (pre-2022) + untouched 2022-2025 final test evaluation + 2026-2030 forecasts."""
    top_df = con.execute("""
        SELECT f.country_iso3, c.country_name, SUM(f.milex_current_usd) AS tot
        FROM fact_defence_expenditure f
        JOIN dim_country c ON f.country_iso3 = c.country_iso3
        WHERE f.year = 2025 AND f.milex_current_usd IS NOT NULL
        GROUP BY f.country_iso3, c.country_name
        ORDER BY tot DESC LIMIT 20
    """).fetchdf()
    entities = [("WLD", "Global Aggregate")] + list(zip(top_df["country_iso3"], top_df["country_name"]))
    if not any(e[0] == "IND" for e in entities):
        entities.append(("IND", "India"))

    all_rows, summary_metrics = [], []
    horizon = 5
    final_test_len = 4  # 2022-2025 untouched final test set
    cand_funcs = {"Naive_Drift": _fit_drift, "Holt_Damped": _fit_holt, "ARIMA_Log": _fit_arima}

    for iso3, ename in entities:
        if iso3 == "WLD":
            s_df = con.execute("""
                SELECT year, SUM(milex_constant_2015_usd) / 1e9 AS val
                FROM fact_defence_expenditure
                WHERE milex_constant_2015_usd IS NOT NULL AND year BETWEEN 1990 AND 2025
                GROUP BY year ORDER BY year
            """).fetchdf()
        else:
            s_df = con.execute("""
                SELECT year, milex_constant_2015_usd / 1e9 AS val
                FROM fact_defence_expenditure
                WHERE country_iso3 = ? AND milex_constant_2015_usd IS NOT NULL
                ORDER BY year
            """, [iso3]).fetchdf()

        if len(s_df) < 20:
            continue
        years = s_df["year"].to_numpy()
        vals = s_df["val"].to_numpy(dtype=float)
        last_yr = int(years[-1])

        # Split untouched final test (last 4 years: 2022-2025) from train+val pool (<=2021)
        pool = vals[:-final_test_len]
        final_test = vals[-final_test_len:]

        # Rolling-origin validation strictly INSIDE pool (<=2021): 3 expanding origins predicting 3 steps ahead
        cv_mapes = {m: [] for m in cand_funcs}
        for val_end_offset in (9, 6, 3):  # validation folds inside pool
            if len(pool) - val_end_offset < 10:
                continue
            tr_end = len(pool) - val_end_offset
            tr_fold = pool[:tr_end]
            va_fold = pool[tr_end : tr_end + 3]
            if len(va_fold) < 3:
                continue
            for mname, fn in cand_funcs.items():
                try:
                    pr = fn(tr_fold, 3)
                    cv_mapes[mname].append(_mape(va_fold, pr))
                except Exception:
                    continue

        avg_cv = {m: (float(np.mean(v)) if v else np.inf) for m, v in cv_mapes.items()}
        selected_model = min(avg_cv, key=avg_cv.get)

        # Evaluate EVERY model ONCE on untouched 2022-2025 final test set (selected model = honest out-of-sample error)
        test_scores = {}
        for mname, fn in cand_funcs.items():
            try:
                bt_pred = fn(pool, final_test_len)
                t_mape = _mape(final_test, bt_pred)
                t_rmse = _rmse(final_test, bt_pred)
                resid_sd = float(np.std(final_test - bt_pred, ddof=1)) if len(final_test) > 1 else t_rmse
            except Exception:
                t_mape, t_rmse, resid_sd = np.inf, np.inf, 0.0
            test_scores[mname] = {"mape": t_mape, "rmse": t_rmse, "resid_sd": resid_sd}

        summary_metrics.append({
            "entity_id": iso3, "entity_name": ename, "n_years": int(len(vals)),
            "best_model": selected_model,
            "val_cv_mape_pct": round(avg_cv[selected_model], 2) if np.isfinite(avg_cv[selected_model]) else None,
            "best_mape_pct": round(test_scores[selected_model]["mape"], 2) if np.isfinite(test_scores[selected_model]["mape"]) else None,
            "best_rmse_bn": round(test_scores[selected_model]["rmse"], 2) if np.isfinite(test_scores[selected_model]["rmse"]) else None,
            "holt_mape_pct": round(test_scores["Holt_Damped"]["mape"], 2) if np.isfinite(test_scores["Holt_Damped"]["mape"]) else None,
            "arima_mape_pct": round(test_scores["ARIMA_Log"]["mape"], 2) if np.isfinite(test_scores["ARIMA_Log"]["mape"]) else None,
            "drift_mape_pct": round(test_scores["Naive_Drift"]["mape"], 2) if np.isfinite(test_scores["Naive_Drift"]["mape"]) else None,
            "selection_protocol": "rolling_origin_cv_pre2022_untouched_test_2022_2025",
        })

        for mname, fn in cand_funcs.items():
            try:
                fc = fn(vals, horizon)
            except Exception:
                fc = _fit_drift(vals, horizon)
            ms = test_scores[mname]
            sd_base = max(ms["resid_sd"], float(np.mean(vals[-5:]) * 0.03))
            for h_idx in range(1, horizon + 1):
                scale = np.sqrt(h_idx / 2.5)
                pf = float(fc[h_idx - 1])
                all_rows.append({
                    "entity_id": iso3, "entity_name": ename,
                    "metric_name": "milex_constant_2015_usd_bn",
                    "model_name": mname, "year": last_yr + h_idx,
                    "point_forecast": round(pf, 3),
                    "lower_80": round(max(pf - 1.282 * sd_base * scale, 0.0), 3),
                    "upper_80": round(pf + 1.282 * sd_base * scale, 3),
                    "lower_95": round(max(pf - 1.960 * sd_base * scale, 0.0), 3),
                    "upper_95": round(pf + 1.960 * sd_base * scale, 3),
                    "backtest_mape_pct": round(ms["mape"], 2) if np.isfinite(ms["mape"]) else None,
                    "backtest_rmse": round(ms["rmse"], 3) if np.isfinite(ms["rmse"]) else None,
                    "is_selected_model": mname == selected_model,
                    "data_status": "model_forecast",
                })

    fc_df = pd.DataFrame(all_rows)
    fc_df.to_csv(MODEL_OUTPUTS_DIR / "model1_forecast_metrics.csv", index=False)
    pd.DataFrame(summary_metrics).to_csv(MODEL_OUTPUTS_DIR / "model1_backtest_summary.csv", index=False)
    return fc_df, {
        "entities_modeled": len(summary_metrics),
        "validation_design": "3-fold rolling-origin CV (<=2021) for selection; untouched 2022-2025 final test set",
        "summary": summary_metrics,
    }'''

mt = mt[:i1] + new_m1 + mt[i2:]

# Also add anomaly threshold sensitivity to model 4
old_m4 = '''    df.to_csv(MODEL_OUTPUTS_DIR / "model4_anomalies.csv", index=False)
    return {
        "total_obs": int(len(df)),
        "zscore_flags": int(df["zscore_flag"].sum()),
        "iforest_flags": int(df["iforest_flag"].sum()),
        "consensus_anomalies": int(df["consensus_anomaly"].sum()),
    }'''
new_m4 = '''    df.to_csv(MODEL_OUTPUTS_DIR / "model4_anomalies.csv", index=False)
    sens = {
        f"z_abs_gte_{thr}": int(((df["modified_z_score"].abs() >= thr) & df["iforest_flag"]).sum())
        for thr in (2.5, 3.0, 3.5, 4.0)
    }
    res4 = {
        "total_obs": int(len(df)),
        "zscore_flags": int(df["zscore_flag"].sum()),
        "iforest_flags": int(df["iforest_flag"].sum()),
        "consensus_anomalies": int(df["consensus_anomaly"].sum()),
        "threshold_sensitivity_consensus": sens,
    }
    write_json(MODEL_OUTPUTS_DIR / "model4_diagnostics.json", res4)
    return res4'''
assert old_m4 in mt, "model 4 block not found"
mt = mt.replace(old_m4, new_m4)
mp.write_text(mt, encoding="utf-8")
print("Upgraded models.py with rolling-origin CV + untouched 2022-2025 test + anomaly sensitivity.")

# 2. Upgrade risk_and_scenarios.py with explicit coverage_confidence & coverage_warning
rp = Path("src/aegis/risk_and_scenarios.py")
rt = rp.read_text(encoding="utf-8")
old_r = '    base["disclaimer"] = "Research indicator only; NOT official rating or military readiness score."'
new_r = '''    base["coverage_confidence"] = np.where(
        base["data_coverage_pct"] >= 80, "High (>=80%)",
        np.where(base["data_coverage_pct"] >= 60, "Medium (60-79%)", "Limited (<60%)"),
    )
    base["coverage_warning"] = base["data_coverage_pct"] < 62.5
    base["disclaimer"] = "Research indicator only; NOT official rating or military readiness score."'''
if "coverage_confidence" not in rt:
    assert old_r in rt, "risk disclaimer block not found"
    rt = rt.replace(old_r, new_r)
    rp.write_text(rt, encoding="utf-8")
    print("Upgraded risk_and_scenarios.py with coverage_confidence & coverage_warning.")
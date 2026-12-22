import re, json, duckdb
from pathlib import Path

sql_text = Path("sql/queries/03_advanced_analytics_65_queries.sql").read_text(encoding="utf-8")
blocks = re.split(r"(?=^-- Q\d+:)", sql_text, flags=re.M)
queries = [b.strip() for b in blocks if b.strip().startswith("-- Q")]

con = duckdb.connect("data/warehouse/aegis360.duckdb", read_only=True)
results = []
passed, failed = 0, 0
for b in queries:
    lines = b.splitlines()
    header = lines[0].lstrip("- ").strip()
    qid = header.split(":")[0]
    stmt = "\n".join(l for l in lines[1:] if not l.strip().startswith("--")).strip().rstrip(";")
    try:
        df = con.execute(stmt).fetchdf()
        passed += 1
        results.append({"id": qid, "title": header, "status": "PASS", "rows": len(df), "cols": list(df.columns)})
    except Exception as e:
        failed += 1
        results.append({"id": qid, "title": header, "status": "FAIL", "error": str(e)})
        print(f"[FAIL] {header}\n   {e}")

print(f"SQL Audit: {passed}/{len(queries)} PASSED, {failed} FAILED")

# Print key verified research findings for documentation accuracy
print("\n=== VERIFIED HEADLINE FINDINGS ===")
for label, q in [
    ("Global 1995 vs 2025", "SELECT year, ROUND(global_milex_current_bn,1) AS nom_bn, ROUND(global_milex_const2015_bn,1) AS real15_bn, ROUND(global_milex_pct_gdp,2) AS pct_gdp, reporting_countries FROM vw_global_annual_summary WHERE year IN (1995,2000,2010,2015,2020,2021,2022,2023,2024,2025) ORDER BY year"),
    ("Top 10 Spenders 2025", "SELECT country_iso3, country_name, ROUND(milex_current_usd_bn,2) AS bn, ROUND(milex_pct_gdp,2) AS pct_gdp, ROUND(global_share_pct,2) AS shr FROM vw_country_year_master WHERE year=2025 AND milex_current_usd IS NOT NULL ORDER BY milex_current_usd DESC LIMIT 10"),
    ("India 2015-2025", "SELECT year, ROUND(milex_current_usd_bn,2) AS usd_bn, ROUND(milex_constant_2015_usd_bn,2) AS real15_bn, ROUND(milex_pct_gdp,2) AS pct_gdp, ROUND(milex_pct_gov_exp,2) AS pct_gov FROM vw_country_year_master WHERE country_iso3='IND' AND year IN (1995,2005,2015,2020,2023,2024,2025) ORDER BY year"),
    ("Top 5 Arms Exporters 2015-2025 TIV", "SELECT country_iso3, country_name, ROUND(SUM(arms_exports_tiv_m),0) AS tiv_m FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2015 AND 2025 GROUP BY 1,2 ORDER BY tiv_m DESC LIMIT 5"),
    ("Top 5 Arms Importers 2015-2025 TIV", "SELECT country_iso3, country_name, ROUND(SUM(arms_imports_tiv_m),0) AS tiv_m FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2015 AND 2025 GROUP BY 1,2 ORDER BY tiv_m DESC LIMIT 5"),
    ("Forecast Model Wins", "SELECT model_name, COUNT(*) AS wins, ROUND(AVG(backtest_mape_pct),2) AS avg_mape FROM (SELECT DISTINCT entity_id, model_name, backtest_mape_pct FROM fact_forecasts WHERE metric_name='milex_constant_2015_usd_bn' AND is_selected_model=TRUE) GROUP BY model_name"),
    ("India Stress 2030", "SELECT scenario_label, ROUND(real_milex_growth_pct,2) AS real_g, ROUND(defence_share_of_gdp_pct,2) AS def_gdp, ROUND(est_import_cost_impact_usd/1e9,2) AS imp_bn, affordability_index FROM fact_scenarios WHERE country_iso3='IND' AND projection_step=5 ORDER BY affordability_index DESC"),
    ("Data Quality Status", "SELECT status, COUNT(*) AS cnt FROM fact_data_quality GROUP BY status ORDER BY status"),
]:
    print(f"\n--- {label} ---")
    print(con.execute(q).fetchdf().to_string(index=False))

Path("reports/sql_query_execution_report.json").write_text(json.dumps({"total": len(queries), "passed": passed, "failed": failed, "results": results}, indent=2), encoding="utf-8")
con.close()
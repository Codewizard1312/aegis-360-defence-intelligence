from pathlib import Path

# 1. Update sql/ddl/01_schema.sql for fact_india_budget series-break columns
sp = Path("sql/ddl/01_schema.sql")
st = sp.read_text(encoding="utf-8")
if "reporting_basis" not in st:
    st = st.replace(
        "    yoy_total_growth_pct        DOUBLE,\n",
        "    yoy_total_growth_pct        DOUBLE,\n    reporting_basis             VARCHAR,\n    comparable_yoy_pct          DOUBLE,\n",
    )
    sp.write_text(st, encoding="utf-8")
    # Sync Postgres DDL too
    pg = st.replace("CREATE OR REPLACE TABLE", "CREATE TABLE IF NOT EXISTS").replace(" DOUBLE", " DOUBLE PRECISION").replace(" VARCHAR", " TEXT")
    Path("sql/postgres/01_schema_postgres.sql").write_text("-- Optional PostgreSQL-compatible schema for AEGIS 360\n" + pg, encoding="utf-8")
    print("Updated DuckDB & Postgres DDL with reporting_basis & comparable_yoy_pct.")

# 2. Update src/aegis/etl.py to populate reporting_basis & comparable_yoy_pct (NULL at FY2020-21 break)
ep = Path("src/aegis/etl.py")
et = ep.read_text(encoding="utf-8")
if "reporting_basis" not in et:
    old = '    ib["yoy_total_growth_pct"] = ib["total_defence_inr_cr"].pct_change(fill_method=None) * 100.0\n    ib["source_id"] = "INDIA_MOD_PIB"'
    new = '''    ib["yoy_total_growth_pct"] = ib["total_defence_inr_cr"].pct_change(fill_method=None) * 100.0
    ib["reporting_basis"] = np.where(ib["calendar_year"] >= 2020, "unified_4_demand_incl_pensions", "legacy_excl_pensions_civil")
    ib["comparable_yoy_pct"] = np.where(
        ib["reporting_basis"] == ib["reporting_basis"].shift(1),
        ib["yoy_total_growth_pct"],
        np.nan,
    )
    ib["source_id"] = "INDIA_MOD_PIB"'''
    assert old in et, "india_budget block not found in etl.py"
    et = et.replace(old, new)
    ep.write_text(et, encoding="utf-8")
    print("Updated etl.py with series-break-safe comparable_yoy_pct.")

# 3. Update sql/views/02_analytical_views.sql for matched GDP % & explicit milex_reporting_countries
vp = Path("sql/views/02_analytical_views.sql")
vt = vp.read_text(encoding="utf-8")
old_v = '''CREATE OR REPLACE VIEW vw_global_annual_summary AS
SELECT
    d.year,
    COUNT(DISTINCT d.country_iso3) AS reporting_countries,
    SUM(d.milex_current_usd) / 1e9 AS global_milex_current_bn,
    SUM(d.milex_constant_2015_usd) / 1e9 AS global_milex_const2015_bn,
    SUM(d.milex_current_usd) / NULLIF(SUM(m.gdp_current_usd), 0) * 100.0 AS global_milex_pct_gdp,'''
new_v = '''CREATE OR REPLACE VIEW vw_global_annual_summary AS
SELECT
    d.year,
    COUNT(DISTINCT CASE WHEN d.milex_current_usd IS NOT NULL THEN d.country_iso3 END) AS reporting_countries,
    COUNT(DISTINCT d.country_iso3) AS total_panel_countries,
    SUM(d.milex_current_usd) / 1e9 AS global_milex_current_bn,
    SUM(d.milex_constant_2015_usd) / 1e9 AS global_milex_const2015_bn,
    SUM(CASE WHEN m.gdp_current_usd IS NOT NULL THEN d.milex_current_usd END) / NULLIF(SUM(CASE WHEN d.milex_current_usd IS NOT NULL THEN m.gdp_current_usd END), 0) * 100.0 AS global_milex_pct_gdp,'''
if "total_panel_countries" not in vt:
    assert old_v in vt, "vw_global_annual_summary block not found"
    vt = vt.replace(old_v, new_v)
    vp.write_text(vt, encoding="utf-8")
    print("Updated vw_global_annual_summary for matched numerator/denominator & milex-only count.")
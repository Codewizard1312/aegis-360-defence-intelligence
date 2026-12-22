import json, re, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import duckdb
import pandas as pd
from tableauhyperapi import Connection, HyperProcess, Telemetry

ROOT = Path(".")
DB = duckdb.connect(str(ROOT / "data/warehouse/aegis360.duckdb"), read_only=True)

print("=== 1. HYPER EXTRACT DEEP INSPECTION (ALL 19) ===")
hyper_dir = ROOT / "tableau/extracts"
hyper_files = sorted(hyper_dir.glob("*.hyper"))
hyper_report = []
with HyperProcess(telemetry=Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_dir": str(hyper_dir)}) as hyper:
    for hp in hyper_files:
        name = hp.stem
        size_kb = hp.stat().st_size / 1024
        csv_p = ROOT / "data/tableau_csv" / f"{name}.csv"
        csv_df = pd.read_csv(csv_p) if csv_p.exists() else None
        with Connection(endpoint=hyper.endpoint, database=str(hp)) as conn:
            tbls = conn.catalog.get_table_names("Extract")
            tname = tbls[0]
            h_rows = conn.execute_scalar_query(f"SELECT COUNT(*) FROM {tname}")
            tdef = conn.catalog.get_table_definition(tname)
            h_cols = len(tdef.columns)
        c_rows = len(csv_df) if csv_df is not None else -1
        c_cols = len(csv_df.columns) if csv_df is not None else -1
        match = (h_rows == c_rows and h_cols == c_cols)
        hyper_report.append({
            "extract": name, "size_kb": round(size_kb, 1), "hyper_table": str(tname),
            "hyper_rows": h_rows, "hyper_cols": h_cols, "csv_rows": c_rows, "csv_cols": c_cols, "parity": match
        })
        flag = "OK" if match else "MISMATCH"
        print(f"  [{flag:8s}] {name:30s} {size_kb:7.1f} KB | rows={h_rows:5d} (csv={c_rows:5d}) | cols={h_cols:2d} | {tname}")

print("\n=== 2. TABLEAU CALCULATED FIELD SYNTAX AUDIT (90 CALCS) ===")
calcs = json.loads((ROOT / "tableau/specs/calculated_fields_catalogue.json").read_text(encoding="utf-8"))
bad_funcs = ["NULLIF(", "COALESCE(", "STDDEV_SAMP(", "ROW_NUMBER(", "DENSE_RANK(", "LAG(", "LEAD("]
calc_issues = []
for c in calcs:
    f = c["formula"]
    found = [bf for bf in bad_funcs if bf in f.upper()]
    if found:
        calc_issues.append((c["caption"], c["internal_name"], found, f))
    # Check bracket balance
    if f.count("[") != f.count("]") or f.count("(") != f.count(")"):
        calc_issues.append((c["caption"], c["internal_name"], ["UNBALANCED_BRACKETS"], f))
print(f"  Found {len(calc_issues)} Tableau formula syntax defects:")
for ci in calc_issues:
    print(f"    [DEFECT] {ci[1]:30s} -> {ci[2]} | {ci[3][:85]}")

print("\n=== 3. TWB / TWBX XML & REFERENCE AUDIT ===")
twb_txt = (ROOT / "tableau/AEGIS_360.twb").read_text(encoding="utf-8")
abs_paths = re.findall(r'[A-Za-z]:\\[^"\'<>]+', twb_txt)
print(f"  Absolute Windows paths in TWB: {len(abs_paths)}")
root_el = ET.fromstring(twb_txt)
dss = root_el.findall("./datasources/datasource")
ws_count = len(root_el.findall("./worksheets/worksheet"))
db_count = len(root_el.findall("./dashboards/dashboard"))
print(f"  Datasources: {len(dss)} (incl. Parameters) | Worksheets: {ws_count} | Dashboards: {db_count}")
used_ds = set()
for ws in root_el.findall("./worksheets/worksheet"):
    for d in ws.findall("./table/view/datasources/datasource"):
        used_ds.add(d.attrib.get("name"))
all_ds = {d.attrib.get("name") for d in dss if d.attrib.get("name") != "Parameters"}
unused_ds = sorted(all_ds - used_ds)
print(f"  Unused datasources (not on any worksheet): {unused_ds}")

# Check how many dashboards have navigation buttons or parameter controls
nav_zones = len(root_el.findall(".//zone[@type-v2='dashboard-object']"))
param_zones = len(root_el.findall(".//zone[@mode='compact']")) + len(root_el.findall(".//zone[@param='[Parameters]']"))
print(f"  Navigation button zones: {nav_zones} | Filter/Parameter UI zones: {param_zones}")
print(f"  Actions count: {len(root_el.findall('./actions/action'))}")

print("\n=== 4. DATA ACCURACY & BREAKS AUDIT ===")
print("  4a. Global share sum check (should be ~100.0%):")
print(DB.execute("SELECT year, COUNT(*) AS n, ROUND(SUM(global_share_pct), 4) AS share_sum FROM fact_defence_expenditure WHERE milex_current_usd IS NOT NULL AND year IN (1995,2000,2010,2015,2020,2021,2024,2025) GROUP BY year ORDER BY year").fetchdf().to_string(index=False))

print("\n  4b. Reporting count drop 2020 -> 2021 (MISSING countries check):")
miss21 = DB.execute("""
    SELECT DISTINCT d20.country_iso3, c.country_name, ROUND(d20.milex_current_usd/1e9, 2) AS spend_2020_bn
    FROM fact_defence_expenditure d20
    JOIN dim_country c ON d20.country_iso3 = c.country_iso3
    LEFT JOIN fact_defence_expenditure d21 ON d20.country_iso3 = d21.country_iso3 AND d21.year = 2021 AND d21.milex_current_usd IS NOT NULL
    WHERE d20.year = 2020 AND d20.milex_current_usd IS NOT NULL AND d21.country_iso3 IS NULL
    ORDER BY spend_2020_bn DESC LIMIT 12
""").fetchdf()
print(miss21.to_string(index=False))

print("\n  4c. India Union Budget series break (FY19-20 -> FY20-21):")
print(DB.execute("SELECT fiscal_year, total_defence_inr_cr, capital_outlay_inr_cr, defence_pensions_inr_cr, ROUND(yoy_total_growth_pct, 2) AS yoy_pct, data_status FROM fact_india_budget WHERE fiscal_year IN ('2018-19','2019-20','2020-21','2021-22','2024-25','2025-26','2026-27') ORDER BY calendar_year").fetchdf().to_string(index=False))

print("\n  4d. Check SIPRI % GDP vs derived (milex_usd / gdp_usd * 100) outliers (>1 pp diff):")
outliers = DB.execute("""
    SELECT d.country_iso3, c.country_name, d.year, ROUND(d.milex_pct_gdp, 2) AS sipri_pct,
           ROUND(d.milex_current_usd / NULLIF(m.gdp_current_usd,0) * 100, 2) AS derived_pct,
           ROUND(ABS(d.milex_pct_gdp - d.milex_current_usd / NULLIF(m.gdp_current_usd,0) * 100), 2) AS diff_pp
    FROM fact_defence_expenditure d
    JOIN fact_macroeconomics m ON d.country_iso3=m.country_iso3 AND d.year=m.year
    JOIN dim_country c ON d.country_iso3=c.country_iso3
    WHERE d.year = 2025 AND d.milex_pct_gdp IS NOT NULL AND m.gdp_current_usd > 0
    ORDER BY diff_pp DESC LIMIT 10
""").fetchdf()
print(outliers.to_string(index=False))

print("\n  4e. Check global_summary join fanout or missing WB GDP:")
print(DB.execute("""
    SELECT d.year, COUNT(*) AS def_rows, SUM(CASE WHEN m.gdp_current_usd IS NULL THEN 1 ELSE 0 END) AS missing_gdp_rows,
           ROUND(SUM(d.milex_current_usd)/1e9, 1) AS total_milex_bn,
           ROUND(SUM(CASE WHEN m.gdp_current_usd IS NOT NULL THEN d.milex_current_usd ELSE 0 END)/NULLIF(SUM(m.gdp_current_usd),0)*100, 3) AS matched_pct_gdp,
           ROUND(SUM(d.milex_current_usd)/NULLIF(SUM(m.gdp_current_usd),0)*100, 3) AS raw_pct_gdp
    FROM fact_defence_expenditure d
    LEFT JOIN fact_macroeconomics m ON d.country_iso3=m.country_iso3 AND d.year=m.year
    WHERE d.year IN (2020, 2023, 2024, 2025) AND d.milex_current_usd IS NOT NULL
    GROUP BY d.year ORDER BY d.year
""").fetchdf().to_string(index=False))

Path("reports/deep_audit_v2_data.json").write_text(json.dumps({
    "hyper_extracts": hyper_report,
    "calc_issues_count": len(calc_issues),
    "calc_issues": [{"caption": x[0], "name": x[1], "issues": x[2], "formula": x[3]} for x in calc_issues],
    "unused_datasources": unused_ds,
    "abs_paths_in_twb": len(abs_paths),
    "nav_zones": nav_zones,
    "param_zones": param_zones,
}, indent=2), encoding="utf-8")
DB.close()
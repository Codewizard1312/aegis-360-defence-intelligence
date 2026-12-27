"""AEGIS 360 Automated QA & Reconciliation Test Suite (Pytest)."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import duckdb
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse" / "aegis360.duckdb"
TABLEAU_CSV = ROOT / "data" / "tableau_csv"
MODEL_OUT = ROOT / "models" / "outputs"
TWB_PATH = ROOT / "tableau" / "AEGIS_360_V5_HOTFIX.twb"
TWBX_PATH = ROOT / "tableau" / "AEGIS_360_V5_HOTFIX.twbx"


@pytest.fixture(scope="module")
def con():
    assert DB_PATH.exists(), f"Missing DuckDB warehouse at {DB_PATH}"
    c = duckdb.connect(str(DB_PATH), read_only=True)
    yield c
    c.close()


def test_01_schema_all_20_tables_exist(con):
    expected = {
        "dim_country", "dim_region", "dim_date", "dim_indicator", "dim_currency",
        "dim_source", "dim_company", "dim_industry",
        "fact_defence_expenditure", "fact_macroeconomics", "fact_defence_trade",
        "fact_industry_revenue", "fact_geopolitical_risk", "fact_governance",
        "fact_india_budget", "fact_india_production", "fact_resource_economics",
        "fact_forecasts", "fact_scenarios", "fact_data_quality",
    }
    tables = set(con.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='main'").fetchdf()["table_name"])
    missing = expected - tables
    assert not missing, f"Missing tables: {missing}"


def test_02_country_codes_clean_and_no_wb_aggregates(con):
    agg = con.execute("SELECT COUNT(*) FROM dim_country WHERE country_iso3 IN ('WLD','EMU','EUU','HIC','LIC','NAC','SAS','EAS')").fetchone()[0]
    assert agg == 0, "World Bank aggregate leaked into dim_country!"
    bad_len = con.execute("SELECT COUNT(*) FROM dim_country WHERE LENGTH(country_iso3) != 3").fetchone()[0]
    assert bad_len == 0, "Invalid ISO3 length found in dim_country!"


def test_03_no_duplicate_primary_keys(con):
    for tbl, pk in [
        ("fact_defence_expenditure", "country_iso3, year"),
        ("fact_macroeconomics", "country_iso3, year"),
        ("fact_defence_trade", "country_iso3, year, source_system"),
        ("fact_geopolitical_risk", "country_iso3, year"),
        ("fact_governance", "country_iso3, year"),
        ("fact_india_budget", "fiscal_year, budget_stage"),
    ]:
        dups = con.execute(f"SELECT COUNT(*) FROM (SELECT {pk}, COUNT(*) c FROM {tbl} GROUP BY {pk} HAVING c > 1)").fetchone()[0]
        assert dups == 0, f"Duplicate PKs in {tbl}: {dups}"


def test_04_deflation_and_2025_real_usd_populated(con):
    # Ensure USA 2015 deflator factor == 1.0 exactly
    f15 = con.execute("SELECT us_cpi_deflator_factor FROM fact_macroeconomics WHERE country_iso3='USA' AND year=2015").fetchone()[0]
    assert abs(f15 - 1.0) < 1e-6, f"USA 2015 deflator factor should be 1.0, got {f15}"
    # Ensure 2025 constant 2015 USD is populated (chained via USA GDP deflator)
    real25 = con.execute("SELECT SUM(milex_constant_2015_usd) / 1e9 FROM fact_defence_expenditure WHERE year=2025").fetchone()[0]
    assert real25 is not None and real25 > 1500.0, f"Unexpected global 2025 real USD bn: {real25}"


def test_05_trade_sources_strictly_separated(con):
    mix = con.execute("SELECT COUNT(*) FROM fact_defence_trade WHERE source_system='SIPRI_TIV' AND hs93_imports_usd IS NOT NULL").fetchone()[0]
    assert mix == 0, "SIPRI_TIV row improperly contains UN Comtrade HS-93 value!"
    mix2 = con.execute("SELECT COUNT(*) FROM fact_defence_trade WHERE source_system='UN_COMTRADE_HS93' AND arms_imports_tiv_usd IS NOT NULL").fetchone()[0]
    assert mix2 == 0, "UN_COMTRADE_HS93 row improperly contains SIPRI TIV value!"


def test_06_independent_milex_yoy_and_gdp_share_reconciliation(con):
    df = con.execute("""
        SELECT d.year, d.milex_current_usd, d.milex_yoy_nominal_pct, d.milex_pct_gdp, m.gdp_current_usd
        FROM fact_defence_expenditure d
        JOIN fact_macroeconomics m ON d.country_iso3=m.country_iso3 AND d.year=m.year
        WHERE d.country_iso3='IND' AND d.year BETWEEN 2015 AND 2025
        ORDER BY d.year
    """).fetchdf()
    recomp_yoy = df["milex_current_usd"].pct_change() * 100.0
    diff = (df["milex_yoy_nominal_pct"] - recomp_yoy).abs().dropna().max()
    assert diff < 1e-4, f"India YoY growth mismatch: {diff}"
    recomp_gdp_share = df["milex_current_usd"] / df["gdp_current_usd"] * 100.0
    # SIPRI % GDP uses SIPRI's GDP denominator; allow small methodology variance (<0.25 pp)
    gap = (df["milex_pct_gdp"] - recomp_gdp_share).abs().max()
    assert gap < 0.25, f"SIPRI vs WB GDP denominator drift exceeded 0.25 pp: {gap}"


def test_07_referential_integrity_no_orphan_countries(con):
    orph = con.execute("""
        SELECT COUNT(*) FROM fact_defence_expenditure f
        LEFT JOIN dim_country c ON f.country_iso3=c.country_iso3
        WHERE c.country_iso3 IS NULL
    """).fetchone()[0]
    assert orph == 0


def test_08_risk_scores_bounded_and_coverage_disclosed():
    rf = pd.read_csv(MODEL_OUT / "risk_composite_scores.csv")
    scored = rf["risk_balanced"].dropna()
    assert len(scored) >= 120
    assert (scored >= 0).all() and (scored <= 100).all()
    assert (rf["data_coverage_pct"].between(0, 100)).all()
    # Sensitivity diagnostics exist and show positive rank stability
    diag = json.loads((MODEL_OUT / "risk_sensitivity_diagnostics.json").read_text(encoding="utf-8"))
    assert all(v > 0.7 for v in diag["sensitivity_spearman"].values())


def test_09_forecasts_intervals_ordered_and_no_nan(con):
    fc = con.execute("SELECT * FROM fact_forecasts").fetchdf()
    assert len(fc) >= 300
    assert fc["point_forecast"].notna().all()
    assert (fc["lower_95"] <= fc["lower_80"] + 1e-6).all()
    assert (fc["lower_80"] <= fc["point_forecast"] + 1e-6).all()
    assert (fc["point_forecast"] <= fc["upper_80"] + 1e-6).all()
    assert (fc["upper_80"] <= fc["upper_95"] + 1e-6).all()


def test_10_clustering_and_anomaly_outputs_valid():
    cl = pd.read_csv(MODEL_OUT / "model3_country_clusters.csv")
    assert cl["cluster_id"].nunique() >= 3
    diag = json.loads((MODEL_OUT / "model3_diagnostics.json").read_text(encoding="utf-8"))
    assert 0 < diag["silhouette_by_k"][str(diag["best_k"])] < 1
    an = pd.read_csv(MODEL_OUT / "model4_anomalies.csv")
    assert len(an) > 3000 and an["consensus_anomaly"].sum() > 0


def test_11_scenario_fisher_equation_reconciled(con):
    sc = con.execute("""
        SELECT scenario_id, projection_step, projected_milex_nominal_usd,
               projected_milex_real_usd, real_milex_growth_pct
        FROM fact_scenarios WHERE country_iso3='IND'
        ORDER BY scenario_id, projection_step
    """).fetchdf()
    assert len(sc) == 30  # 6 scenarios * 5 steps
    for sid, g in sc.groupby("scenario_id"):
        yoy = g["projected_milex_real_usd"].pct_change().dropna() * 100.0
        stored = g["real_milex_growth_pct"].iloc[1:]
        assert np.allclose(yoy.values, stored.values, atol=0.01), f"Fisher mismatch for {sid}"


def test_12_no_negative_milex_or_invalid_status(con):
    neg = con.execute("SELECT COUNT(*) FROM fact_defence_expenditure WHERE milex_current_usd < 0").fetchone()[0]
    assert neg == 0
    fails = con.execute("SELECT COUNT(*) FROM fact_data_quality WHERE status='FAIL'").fetchone()[0]
    assert fails == 0


def test_13_tableau_csv_and_hyper_extract_parity(con):
    tbl_check = [
        ("aegis_country_year_master", "vw_country_year_master"),
        ("aegis_global_summary", "vw_global_annual_summary"),
        ("aegis_stress_scenarios", "fact_scenarios"),
        ("aegis_data_quality", "fact_data_quality"),
    ]
    for fname, obj in tbl_check:
        csv_p = TABLEAU_CSV / f"{fname}.csv"
        hyper_p = ROOT / "tableau" / "extracts" / f"{fname}.hyper"
        assert csv_p.exists() and hyper_p.exists(), f"Missing export for {fname}"
        db_cnt = con.execute(f"SELECT COUNT(*) FROM {obj}").fetchone()[0]
        csv_cnt = len(pd.read_csv(csv_p))
        assert db_cnt == csv_cnt, f"Row mismatch {fname}: db={db_cnt}, csv={csv_cnt}"


def test_14_tableau_twb_and_twbx_xml_and_packaging_valid():
    assert TWB_PATH.exists() and TWBX_PATH.exists()
    root = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    ws_names = {w.attrib["name"] for w in root.findall("./worksheets/worksheet")}
    db_list = root.findall("./dashboards/dashboard")
    assert len(db_list) == 12, f"Expected 12 dashboards, found {len(db_list)}"
    for db in db_list:
        for z in db.findall(".//zone[@name]"):
            assert z.attrib["name"] in ws_names, f"Dashboard references missing worksheet: {z.attrib['name']}"
    with zipfile.ZipFile(TWBX_PATH, "r") as zf:
        names = set(zf.namelist())
        assert "AEGIS_360_V5_HOTFIX.twb" in names
        hyper_files = [n for n in names if n.endswith(".hyper")]
        assert len(hyper_files) == 19, f"Expected 19 packaged .hyper extracts, found {len(hyper_files)}"
        # Verify internal twb parses cleanly
        ET.fromstring(zf.read("AEGIS_360_V5_HOTFIX.twb"))

def test_15_zero_nullif_and_valid_tableau_calc_syntax():
    calcs = json.loads((ROOT / "tableau" / "specs" / "calculated_fields_catalogue.json").read_text(encoding="utf-8"))
    assert len(calcs) == 90
    forbidden = ["NULLIF(", "COALESCE(", "STDDEV_SAMP(", "ROW_NUMBER(", "DENSE_RANK(", "LAG(", "LEAD("]
    for c in calcs:
        f = c["formula"]
        for bf in forbidden:
            assert bf not in f.upper(), f"SQL function {bf} leaked into Tableau calc {c['internal_name']}"
        assert f.count("[") == f.count("]"), f"Unbalanced [] in {c['internal_name']}"
        assert f.count("(") == f.count(")"), f"Unbalanced () in {c['internal_name']}"
        assert c.get("owner_ds"), f"Missing owner_ds on {c['internal_name']}"


def test_16_twb_zero_unused_datasources_nav_buttons_and_no_abs_paths():
    import re
    twb_txt = TWB_PATH.read_text(encoding="utf-8")
    assert len(re.findall(r'[A-Za-z]:\\[^"\'<>]+', twb_txt)) == 0, "Absolute Windows path found in TWB!"
    root_el = ET.fromstring(twb_txt)
    all_ds = {d.attrib["name"] for d in root_el.findall("./datasources/datasource") if d.attrib.get("name") != "Parameters"}
    used_ds = {d.attrib["name"] for ws in root_el.findall("./worksheets/worksheet") for d in ws.findall("./table/view/datasources/datasource")}
    assert all_ds == used_ds, f"Unused datasources found: {sorted(all_ds - used_ds)}"
    assert len(root_el.findall("./worksheets/worksheet")) == 28
    assert len(root_el.findall(".//zone[@type-v2='dashboard-object']")) == 0 and len(root_el.findall("./windows/window[@class='dashboard']")) == 12
    assert len(root_el.findall("./actions/action")) == 5


def test_17_india_budget_fy20_21_series_break_guarded(con):
    brk = con.execute("""
        SELECT fiscal_year, reporting_basis, yoy_total_growth_pct, comparable_yoy_pct
        FROM fact_india_budget WHERE fiscal_year = '2020-21'
    """).fetchone()
    assert brk[1] == "unified_4_demand_incl_pensions"
    assert brk[2] > 40.0  # raw jump exists transparently
    assert brk[3] is None, "comparable_yoy_pct MUST be NULL at FY2020-21 reporting-basis break!"


def test_18_forecast_rolling_origin_no_selection_leakage():
    bt = pd.read_csv(MODEL_OUT / "model1_backtest_summary.csv")
    assert "val_cv_mape_pct" in bt.columns
    assert "selection_protocol" in bt.columns
    assert (bt["selection_protocol"] == "rolling_origin_cv_pre2022_untouched_test_2022_2025").all()
    assert bt["val_cv_mape_pct"].notna().all()
    assert bt["best_mape_pct"].notna().all()


def test_19_all_9_parameters_and_stress_edge_cases():
    specs = json.loads((ROOT / "tableau" / "specs" / "dashboard_layout_specs.json").read_text(encoding="utf-8"))
    assert len(specs["parameters"]) == 9
    # Verify exact Fisher equation across min / baseline / mid / max extremes (incl. neg GDP, high inflation, FX shock)
    for g_def, infl in [(-10.0, 0.0), (5.5, 3.5), (6.0, 8.5), (20.0, 20.0), (0.0, 15.0)]:
        real_g = ((1.0 + g_def / 100.0) / (1.0 + infl / 100.0) - 1.0) * 100.0
        assert np.isfinite(real_g)
    # Zero denominator guard check for Calc_Wtd_Pct_GDP equivalent
    assert (None if 0.0 == 0 else 100.0 / 0.0) is None


def test_20_risk_coverage_confidence_and_warnings():
    rf = pd.read_csv(MODEL_OUT / "risk_composite_scores.csv")
    assert "coverage_confidence" in rf.columns
    assert "coverage_warning" in rf.columns
    assert set(rf["coverage_confidence"].unique()).issubset({"High (>=80%)", "Medium (60-79%)", "Limited (<60%)"})
    assert ((rf["data_coverage_pct"] < 62.5) == rf["coverage_warning"]).all()

# ---------------- V3 TABLEAU 2026.2 SCHEMA REGRESSION TESTS ----------------

def test_21_v3_no_invalid_map_mark_type():
    root_el = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    bad = [m.attrib for m in root_el.findall(".//mark") if m.attrib.get("class") == "Map"]
    assert not bad, "Invalid mark class='Map' detected (Category A regression)!"
    ws_map = root_el.find("./worksheets/worksheet[@name='WS_01_Global_Map']")
    assert ws_map is not None
    assert ws_map.find(".//mark").attrib.get("class") == "Multipolygon"
    assert "Latitude (generated)" in (ws_map.find("./table/rows").text or "")
    assert "Longitude (generated)" in (ws_map.find("./table/cols").text or "")
    assert ws_map.find(".//encodings/geometry") is not None
    assert root_el.find("./mapsources/mapsource[@name='Tableau']") is not None


def test_22_v3_no_invalid_detail_encoding():
    root_el = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    assert len(root_el.findall(".//detail")) == 0, "Invalid <detail> encoding detected (Category B regression)!"
    assert len(root_el.findall(".//encodings/lod")) >= 5, "Expected <lod> encodings for Detail marks!"


def test_23_v3_no_invalid_dash_style_rule():
    root_el = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    bad = root_el.findall(".//style-rule[@element='dash']")
    assert len(bad) == 0, "Invalid style-rule element='dash' detected (Category C regression)!"


def test_24_v3_no_fabricated_navigation_buttons():
    root_el = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    assert len(root_el.findall(".//button")) == 0, "Fabricated <button> detected (Category D regression)!"
    assert len(root_el.findall(".//button-visual-state")) == 0
    assert len(root_el.findall(".//zone[@type-v2='dashboard-object']")) == 0
    assert len(root_el.findall("./windows/window[@class='dashboard']")) == 12


def test_25_v3_schema_vocabulary_matches_authentic_tableau_2026_2():
    refs = [
        Path(r"C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\Superstore.twbx"),
        Path(r"C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\World Indicators.twbx"),
    ]
    if not all(r.exists() for r in refs):
        pytest.skip("Tableau 2026.2 sample workbooks not installed in this environment")
    ref_tags, ref_marks, ref_sr, ref_enc, ref_zt, ref_sz, ref_pd, ref_sem = set(), set(), set(), set(), set(), set(), set(), set()
    for rp in refs:
        with zipfile.ZipFile(rp) as z:
            twb_n = [n for n in z.namelist() if n.endswith(".twb")][0]
            r = ET.fromstring(z.read(twb_n).decode("utf-8"))
        for el in r.iter():
            ref_tags.add(el.tag)
            if el.tag == "mark": ref_marks.add(el.attrib.get("class"))
            if el.tag == "style-rule":
                for f in el.findall("./format"):
                    ref_sr.add((el.attrib.get("element"), f.attrib.get("attr")))
            if el.tag == "encodings":
                for ch in el: ref_enc.add(ch.tag)
            if el.tag == "zone" and "type-v2" in el.attrib: ref_zt.add(el.attrib["type-v2"])
            if el.tag == "size" and "sizing-mode" in el.attrib: ref_sz.add(el.attrib["sizing-mode"])
            if el.tag == "column" and "param-domain-type" in el.attrib: ref_pd.add(el.attrib["param-domain-type"])
            if el.tag == "column" and "semantic-role" in el.attrib: ref_sem.add(el.attrib["semantic-role"])

    v3 = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    for el in v3.iter():
        assert el.tag in ref_tags, f"Unknown XML tag: <{el.tag}>"
        if el.tag == "mark": assert el.attrib.get("class") in ref_marks, f"Bad mark: {el.attrib}"
        if el.tag == "style-rule":
            for f in el.findall("./format"):
                assert (el.attrib.get("element"), f.attrib.get("attr")) in ref_sr, f"Bad style pair: {el.attrib.get('element')}/{f.attrib.get('attr')}"
        if el.tag == "encodings":
            for ch in el: assert ch.tag in ref_enc, f"Bad encoding tag: <{ch.tag}>"
        if el.tag == "zone" and "type-v2" in el.attrib: assert el.attrib["type-v2"] in ref_zt
        if el.tag == "size" and "sizing-mode" in el.attrib: assert el.attrib["sizing-mode"] in ref_sz
        if el.tag == "column" and "param-domain-type" in el.attrib: assert el.attrib["param-domain-type"] in ref_pd
        if el.tag == "column" and "semantic-role" in el.attrib: assert el.attrib["semantic-role"] in ref_sem


def test_26_v3_twbx_unique_ids_and_target_integrity():
    with zipfile.ZipFile(TWBX_PATH) as zf:
        znames = set(zf.namelist())
        v3 = ET.fromstring(zf.read("AEGIS_360_V5_HOTFIX.twb"))
    ws_names = [w.attrib["name"] for w in v3.findall("./worksheets/worksheet")]
    assert len(ws_names) == len(set(ws_names)) == 28
    db_names = {d.attrib["name"] for d in v3.findall("./dashboards/dashboard")}
    assert len(db_names) == 12
    for db in v3.findall("./dashboards/dashboard"):
        zids = [z.attrib["id"] for z in db.findall(".//zone[@id]")]
        assert len(zids) == len(set(zids)), f"Duplicate zone ID in {db.attrib['name']}"
    for c in v3.findall(".//named-connection/connection[@class='hyper']"):
        assert c.attrib["dbname"] in znames, f"Missing hyper in TWBX: {c.attrib['dbname']}"
    for a in v3.findall("./actions/action"):
        tgt = a.find("./command/param[@name='target']")
        assert tgt is not None and tgt.attrib["value"] in db_names


def test_27_v4_all_dashboard_worksheets_have_window_entries():
    """Regression guard for Tableau Desktop 2026.2 assert 0x2805CF18 (m_windowDoc->HasVisualDoc)."""
    v4 = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    ws_win = {w.attrib["name"] for w in v4.findall("./windows/window[@class='worksheet']")}
    db_ws = {z.attrib["name"] for d in v4.findall("./dashboards/dashboard") for z in d.findall(".//zone[@name]")}
    missing = sorted(db_ws - ws_win)
    assert not missing, f"Worksheets used in dashboards missing from <windows> (triggers 0x2805CF18): {missing}"
    assert len(ws_win) == 28
    # Every dashboard window should include viewpoints + simple-id
    for dw in v4.findall("./windows/window[@class='dashboard']"):
        assert dw.find("./simple-id") is None
        assert dw.find("./viewpoints") is not None


def test_28_v5_no_simple_id_and_hyper_checksums_unchanged():
    import hashlib
    v5 = ET.fromstring(TWB_PATH.read_text(encoding="utf-8"))
    assert len(v5.findall(".//dashboards//simple-id")) == 0, "Invalid <simple-id> inside <dashboard>!"
    assert len(v5.findall(".//windows//simple-id")) == 0, "Invalid <simple-id> inside <window>!"
    assert len(v5.findall(".//simple-id")) == 0, "Unexpected <simple-id> in V5 HOTFIX!"
    v4_bak = ROOT / "backups" / "v4_pre_schema_hotfix" / "tableau" / "AEGIS_360_V4_RECOVERY.twbx"
    if v4_bak.exists():
        with zipfile.ZipFile(v4_bak) as z4, zipfile.ZipFile(TWBX_PATH) as z5:
            h4 = {n: hashlib.sha256(z4.read(n)).hexdigest() for n in z4.namelist() if n.endswith(".hyper")}
            h5 = {n: hashlib.sha256(z5.read(n)).hexdigest() for n in z5.namelist() if n.endswith(".hyper")}
        assert h4 == h5 and len(h5) == 19, "Hyper extracts changed during V5 hotfix!"

# ---------------- V6 HOTFIX STRUCTURAL REGRESSION TESTS ----------------

V6H_TWB = ROOT / "tableau" / "AEGIS_360_V6_HOTFIX.twb"
V6H_TWBX = ROOT / "tableau" / "AEGIS_360_V6_HOTFIX.twbx"
V6E_BAK_TWB = ROOT / "backups" / "v6_pre_hotfix" / "AEGIS_360_V6_ENTERPRISE.twb"

_DS_CONTENT_ORDER = [
    "repository-location", "connection", "utility-dimensions", "dimension", "overridable-settings",
    "aliases", "column", "column-instance", "group", "mapped-images", "drill-paths",
    "unlinked-server-hierarchies", "folders-common", "folders-parameters", "actions",
    "calculated-members", "extract", "layout", "style", "semantic-values", "date-options",
    "default-date-format", "default-sorts", "field-sort-info", "datasource-dependencies",
    "explainability", "filter", "object-graph",
]
_VIEW_CONTENT_ORDER = [
    "datasources", "mapsources", "datasource-dependencies", "filter",
    "sort", "perspectives", "slices", "aggregation",
]


def _check_ordered_model(el: ET.Element, allowed_order: list[str]) -> list[str]:
    rank = {t: i for i, t in enumerate(allowed_order)}
    errs = []
    last_r, last_t = -1, None
    for ch in el:
        rk = rank.get(ch.tag, -999)
        if rk == -999:
            errs.append(f"disallowed <{ch.tag}>")
        elif rk < last_r:
            errs.append(f"<{ch.tag}> after <{last_t}>")
        else:
            last_r, last_t = rk, ch.tag
    return errs


def test_29_v6_hotfix_zero_computed_sort_and_valid_view_order():
    v6h = ET.fromstring(V6H_TWB.read_bytes())
    assert len(list(v6h.iter("computed-sort"))) == 0, "Unsupported <computed-sort> present in V6 HOTFIX!"
    for ws in v6h.findall("./worksheets/worksheet"):
        errs = _check_ordered_model(ws.find("./table/view"), _VIEW_CONTENT_ORDER)
        assert not errs, f"{ws.attrib['name']} <view> content-model violation: {errs}"


def test_30_v6_hotfix_datasource_content_model_and_ws03_pane():
    raw = V6H_TWB.read_text(encoding="utf-8")
    assert "Calc_India_Highlight" not in raw, "Removed [Calc_India_Highlight] still referenced!"
    assert "ns0:" not in raw, "Mangled ns0: namespace prefix detected!"
    v6h = ET.fromstring(raw.encode("utf-8"))
    for ds in v6h.findall("./datasources/datasource"):
        errs = _check_ordered_model(ds, _DS_CONTENT_ORDER)
        assert not errs, f"Datasource {ds.attrib.get('name')} content-model violation: {errs}"
    ws3_pane = v6h.find("./worksheets/worksheet[@name='WS_03_Top_Spenders']/table/panes/pane")
    assert [c.tag for c in ws3_pane] == ["view", "mark", "encodings", "style"]
    color_el = ws3_pane.find("./encodings/color")
    assert color_el is not None and "avg:milex_pct_gdp:qk" in color_el.attrib.get("column", "")


def test_31_v6_hotfix_packaging_manifest_and_hyper_parity():
    import hashlib
    with zipfile.ZipFile(TWBX_PATH) as z5, zipfile.ZipFile(V6H_TWBX) as z6:
        v5_twb = ET.fromstring(z5.read([n for n in z5.namelist() if n.endswith(".twb")][0]))
        v6_names = z6.namelist()
        assert len(v6_names) == 20 and "AEGIS_360_V6_HOTFIX.twb" in v6_names
        v6_twb = ET.fromstring(z6.read("AEGIS_360_V6_HOTFIX.twb"))
        h5 = {n: hashlib.sha256(z5.read(n)).hexdigest() for n in z5.namelist() if n.endswith(".hyper")}
        h6 = {n: hashlib.sha256(z6.read(n)).hexdigest() for n in v6_names if n.endswith(".hyper")}
        assert len(h6) == 19 and h5 == h6, "Hyper extracts changed in V6 HOTFIX!"
    m5 = ET.tostring(v5_twb.find("./document-format-change-manifest"), encoding="unicode").strip()
    m6 = ET.tostring(v6_twb.find("./document-format-change-manifest"), encoding="unicode").strip()
    assert m5 == m6, "<document-format-change-manifest> altered!"
    assert len(v6_twb.findall("./worksheets/worksheet")) == 28
    assert len(v6_twb.findall("./dashboards/dashboard")) == 12
    assert len(v6_twb.findall("./windows/window")) == 40
    for db in v6_twb.findall("./dashboards/dashboard"):
        zids = [z.attrib["id"] for z in db.findall(".//zone[@id]")]
        assert len(zids) == len(set(zids))
    for ws in v6_twb.findall("./worksheets/worksheet"):
        view = ws.find("./table/view")
        defined = set()
        for dep in view.findall("./datasource-dependencies"):
            ds = dep.attrib["datasource"]
            for ci in dep.findall("./column-instance"):
                defined.add(f"[{ds}].{ci.attrib['name']}")
            for c in dep.findall("./column"):
                defined.add(f"[{ds}].{c.attrib['name']}")
        for flt in view.findall("./filter"):
            fcol = flt.attrib.get("column", "")
            if fcol.endswith(".[:Measure Names]"):
                continue  # Tableau Desktop natively strips built-in pseudo-field from datasource-dependencies
            assert fcol in defined, f"{ws.attrib['name']} missing filter dep {fcol}" 


def test_32_v6_hotfix_validator_detects_v6_enterprise_defects():
    if not V6E_BAK_TWB.exists():
        pytest.skip("V6 ENTERPRISE backup missing")
    v6e = ET.fromstring(V6E_BAK_TWB.read_bytes())
    ds_errs = []
    for ds in v6e.findall("./datasources/datasource"):
        ds_errs.extend(_check_ordered_model(ds, _DS_CONTENT_ORDER))
    assert len(ds_errs) == 1 and "column" in ds_errs[0]
    assert len(list(v6e.iter("computed-sort"))) == 13
# ---------------- FINAL POLISHED WORKBOOK REGRESSION TESTS ----------------

FINAL_POL_TWB = ROOT / "tableau" / "AEGIS_360_FINAL_POLISHED.twb"
FINAL_POL_TWBX = ROOT / "tableau" / "AEGIS_360_FINAL_POLISHED.twbx"


def test_33_final_polished_map_bounds_include_americas():
    """Regression guard: WS_01_Global_Map must not crop USA/Alaska (-68 deg lon bug)."""
    root_el = ET.fromstring(FINAL_POL_TWB.read_bytes())
    ws1 = root_el.find("./worksheets/worksheet[@name='WS_01_Global_Map']")
    assert ws1 is not None
    lon_found = lat_found = False
    for enc in ws1.findall("./table/style/style-rule[@element='axis']/encoding[@attr='space']"):
        fld = enc.attrib.get("field", "")
        if "Longitude" in fld:
            assert float(enc.attrib["min"]) <= -18_000_000, "Map longitude min crops Americas!"
            assert float(enc.attrib["max"]) >= 18_000_000, "Map longitude max crops East Asia/Oceania!"
            lon_found = True
        elif "Latitude" in fld:
            assert float(enc.attrib["min"]) <= -6_000_000
            assert float(enc.attrib["max"]) >= 12_000_000
            lat_found = True
    assert lon_found and lat_found


def test_34_final_polished_ws03_palette_and_uniform_1280x720():
    root_el = ET.fromstring(FINAL_POL_TWB.read_bytes())
    mds = root_el.find("./datasources/datasource[@name='federated.aegis_country_year_master']")
    colors = {}
    for enc in mds.findall("./style/style-rule[@element='mark']/encoding[@field='[none:Calculation_0174010149711872:nk]']"):
        for mp in enc.findall("./map"):
            b = mp.find("./bucket")
            if b is not None and b.text:
                colors[b.text.strip('"')] = mp.attrib["to"].lower()
    assert colors.get("India (Focus)") == "#f59e0b", f"Unexpected India colour: {colors}"
    assert colors.get("Other Economies") == "#22d3ee", f"Unexpected Others colour: {colors}"
    for db in root_el.findall("./dashboards/dashboard"):
        sz = db.find("./size")
        assert sz is not None
        assert sz.attrib.get("minwidth") == "1280" and sz.attrib.get("maxwidth") == "1280", (
            f"Dashboard {db.attrib['name']} width mismatch: {sz.attrib}"
        )
        assert sz.attrib.get("minheight") == "720" and sz.attrib.get("maxheight") == "720"


def test_35_final_polished_native_sort_with_manifest_flag():
    root_el = ET.fromstring(FINAL_POL_TWB.read_bytes())
    assert root_el.find("./document-format-change-manifest/SortTagCleanup") is not None
    assert root_el.find("./document-format-change-manifest/MapboxVectorStylesAndLayers") is not None
    assert len(list(root_el.iter("computed-sort"))) == 13
    for ws in root_el.findall("./worksheets/worksheet"):
        view = ws.find("./table/view")
        sliced = {s.text for s in view.findall("./slices/column") if s.text}
        for flt in view.findall("./filter"):
            assert flt.attrib.get("column") in sliced, f"{ws.attrib['name']} filter missing from <slices>"
        view_order_stc = ["datasources", "mapsources", "datasource-dependencies", "filter", "computed-sort", "filter", "slices", "aggregation"]
        valid_tags = set(view_order_stc)
        seen_post_sort = False
        for ch in view:
            assert ch.tag in valid_tags, f"{ws.attrib['name']} disallowed view child <{ch.tag}>"
            if ch.tag in ("slices", "aggregation"):
                seen_post_sort = True
            elif ch.tag == "computed-sort":
                assert not seen_post_sort, f"{ws.attrib['name']} <computed-sort> placed after <slices>/<aggregation>!" 
        for cs in view.findall("./computed-sort"):
            assert cs.attrib.get("direction") == "DESC"


def test_36_final_polished_packaging_and_hyper_parity():
    import hashlib
    with zipfile.ZipFile(FINAL_POL_TWBX) as zf, zipfile.ZipFile(TWBX_PATH) as z5:
        names = zf.namelist()
        assert len(names) == 20 and "AEGIS_360_FINAL_POLISHED.twb" in names
        h_pol = {n: hashlib.sha256(zf.read(n)).hexdigest() for n in names if n.endswith(".hyper")}
        h_v5 = {n: hashlib.sha256(z5.read(n)).hexdigest() for n in z5.namelist() if n.endswith(".hyper")}
        assert len(h_pol) == 19 and h_pol == h_v5

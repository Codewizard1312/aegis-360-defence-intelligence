"""Generate authentic Tableau Desktop 2026.2-compatible AEGIS_360_V3_SAFE.twb / .twbx.

V3 Schema Repair (resolving ALL 136 Tableau Desktop 2026.2 XML errors):
- Category A (1 error)  : mark/@class='Map' -> 'Multipolygon' + Latitude/Longitude/Geometry (generated) + <mapsources>.
- Category B (15 errors): <detail column='...'/> -> <lod column='...'/>.
- Category C (12 errors): <style-rule element='dash'> -> removed; Midnight Navy #0b1220 applied on root <zone-style>.
- Category D (108 errors): Removed fabricated <zone type-v2='dashboard-object'><button/></zone>; uses native tabs.
- Extra hardening       : size/@sizing-mode='range', param-domain-type='list', action target params,
                          AVG aggregation guard for pct/ratio/mean/index encodings.
"""

from __future__ import annotations

import uuid
import zipfile
from xml.etree import ElementTree as ET
from xml.dom import minidom

import pandas as pd

from .common import (
    TABLEAU_CSV_DIR, TABLEAU_DIR, TABLEAU_EXTRACTS_DIR, TABLEAU_SPECS_DIR,
    ensure_dirs, write_json,
)
from .tableau_catalog import CALCULATED_FIELDS

BG_NAVY = "#0b1220"
PANEL_SLATE = "#162032"
BORDER_SLATE = "#26354d"
TEXT_LIGHT = "#f1f5f9"
TEXT_MUTED = "#94a3b8"
ACCENT_CYAN = "#22d3ee"
ACCENT_AMBER = "#f59e0b"
ACCENT_RED = "#ef4444"
ACCENT_EMERALD = "#10b981"

DATASOURCE_LIST = [
    ("aegis_country_year_master", "AEGIS Master Country-Year"),
    ("aegis_global_summary", "AEGIS Global Summary"),
    ("aegis_regional_summary", "AEGIS Regional Summary"),
    ("aegis_arms_trade", "AEGIS Arms Trade"),
    ("aegis_india_budget", "AEGIS India Budget"),
    ("aegis_india_production", "AEGIS India Production"),
    ("aegis_india_strategic", "AEGIS India Strategic"),
    ("aegis_industry_revenue", "AEGIS Industry Revenue"),
    ("aegis_critical_minerals", "AEGIS Critical Minerals"),
    ("aegis_gpr_panel", "AEGIS GPR Panel"),
    ("aegis_forecast_timeline", "AEGIS Forecast Timeline"),
    ("aegis_stress_scenarios", "AEGIS Stress Scenarios"),
    ("aegis_data_quality", "AEGIS Data Quality"),
    ("aegis_risk_scores", "AEGIS Risk Scores"),
    ("aegis_clusters", "AEGIS Clusters"),
    ("aegis_anomalies", "AEGIS Anomalies"),
    ("aegis_regression_coefs", "AEGIS Regression Coefs"),
    ("aegis_india_industrial_fc", "AEGIS India Industrial FC"),
    ("aegis_forecast_backtest", "AEGIS Forecast Backtest"),
]

FOCUS_COUNTRY_LIST = [
    "India", "China", "United States", "Russian Federation", "Germany",
    "United Kingdom", "France", "Japan", "Korea, Rep.", "Saudi Arabia",
    "Australia", "Israel", "Ukraine", "Poland", "Italy", "Turkiye",
    "Brazil", "Canada", "Spain", "Pakistan", "Indonesia", "Egypt, Arab Rep.",
]

PARAMETERS = [
    ("[Param_Year]", "Focus Year", "integer", "quantitative", "2025", "range", {"min": "1990", "max": "2025", "granularity": "1"}),
    ("[Param_Metric]", "Primary Metric", "string", "nominal", '"Spend (USD Bn)"', "list", {"values": ["Spend (USD Bn)", "Real Spend (2015 USD Bn)", "Share of GDP (%)", "Share of Govt Exp (%)", "Per Capita (USD)"]}),
    ("[Param_TopN]", "Top-N Countries", "integer", "quantitative", "15", "range", {"min": "5", "max": "40", "granularity": "5"}),
    ("[Param_Country_A]", "Primary Country", "string", "nominal", '"India"', "list", {"values": FOCUS_COUNTRY_LIST}),
    ("[Param_Country_B]", "Benchmark Country", "string", "nominal", '"China"', "list", {"values": FOCUS_COUNTRY_LIST}),
    ("[Param_Scenario]", "Stress Scenario", "string", "nominal", '"Baseline Trajectory"', "list", {"values": ["Baseline Trajectory", "High Economic Growth", "Economic Recession", "High Inflation Shock", "Currency Depreciation Shock", "Fiscal Consolidation"]}),
    ("[Param_Sim_GDP_Growth]", "Sim Nominal GDP Growth %", "real", "quantitative", "6.0", "range", {"min": "-5.0", "max": "15.0", "granularity": "0.5"}),
    ("[Param_Sim_Inflation]", "Sim Inflation %", "real", "quantitative", "3.5", "range", {"min": "0.0", "max": "20.0", "granularity": "0.5"}),
    ("[Param_Sim_Def_Growth]", "Sim Defence Budget Growth %", "real", "quantitative", "5.5", "range", {"min": "-10.0", "max": "20.0", "granularity": "0.5"}),
]

WORKSHEET_SPECS = [
    ("WS_01_Global_Map", "aegis_country_year_master", "Multipolygon", "Global Defence Spending Choropleth", "country_name", "milex_current_usd_bn", "milex_current_usd_bn", "NONE", "SUM", "color"),
    ("WS_02_Global_Trend", "aegis_global_summary", "Line", "Global Nominal vs Real Spend (1990-2025)", "year", "global_milex_const2015_bn", "global_milex_current_bn", "NONE", "SUM", "lod"),
    ("WS_03_Top_Spenders", "aegis_country_year_master", "Bar", "Top Economies by Military Expenditure", "country_name", "milex_current_usd_bn", "milex_pct_gdp", "NONE", "SUM", "color"),
    ("WS_04_Regional_Share", "aegis_regional_summary", "Area", "Regional Defence Expenditure Over Time", "year", "regional_milex_current_bn", "region_name", "NONE", "SUM", "color"),
    ("WS_05_Pct_GDP_Rank", "aegis_country_year_master", "Bar", "Defence Share of GDP (% Ranking)", "country_name", "milex_pct_gdp", "region_name", "NONE", "AVG", "color"),
    ("WS_06_Budget_Fiscal_Scatter", "aegis_country_year_master", "Circle", "Defence % GDP vs Fiscal Balance", "fiscal_balance_pct_gdp", "milex_pct_gdp", "region_name", "AVG", "AVG", "color"),
    ("WS_07_India_Budget_Stack", "aegis_india_budget", "Bar", "India Union Budget Allocation (INR Crore)", "fiscal_year", "total_defence_inr_cr", "reporting_basis", "NONE", "SUM", "color"),
    ("WS_08_India_Prod_Exports", "aegis_india_production", "Bar", "India Defence Production & Exports", "fiscal_year", "production_total_inr_cr", "exports_inr_cr", "NONE", "SUM", "lod"),
    ("WS_09_India_Vs_Peers", "aegis_country_year_master", "Line", "India vs Strategic Peers Trend", "year", "milex_current_usd_bn", "country_name", "NONE", "SUM", "color"),
    ("WS_10_Inflation_Gap", "aegis_country_year_master", "Bar", "Nominal vs Real Growth Gap (pp)", "country_name", "milex_yoy_nominal_pct", "milex_yoy_real_pct", "NONE", "AVG", "lod"),
    ("WS_11_GPR_Timeline", "aegis_gpr_panel", "Line", "Global Geopolitical Risk Index (GPR)", "year", "gpr_index_mean", "gpr_threats_mean", "NONE", "AVG", "lod"),
    ("WS_12_Risk_Ranking", "aegis_risk_scores", "Bar", "Composite Economic & Geopolitical Risk", "country_name", "risk_balanced", "risk_tier", "NONE", "AVG", "color"),
    ("WS_13_Industry_Total", "aegis_industry_revenue", "Bar", "SIPRI Top 100 Aggregate Revenues ($B)", "year", "arms_revenue_usd_bn", "real_yoy_growth_pct", "NONE", "SUM", "color"),
    ("WS_14_Industry_Subset", "aegis_industry_revenue", "Bar", "Cited Prime Contractors & Indian DPSUs", "company_name", "arms_revenue_usd_bn", "country_iso3", "NONE", "SUM", "color"),
    ("WS_15_Arms_Imports_TIV", "aegis_arms_trade", "Bar", "Major Arms Importers (SIPRI TIV)", "country_name", "arms_imports_tiv_m", "region_name", "NONE", "SUM", "color"),
    ("WS_16_Arms_Exports_TIV", "aegis_arms_trade", "Bar", "Major Arms Exporters (SIPRI TIV)", "country_name", "arms_exports_tiv_m", "region_name", "NONE", "SUM", "color"),
    ("WS_17_Critical_Minerals_NIR", "aegis_critical_minerals", "Bar", "US Net Import Reliance % (USGS MCS 2026)", "commodity", "net_import_reliance_pct", "is_strategic_mineral", "NONE", "AVG", "color"),
    ("WS_18_Mineral_Suppliers", "aegis_critical_minerals", "Bar", "Critical Mineral Supplier Share %", "country_name", "value_numeric", "commodity", "NONE", "AVG", "color"),
    ("WS_19_Forecast_Bands", "aegis_forecast_timeline", "Line", "Real Spending Trajectory & 2026-2030 Forecast", "year", "value_bn", "series_type", "NONE", "SUM", "color"),
    ("WS_20_Forecast_MAPE", "aegis_forecast_backtest", "Bar", "Untouched Test Accuracy (MAPE %, 2022-2025)", "entity_name", "best_mape_pct", "best_model", "NONE", "AVG", "color"),
    ("WS_21_Stress_Affordability", "aegis_stress_scenarios", "Bar", "Scenario Affordability Index (Year 5)", "scenario_label", "affordability_index", "defence_share_of_gdp_pct", "NONE", "AVG", "color"),
    ("WS_22_Stress_Import_Shock", "aegis_stress_scenarios", "Bar", "Estimated FX & Price Import Impact ($B)", "country_name", "est_import_cost_impact_usd", "scenario_label", "NONE", "SUM", "color"),
    ("WS_23_Country_Clusters", "aegis_clusters", "Circle", "Country Economic Profile Clusters (K=5)", "gdp_per_capita_usd", "milex_pct_gdp", "cluster_label", "AVG", "AVG", "color"),
    ("WS_24_DQ_Matrix", "aegis_data_quality", "Bar", "Automated Pipeline Data Quality Checks", "table_name", "metric_value", "status", "NONE", "SUM", "color"),
    ("WS_25_Anomaly_Flags", "aegis_anomalies", "Circle", "Consensus Expenditure Anomaly Flags (1995-2025)", "year", "milex_yoy_real_pct", "consensus_anomaly", "NONE", "AVG", "color"),
    ("WS_26_India_Industrial_FC", "aegis_india_industrial_fc", "Bar", "India Industrial Small-N Trend Scenarios (2026-2030)", "year", "point_forecast", "metric_name", "NONE", "SUM", "color"),
    ("WS_27_India_Cap_Vs_Exports", "aegis_india_strategic", "Bar", "India Capital Outlay vs Exports (FY Aligned)", "fiscal_year", "capital_outlay_inr_cr", "exports_inr_cr", "NONE", "SUM", "lod"),
    ("WS_28_Macro_Regression_Coefs", "aegis_regression_coefs", "Bar", "Macro Panel Regression Coefficients (HC3, Non-Causal)", "term", "coef", "model", "NONE", "AVG", "color"),
]

DASHBOARDS = [
    ("01 Global Strategic Command Centre", "149 reporting economies in 2025 ($2,837.6B; WB/SIPRI WLD $2,856.0B incl. non-WB entities)", ["WS_01_Global_Map", "WS_02_Global_Trend", "WS_03_Top_Spenders", "WS_04_Regional_Share"]),
    ("02 Defence Budget Intelligence", "Fiscal burden, % of GDP rankings, debt pressure & budget shares", ["WS_05_Pct_GDP_Rank", "WS_06_Budget_Fiscal_Scatter", "WS_03_Top_Spenders"]),
    ("03 Indian Defence Intelligence", "FY14-27 BE (note FY20-21 unified 4-demand basis break), production & exports", ["WS_07_India_Budget_Stack", "WS_08_India_Prod_Exports", "WS_09_India_Vs_Peers", "WS_27_India_Cap_Vs_Exports"]),
    ("04 Global Defence Economics", "Nominal vs real purchasing power, inflation gap & non-causal OLS HC3 drivers", ["WS_02_Global_Trend", "WS_10_Inflation_Gap", "WS_06_Budget_Fiscal_Scatter", "WS_28_Macro_Regression_Coefs"]),
    ("05 Geopolitical Risk Intelligence", "GPR index, threats/acts, research risk tiers & consensus anomaly flags", ["WS_11_GPR_Timeline", "WS_12_Risk_Ranking", "WS_01_Global_Map", "WS_25_Anomaly_Flags"]),
    ("06 Defence Industrial Intelligence", "SIPRI Top 100 aggregate totals (2019-2025) & cited company subset", ["WS_13_Industry_Total", "WS_14_Industry_Subset"]),
    ("07 Global Arms Trade Economics", "SIPRI TIV volume index (1990 USD) strictly separated from UN Comtrade HS-93", ["WS_15_Arms_Imports_TIV", "WS_16_Arms_Exports_TIV"]),
    ("08 Strategic Resource Intelligence", "USGS MCS 2026 critical minerals import reliance & supplier concentration", ["WS_17_Critical_Minerals_NIR", "WS_18_Mineral_Suppliers"]),
    ("09 Defence Expenditure Forecasting", "Rolling-origin CV (<=2021) + untouched 2022-2025 final test + India small-N scenarios", ["WS_19_Forecast_Bands", "WS_20_Forecast_MAPE", "WS_26_India_Industrial_FC"]),
    ("10 Economic Stress Testing", "HYPOTHETICAL scenarios using exact Fisher real-growth equation (no double-counting)", ["WS_21_Stress_Affordability", "WS_22_Stress_Import_Shock"]),
    ("11 International Benchmarking", "K-Means economic clusters (K=5, ARI=0.80), peer comparison & GDP share", ["WS_23_Country_Clusters", "WS_05_Pct_GDP_Rank", "WS_09_India_Vs_Peers"]),
    ("12 Data Intelligence and Governance", "Automated integrity checks, coverage warnings & source provenance", ["WS_24_DQ_Matrix", "WS_12_Risk_Ranking"]),
]

NON_SUMMABLE_TOKENS = ("_pct", "share", "ratio", "mean", "index", "rate", "_est", "score", "mape", "coef")

def _col_datatype(dtype) -> tuple[str, str, str]:
    if pd.api.types.is_bool_dtype(dtype):
        return "boolean", "dimension", "nominal"
    if pd.api.types.is_integer_dtype(dtype):
        return "integer", "measure", "quantitative"
    if pd.api.types.is_float_dtype(dtype):
        return "real", "measure", "quantitative"
    return "string", "dimension", "nominal"


def _add_param_datasource(ds_parent: ET.Element) -> None:
    ds = ET.SubElement(ds_parent, "datasource", {"hasconnection": "false", "inline": "true", "name": "Parameters", "version": "18.1"})
    ET.SubElement(ds, "aliases", {"enabled": "yes"})
    for pname, caption, dt, qtype, val, dom_type, extra in PARAMETERS:
        col = ET.SubElement(ds, "column", {
            "caption": caption, "datatype": dt, "name": pname,
            "param-domain-type": dom_type, "role": "measure", "type": qtype, "value": val,
        })
        ET.SubElement(col, "calculation", {"class": "tableau", "formula": val})
        if dom_type == "range":
            ET.SubElement(col, "range", extra)
        elif dom_type == "list":
            members = ET.SubElement(col, "members")
            for v in extra["values"]:
                ET.SubElement(members, "member", {"value": f'"{v}"'})


def _add_hyper_datasource(ds_parent: ET.Element, ds_name: str, caption: str, hyper_rel_path: str, df: pd.DataFrame, owner_ds: str) -> dict:
    ds_id = f"federated.{ds_name}"
    ds = ET.SubElement(ds_parent, "datasource", {"caption": caption, "inline": "true", "name": ds_id, "version": "18.1"})
    conn = ET.SubElement(ds, "connection", {"class": "federated"})
    nc_wrap = ET.SubElement(conn, "named-connections")
    nc_id = f"hyper.{ds_name}"
    nc = ET.SubElement(nc_wrap, "named-connection", {"caption": caption, "name": nc_id})
    ET.SubElement(nc, "connection", {
        "authentication": "auth-none", "author-locale": "en_US", "class": "hyper",
        "dbname": hyper_rel_path, "default-settings": "yes", "port": "", "sslmode": "", "username": "tableau_internal_user",
    })
    ET.SubElement(conn, "relation", {"connection": nc_id, "name": ds_name, "table": f"[Extract].[{ds_name}]", "type": "table"})
    meta_recs = ET.SubElement(conn, "metadata-records")
    col_meta = {}
    for c in df.columns:
        dt, role, qtype = _col_datatype(df[c].dtype)
        if c in ("year", "calendar_year", "base_year", "projection_step", "sipri_rank", "cluster_id"):
            role, qtype = "dimension", "ordinal"
        col_meta[c] = (dt, role, qtype)
        mr = ET.SubElement(meta_recs, "metadata-record", {"class": "column"})
        ET.SubElement(mr, "remote-name").text = c
        ET.SubElement(mr, "remote-type").text = "5" if dt == "real" else ("20" if dt == "integer" else ("11" if dt == "boolean" else "129"))
        ET.SubElement(mr, "local-name").text = f"[{c}]"
        ET.SubElement(mr, "parent-name").text = f"[{ds_name}]"
        ET.SubElement(mr, "remote-alias").text = c
        ET.SubElement(mr, "local-type").text = dt
        ET.SubElement(mr, "aggregation").text = "Sum" if role == "measure" else "Count"
        ET.SubElement(mr, "contains-null").text = "true"

    ET.SubElement(ds, "aliases", {"enabled": "yes"})
    for c, (dt, role, qtype) in col_meta.items():
        attrs = {"datatype": dt, "name": f"[{c}]", "role": role, "type": qtype}
        if c == "country_name":
            attrs["semantic-role"] = "[Country].[ISO3166_2]"
        ET.SubElement(ds, "column", attrs)

    for cap, iname, formula, dt, role, fmt, domain, kind, desc, ods in CALCULATED_FIELDS:
        if ods != owner_ds:
            continue
        attrs = {"caption": cap, "datatype": dt, "name": iname, "role": role, "type": "quantitative" if role == "measure" else "nominal"}
        if fmt:
            attrs["default-format"] = fmt
        cnode = ET.SubElement(ds, "column", attrs)
        ET.SubElement(cnode, "calculation", {"class": "tableau", "formula": formula})
        dnode = ET.SubElement(cnode, "desc")
        ft = ET.SubElement(dnode, "formatted-text")
        ET.SubElement(ft, "run").text = f"[{domain} | {kind}] {desc}"
    return col_meta


def _add_worksheet(ws_parent: ET.Element, spec: tuple, all_meta: dict, ds_captions: dict) -> None:
    wname, ds_name, mark_cls, title, xcol, ycol, enc_col, x_agg, y_agg, enc_type = spec
    ds_id = f"federated.{ds_name}"
    meta = all_meta[ds_name]

    ws = ET.SubElement(ws_parent, "worksheet", {"name": wname})
    lo = ET.SubElement(ws, "layout-options")
    t = ET.SubElement(lo, "title")
    ft = ET.SubElement(t, "formatted-text")
    ET.SubElement(ft, "run", {"bold": "true", "fontcolor": TEXT_LIGHT, "fontname": "Tableau Medium", "fontsize": "11"}).text = title

    tbl = ET.SubElement(ws, "table")
    view = ET.SubElement(tbl, "view")
    dss = ET.SubElement(view, "datasources")
    ET.SubElement(dss, "datasource", {"caption": ds_captions[ds_name], "name": ds_id})
    deps = ET.SubElement(view, "datasource-dependencies", {"datasource": ds_id})

    used = []
    for col in (xcol, ycol, enc_col):
        if col and col in meta and col not in used:
            used.append(col)
    for col in used:
        dt, role, qtype = meta[col]
        ca = {"datatype": dt, "name": f"[{col}]", "role": role, "type": qtype}
        if col == "country_name":
            ca["semantic-role"] = "[Country].[ISO3166_2]"
        ET.SubElement(deps, "column", ca)

    def inst_name(col: str, agg: str) -> str:
        dt, role, qtype = meta[col]
        pref = "none" if agg == "NONE" else agg.lower()
        suf = "qk" if qtype == "quantitative" else ("ok" if qtype == "ordinal" else "nk")
        ET.SubElement(deps, "column-instance", {
            "column": f"[{col}]", "derivation": "None" if agg == "NONE" else agg.capitalize(),
            "name": f"[{pref}:{col}:{suf}]", "pivot": "key", "type": qtype,
        })
        return f"[{ds_id}].[{pref}:{col}:{suf}]"

    x_ref = inst_name(xcol, x_agg) if xcol in meta else ""
    y_ref = inst_name(ycol, y_agg) if ycol in meta else ""
    enc_ref = ""
    if enc_col in meta:
        edt, erole, eqtype = meta[enc_col]
        enc_agg = ("AVG" if any(tok in enc_col.lower() for tok in NON_SUMMABLE_TOKENS) else "SUM") if erole == "measure" else "NONE"
        enc_ref = inst_name(enc_col, enc_agg) if enc_col not in (xcol, ycol) else (x_ref if enc_col == xcol else y_ref)

    ET.SubElement(view, "aggregation", {"value": "true"})

    style = ET.SubElement(tbl, "style")
    sr_bg = ET.SubElement(style, "style-rule", {"element": "table"})
    ET.SubElement(sr_bg, "format", {"attr": "background-color", "value": PANEL_SLATE})
    sr_lbl = ET.SubElement(style, "style-rule", {"element": "label"})
    ET.SubElement(sr_lbl, "format", {"attr": "color", "value": TEXT_MUTED})
    # Omitted unverified (worksheet, color) style-rule; table/label rules verified in Tableau 2026.2 samples

    panes = ET.SubElement(tbl, "panes")
    pane = ET.SubElement(panes, "pane")
    pv = ET.SubElement(pane, "view")
    ET.SubElement(pv, "breakdown", {"value": "auto"})
    ET.SubElement(pane, "mark", {"class": mark_cls})
    encs = ET.SubElement(pane, "encodings")

    if mark_cls == "Multipolygon":
        if y_ref:
            ET.SubElement(encs, "color", {"column": y_ref})
        if x_ref:
            ET.SubElement(encs, "lod", {"column": x_ref})
        ET.SubElement(encs, "geometry", {"column": f"[{ds_id}].[Geometry (generated)]"})
    elif enc_ref:
        safe_enc = "lod" if enc_type == "detail" else enc_type
        ET.SubElement(encs, safe_enc, {"column": enc_ref})

    ps = ET.SubElement(pane, "style")
    srm = ET.SubElement(ps, "style-rule", {"element": "mark"})
    ET.SubElement(srm, "format", {"attr": "mark-color", "value": ACCENT_CYAN})

    rows_el = ET.SubElement(tbl, "rows")
    cols_el = ET.SubElement(tbl, "cols")
    if mark_cls == "Multipolygon":
        rows_el.text = f"[{ds_id}].[Latitude (generated)]"
        cols_el.text = f"[{ds_id}].[Longitude (generated)]"
    else:
        rows_el.text = y_ref
        cols_el.text = x_ref


def _add_dashboard(db_parent: ET.Element, title: str, subtitle: str, ws_names: list[str], next_id: list[int]) -> None:
    def gid() -> str:
        val = str(next_id[0])
        next_id[0] += 1
        return val

    db = ET.SubElement(db_parent, "dashboard", {"name": title})
    ET.SubElement(db, "style")
    ET.SubElement(db, "size", {"minheight": "900", "minwidth": "1600", "sizing-mode": "range"})

    zones = ET.SubElement(db, "zones")
    root_z = ET.SubElement(zones, "zone", {"h": "100000", "id": gid(), "type-v2": "layout-basic", "w": "100000", "x": "0", "y": "0"})

    hdr = ET.SubElement(root_z, "zone", {"h": "9000", "id": gid(), "type-v2": "text", "w": "98000", "x": "1000", "y": "1000"})
    ft = ET.SubElement(hdr, "formatted-text")
    ET.SubElement(ft, "run", {"bold": "true", "fontcolor": ACCENT_CYAN, "fontname": "Tableau Bold", "fontsize": "15"}).text = f"AEGIS 360  |  {title}\n"
    ET.SubElement(ft, "run", {"fontcolor": TEXT_MUTED, "fontname": "Tableau Regular", "fontsize": "9"}).text = (
        f"{subtitle}   |   Sources: SIPRI via WB WDI, WB WGI, Caldara-Iacoviello GPR, USGS MCS 2026, India MoD/PIB, UN Comtrade HS-93"
    )
    zs = ET.SubElement(hdr, "zone-style")
    ET.SubElement(zs, "format", {"attr": "background-color", "value": PANEL_SLATE})
    ET.SubElement(zs, "format", {"attr": "border-color", "value": BORDER_SLATE})
    ET.SubElement(zs, "format", {"attr": "border-style", "value": "solid"})
    ET.SubElement(zs, "format", {"attr": "border-width", "value": "1"})

    n = len(ws_names)
    if n == 4:
        coords = [(1000, 11000, 48500, 40500), (50500, 11000, 48500, 40500), (1000, 52500, 48500, 40500), (50500, 52500, 48500, 40500)]
    elif n == 3:
        coords = [(1000, 11000, 98000, 40500), (1000, 52500, 48500, 40500), (50500, 52500, 48500, 40500)]
    else:
        coords = [(1000, 11000, 48500, 82000), (50500, 11000, 48500, 82000)]

    for wn, (x, y, w, h) in zip(ws_names, coords):
        wz = ET.SubElement(root_z, "zone", {"h": str(h), "id": gid(), "name": wn, "w": str(w), "x": str(x), "y": str(y)})
        zst = ET.SubElement(wz, "zone-style")
        ET.SubElement(zst, "format", {"attr": "background-color", "value": PANEL_SLATE})
        ET.SubElement(zst, "format", {"attr": "border-color", "value": BORDER_SLATE})
        ET.SubElement(zst, "format", {"attr": "border-style", "value": "solid"})
        ET.SubElement(zst, "format", {"attr": "border-width", "value": "1"})

    ftr = ET.SubElement(root_z, "zone", {"h": "5000", "id": gid(), "type-v2": "text", "w": "98000", "x": "1000", "y": "94000"})
    fft = ET.SubElement(ftr, "formatted-text")
    ET.SubElement(fft, "run", {"fontcolor": TEXT_MUTED, "fontname": "Tableau Regular", "fontsize": "8"}).text = (
        "AEGIS 360 Strategic Economic Intelligence  •  Observed vs Derived vs Forecast vs Hypothetical clearly labeled  •  "
        "Non-sensitive public statistics only  •  Not official ratings or military capability assessments"
    )
    fzs = ET.SubElement(ftr, "zone-style")
    ET.SubElement(fzs, "format", {"attr": "background-color", "value": BG_NAVY})

    rzs = ET.SubElement(root_z, "zone-style")
    ET.SubElement(rzs, "format", {"attr": "background-color", "value": BG_NAVY})
    ET.SubElement(db, "simple-id", {"uuid": "{" + str(uuid.uuid5(uuid.NAMESPACE_DNS, f"aegis360.db.{title}")).upper() + "}"})


def _build_workbook_xml(packaged: bool) -> str:
    root = ET.Element("workbook", {
        "source-build": "0.0.0 (20262.26.0603.1643)", "source-platform": "win",
        "version": "18.1", "xmlns:user": "http://www.tableausoftware.com/xml/user",
    })
    ET.SubElement(root, "preferences")
    datasources = ET.SubElement(root, "datasources")
    _add_param_datasource(datasources)

    all_meta = {}
    ds_captions = {n: cap for n, cap in DATASOURCE_LIST}
    for ds_name, cap in DATASOURCE_LIST:
        csv_p = TABLEAU_CSV_DIR / f"{ds_name}.csv"
        if not csv_p.exists():
            continue
        df = pd.read_csv(csv_p)
        rel = f"Data/AEGIS_360/{ds_name}.hyper" if packaged else f"extracts/{ds_name}.hyper"
        all_meta[ds_name] = _add_hyper_datasource(datasources, ds_name, cap, rel, df, owner_ds=ds_name)

    ms = ET.SubElement(root, "mapsources")
    ET.SubElement(ms, "mapsource", {"name": "Tableau"})

    actions = ET.SubElement(root, "actions")
    for aid, acap, adb, aws, acmd in [
        ("[Action_Filter_Country]", "Filter by Selected Country", DASHBOARDS[0][0], "WS_01_Global_Map", "tsc:tsl-filter"),
        ("[Action_Highlight_Region]", "Highlight Region", DASHBOARDS[1][0], "WS_05_Pct_GDP_Rank", "tsc:brush"),
        ("[Action_Filter_Risk_Tier]", "Filter by Risk Tier", DASHBOARDS[4][0], "WS_12_Risk_Ranking", "tsc:tsl-filter"),
        ("[Action_Filter_Cluster]", "Filter by Economic Cluster", DASHBOARDS[10][0], "WS_23_Country_Clusters", "tsc:tsl-filter"),
        ("[Action_Highlight_Scenario]", "Highlight Stress Scenario", DASHBOARDS[9][0], "WS_21_Stress_Affordability", "tsc:brush"),
    ]:
        ax = ET.SubElement(actions, "action", {"caption": acap, "name": aid})
        ET.SubElement(ax, "activation", {"auto-clear": "true", "type": "on-select"})
        ET.SubElement(ax, "source", {"dashboard": adb, "type": "sheet", "worksheet": aws})
        cm = ET.SubElement(ax, "command", {"command": acmd})
        ET.SubElement(cm, "param", {"name": "special-fields", "value": "all"})
        ET.SubElement(cm, "param", {"name": "target", "value": adb})

    worksheets = ET.SubElement(root, "worksheets")
    for spec in WORKSHEET_SPECS:
        _add_worksheet(worksheets, spec, all_meta, ds_captions)

    dashboards = ET.SubElement(root, "dashboards")
    next_id = [10]
    for title, subtitle, ws_names in DASHBOARDS:
        _add_dashboard(dashboards, title, subtitle, ws_names, next_id)

    # CRITICAL V4 FIX for Tableau assert 0x2805CF18 (m_windowDoc->HasVisualDoc):
    # Every worksheet referenced by a dashboard MUST have a <window class="worksheet"> entry!
    # hidden="true" keeps bottom tabs clean (only the 12 dashboards visible) while registering all 28 visual docs.
    windows = ET.SubElement(root, "windows")
    for spec in WORKSHEET_SPECS:
        wname = spec[0]
        w_el = ET.SubElement(windows, "window", {"class": "worksheet", "hidden": "true", "name": wname})
        cards = ET.SubElement(w_el, "cards")
        left = ET.SubElement(cards, "edge", {"name": "left"})
        ls = ET.SubElement(left, "strip", {"size": "160"})
        for ctype in ("pages", "filters", "marks"):
            ET.SubElement(ls, "card", {"type": ctype})
        top = ET.SubElement(cards, "edge", {"name": "top"})
        for ctype in ("columns", "rows", "title"):
            ts = ET.SubElement(top, "strip", {"size": "2147483647"})
            ET.SubElement(ts, "card", {"type": ctype})
        ET.SubElement(w_el, "viewpoint")
        ET.SubElement(w_el, "simple-id", {"uuid": "{" + str(uuid.uuid5(uuid.NAMESPACE_DNS, f"aegis360.ws.{wname}")).upper() + "}"})

    for idx, (title, _, ws_names) in enumerate(DASHBOARDS):
        wa = {"class": "dashboard", "name": title}
        if idx == 0:
            wa["maximized"] = "true"
        win = ET.SubElement(windows, "window", wa)
        vps = ET.SubElement(win, "viewpoints")
        for wn in ws_names:
            vp = ET.SubElement(vps, "viewpoint", {"name": wn})
            ET.SubElement(vp, "zoom", {"type": "entire-view"})
        ET.SubElement(win, "active", {"id": "-1"})
        ET.SubElement(win, "simple-id", {"uuid": "{" + str(uuid.uuid5(uuid.NAMESPACE_DNS, f"aegis360.win.{title}")).upper() + "}"})

    raw_xml = ET.tostring(root, encoding="utf-8")
    return minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")


def generate_tableau_artifacts() -> None:
    ensure_dirs()
    twb_xml = _build_workbook_xml(packaged=False)
    twb_safe = TABLEAU_DIR / "AEGIS_360_V4_RECOVERY.twb"
    twb_safe.write_text(twb_xml, encoding="utf-8")
    ET.fromstring(twb_xml.encode("utf-8"))
    print(f"  [OK] V4 RECOV TWB : {twb_safe} ({len(twb_xml):,} bytes)")

    twbx_xml = _build_workbook_xml(packaged=True)
    twbx_safe = TABLEAU_DIR / "AEGIS_360_V4_RECOVERY.twbx"
    with zipfile.ZipFile(twbx_safe, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("AEGIS_360_V4_RECOVERY.twb", twbx_xml.encode("utf-8"))
        for ds_name, _ in DATASOURCE_LIST:
            hp = TABLEAU_EXTRACTS_DIR / f"{ds_name}.hyper"
            if hp.exists():
                zf.write(hp, f"Data/AEGIS_360/{ds_name}.hyper")
    with zipfile.ZipFile(twbx_safe, "r") as zf:
        names = zf.namelist()
    print(f"  [OK] V4 RECOV TWBX : {twbx_safe} ({twbx_safe.stat().st_size:,} bytes, {len(names)} entries)")

    write_json(TABLEAU_SPECS_DIR / "calculated_fields_catalogue.json", [
        {"caption": c[0], "internal_name": c[1], "formula": c[2], "datatype": c[3], "role": c[4],
         "format": c[5], "domain": c[6], "type": c[7], "description": c[8], "owner_ds": c[9]}
        for c in CALCULATED_FIELDS
    ])
    write_json(TABLEAU_SPECS_DIR / "dashboard_layout_specs.json", {
        "version": "V4_RECOVERY",
        "theme": {"canvas": BG_NAVY, "panel": PANEL_SLATE, "cyan": ACCENT_CYAN, "amber": ACCENT_AMBER, "red": ACCENT_RED, "emerald": ACCENT_EMERALD},
        "size": {"minwidth": 1600, "minheight": 900, "sizing_mode": "range"},
        "navigation": "native_tableau_dashboard_tabs",
        "parameters": [{"name": p[0], "caption": p[1], "datatype": p[2], "default": p[4], "domain": p[5]} for p in PARAMETERS],
        "worksheets_count": len(WORKSHEET_SPECS),
        "dashboards": [{"title": d[0], "purpose": d[1], "worksheets": d[2]} for d in DASHBOARDS],
    })
    print(f"  [OK] Updated specs: {len(CALCULATED_FIELDS)} calc fields, {len(WORKSHEET_SPECS)} worksheets, {len(DASHBOARDS)} dashboards.")


if __name__ == "__main__":
    print("=== Building AEGIS 360 V3 SAFE Tableau Workbook (.twb / .twbx) ===")
    generate_tableau_artifacts()
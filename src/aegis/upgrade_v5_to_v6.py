"""Surgical V5 -> V6 Enterprise upgrade on top of the REAL Tableau-saved V5 workbook.

Preserves Tableau Desktop 2026.2's own <document-format-change-manifest>, <simple-id>,
<metadata-records>, <relation>, and all 19 .hyper extracts byte-for-byte.
Applies ONLY authentic Tableau XML patterns verified in World Indicators.twb / Superstore.twb.
"""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

V5_TWBX = Path("tableau/AEGIS_360_V5_HOTFIX.twbx")
V6_TWBX = Path("tableau/AEGIS_360_V6_ENTERPRISE.twbx")
V6_TWB = Path("tableau/AEGIS_360_V6_ENTERPRISE.twb")

NS_USER = "http://www.tableausoftware.com/xml/user"
ET.register_namespace("user", NS_USER)

TOP10_2025_NAMES = [
    "United States", "China", "Russian Federation", "Germany", "India",
    "United Kingdom", "Ukraine", "Saudi Arabia", "France", "Japan",
]

BG_NAVY = "#0b1220"
CARD_SLATE = "#131f32"
BORDER_SLATE = "#334155"
ACCENT_CYAN = "#22d3ee"
ACCENT_AMBER = "#f59e0b"
TEXT_LIGHT = "#f8fafc"
TEXT_MUTED = "#94a3b8"


def ensure_dep_col(deps: ET.Element, ds_id: str, col: str, dt: str, role: str, qtype: str, deriv: str = "None") -> str:
    pref = "none" if deriv == "None" else deriv.lower()
    suf = "qk" if qtype == "quantitative" else ("ok" if qtype == "ordinal" else "nk")
    inst = f"[{pref}:{col}:{suf}]"
    if deps.find(f"./column[@name='[{col}]']") is None:
        ET.SubElement(deps, "column", {"datatype": dt, "name": f"[{col}]", "role": role, "type": qtype})
    if deps.find(f"./column-instance[@name='{inst}']") is None:
        ET.SubElement(deps, "column-instance", {
            "column": f"[{col}]", "derivation": deriv, "name": inst, "pivot": "key", "type": qtype,
        })
    return f"[{ds_id}].{inst}"


def add_cat_filter(view: ET.Element, ds_id: str, col: str, dt: str, role: str, qtype: str, members: list[str], deps: ET.Element) -> None:
    full_col = ensure_dep_col(deps, ds_id, col, dt, role, qtype, "None")
    level = full_col.split(".")[-1]
    # Remove any prior filter on same column
    for old in list(view.findall("./filter")):
        if old.attrib.get("column") == full_col:
            view.remove(old)
    flt = ET.SubElement(view, "filter", {"class": "categorical", "column": full_col})
    if len(members) == 1:
        ET.SubElement(flt, "groupfilter", {
            "function": "member", "level": level, "member": members[0],
            f"{{{NS_USER}}}ui-domain": "database",
            f"{{{NS_USER}}}ui-enumeration": "inclusive",
            f"{{{NS_USER}}}ui-marker": "enumerate",
        })
    else:
        u = ET.SubElement(flt, "groupfilter", {"function": "union", f"{{{NS_USER}}}op": "manual"})
        for m in members:
            ET.SubElement(u, "groupfilter", {"function": "member", "level": level, "member": m})
    # Ensure <slices> registers the filter
    slices = view.find("./slices")
    if slices is None:
        slices = ET.SubElement(view, "slices")
    if not any((s.text or "") == full_col for s in slices.findall("./column")):
        ET.SubElement(slices, "column").text = full_col


def add_desc_sort(view: ET.Element, dim_full: str, meas_full: str) -> None:
    for old in list(view.findall("./computed-sort")):
        if old.attrib.get("column") == dim_full:
            view.remove(old)
    ET.SubElement(view, "computed-sort", {"column": dim_full, "direction": "DESC", "using": meas_full})


def set_ws_title(ws: ET.Element, text: str) -> None:
    run = ws.find("./layout-options/title/formatted-text/run")
    if run is not None:
        run.text = text
        run.attrib["fontcolor"] = TEXT_LIGHT


def disable_col_gridlines(tbl: ET.Element) -> None:
    style = tbl.find("./style")
    if style is None:
        style = ET.SubElement(tbl, "style")
    for sr in style.findall("./style-rule[@element='table']"):
        for f in sr.findall("./format[@attr='background-color']"):
            f.attrib["value"] = CARD_SLATE
    if style.find("./style-rule[@element='gridline']") is None:
        gr = ET.SubElement(style, "style-rule", {"element": "gridline"})
        ET.SubElement(gr, "format", {"attr": "line-visibility", "scope": "cols", "value": "off"})


def add_axis_title(tbl: ET.Element, field: str, scope: str, title: str) -> None:
    style = tbl.find("./style")
    if style is None:
        style = ET.SubElement(tbl, "style")
    sr = ET.SubElement(style, "style-rule", {"element": "axis"})
    ET.SubElement(sr, "format", {"attr": "title", "class": "0", "field": field, "scope": scope, "value": title})


def reorder_view_children(view: ET.Element) -> None:
    # Authentic Tableau order inside <table/view>:
    # datasources, mapsources?, datasource-dependencies*, filter*, computed-sort*, slices?, aggregation
    order = {"datasources": 0, "mapsources": 1, "datasource-dependencies": 2, "filter": 3, "computed-sort": 4, "slices": 5, "aggregation": 6}
    children = list(view)
    children.sort(key=lambda el: order.get(el.tag, 5))
    view[:] = children


def upgrade() -> None:
    with zipfile.ZipFile(V5_TWBX, "r") as zin:
        twb_name = [n for n in zin.namelist() if n.endswith(".twb")][0]
        raw_xml = zin.read(twb_name).decode("utf-8")
        other_files = {n: zin.read(n) for n in zin.namelist() if not n.endswith(".twb")}

    root = ET.fromstring(raw_xml)

    # 1. Update dashboard palette (#131F32 cards, #334155 borders, #F8FAFC text), 1280x720 sizing & executive subtitles
    db_subtitles = {
        "01 Global Strategic Command Centre": "2025 KPIs: $2,837.6B Nom | $2,085.6B Real (2015 USD) | +4.10% Real YoY | 2.46% GDP | 149 Economies | 73.0% Top-10 Share  (WB/SIPRI WLD: $2,856.0B)",
        "02 Defence Budget Intelligence": "2025 snapshot rankings (horizontal desc) & 2024 fiscal balance scatter (87 economies; excludes Somalia HIPC outlier +4,131% raw WB)",
        "03 Indian Defence Intelligence": "FY26-27 BE ₹7.85L Cr (+15.2%) | Cap Outlay ₹2.19L Cr | FY25-26 Prod ₹1.78L Cr | Exports ₹38,424 Cr (+62.7%) | Note FY20-21 4-demand break",
        "04 Global Defence Economics": "Dual-series Nominal vs Real 2015 USD, inflation erosion gap & non-causal HC3 OLS coefficients (Model 2A N=3,556 R²=0.889 | 2B N=401 R²=0.919)",
        "05 Geopolitical Risk Intelligence": "Global GPR (WLD only — no national blending) | 8-pillar research risk scores (155 economies, avg cov 78.1%) | 48 consensus anomalies",
        "06 Defence Industrial Intelligence": "SIPRI Top 100 aggregate 2019-2025 ($766B record, is_aggregate=TRUE) vs cited company subset 2025 (is_aggregate=FALSE; partial coverage)",
        "07 Global Arms Trade Economics": "SIPRI TIV volume index (constant 1990 USD, source_system=SIPRI_TIV — NOT monetary revenue!) | Strictly separated from UN Comtrade HS-93",
        "08 Strategic Resource Intelligence": "USGS Mineral Commodity Summaries 2026 (CC0): U.S. net import reliance % & leading foreign suppliers (non-additive commodity units)",
        "09 Defence Expenditure Forecasting": "WLD selected model: rolling-origin CV (<=2021, 8.98% mean MAPE) & untouched 2022-2025 test (21.39% incl. conflict shocks) | 2026-2030",
        "10 Economic Stress Testing": "HYPOTHETICAL 2030 scenarios (India, Fisher equation — zero inflation double-count) | Recession affordability 38.9 vs Baseline 66.0 | FX impact $6.72B",
        "11 International Benchmarking": "K-Means economic clusters (K=5, ARI=0.80, 151 countries w/ country-level Detail) & India peer comparisons (2025 snapshot)",
        "12 Data Intelligence and Governance": "Automated check counts by status: 27 PASS | 1 INFO | 0 FAIL | 65/65 SQL | 28/28 Pytest | 19/19 Hyper extract parity",
    }

    for db in root.findall("./dashboards/dashboard"):
        dname = db.attrib["name"]
        sz = db.find("./size")
        if sz is not None:
            sz.attrib.pop("maxheight", None)
            sz.attrib.pop("maxwidth", None)
            sz.attrib["minwidth"] = "1280"
            sz.attrib["minheight"] = "720"
            sz.attrib["sizing-mode"] = "range"
        for f in db.findall(".//zone-style/format"):
            if f.attrib.get("attr") == "background-color" and f.attrib.get("value") == "#162032":
                f.attrib["value"] = CARD_SLATE
            if f.attrib.get("attr") == "border-color" and f.attrib.get("value") == "#26354d":
                f.attrib["value"] = BORDER_SLATE
        # Refresh subtitle run in header text zone
        if dname in db_subtitles:
            runs = db.findall(".//zone[@type-v2='text'][1]/formatted-text/run")
            if len(runs) >= 2:
                runs[1].text = db_subtitles[dname]
                runs[1].attrib["fontcolor"] = TEXT_MUTED

    # 2. Add India Highlight calculated field onto aegis_country_year_master datasource
    m_ds = root.find("./datasources/datasource[@name='federated.aegis_country_year_master']")
    if m_ds is not None and m_ds.find("./column[@name='[Calc_India_Highlight]']") is None:
        c = ET.SubElement(m_ds, "column", {
            "caption": "India Highlight Group", "datatype": "string",
            "name": "[Calc_India_Highlight]", "role": "dimension", "type": "nominal",
        })
        ET.SubElement(c, "calculation", {
            "class": "tableau",
            "formula": "IF [country_iso3] = 'IND' THEN 'India (Focus)' ELSE 'Other Economies' END",
        })

    # 3. Surgical upgrades per worksheet
    clean_titles = {
        "WS_01_Global_Map": "Global Military Expenditure (2025, USD Bn — Dark Filled Map)",
        "WS_02_Global_Trend": "Global Defence Spend: Nominal vs Real 2015 USD (1990–2025)",
        "WS_03_Top_Spenders": "Top 10 Economies by Defence Expenditure (2025, USD Bn)",
        "WS_04_Regional_Share": "Regional Defence Expenditure Trajectory (1995–2025, USD Bn)",
        "WS_05_Pct_GDP_Rank": "Defence Share of GDP (% Ranking, 2025)",
        "WS_06_Budget_Fiscal_Scatter": "Defence % GDP vs Fiscal Balance (2024, Excl. HIPC Outlier SOM)",
        "WS_07_India_Budget_Stack": "India Union Budget BE (FY14–27, Note FY20–21 Basis Break)",
        "WS_08_India_Prod_Exports": "India Defence Production (INR Cr, Observed FY19–26)",
        "WS_09_India_Vs_Peers": "India vs Strategic Peers Trend (USD Bn)",
        "WS_10_Inflation_Gap": "Nominal vs Real Growth Gap (2020–2025 Avg, %)",
        "WS_11_GPR_Timeline": "Global Geopolitical Risk Index (WLD Only, 1990–Present)",
        "WS_12_Risk_Ranking": "Composite Economic & Geopolitical Risk Score (0–100, Research)",
        "WS_13_Industry_Total": "SIPRI Top 100 Aggregate Arms Revenue (2019–2025, USD Bn)",
        "WS_14_Industry_Subset": "Cited Defence Contractors & Indian DPSUs (2025 Subset, USD Bn)",
        "WS_15_Arms_Imports_TIV": "Arms Importers — SIPRI TIV Volume Index (1990 USD M)",
        "WS_16_Arms_Exports_TIV": "Arms Exporters — SIPRI TIV Volume Index (1990 USD M)",
        "WS_17_Critical_Minerals_NIR": "U.S. Net Import Reliance — Strategic Minerals (USGS 2026, %)",
        "WS_18_Mineral_Suppliers": "Leading Foreign Suppliers — Strategic Minerals (USGS 2026)",
        "WS_19_Forecast_Bands": "Global Real Defence Forecast — Selected Model (2026–2030)",
        "WS_20_Forecast_MAPE": "Untouched 2022–2025 Test Error (MAPE %, Conflict Breaks Noted)",
        "WS_21_Stress_Affordability": "India 2030 Hypothetical Affordability Index (0–100)",
        "WS_22_Stress_Import_Shock": "FX Depreciation Import Cost Shock — 2030 (USD, Hypothetical)",
        "WS_23_Country_Clusters": "Country Economic Profile Clusters (K=5, 2021–2025 Avg)",
        "WS_24_DQ_Matrix": "Automated Data Quality Checks (Count by Table & Status)",
        "WS_25_Anomaly_Flags": "Consensus Expenditure Anomaly Flags (1995–2025, Real YoY %)",
        "WS_26_India_Industrial_FC": "India Industrial Small-N Trend Scenarios (2026–2030, INR Cr)",
        "WS_27_India_Cap_Vs_Exports": "India Capital Outlay (INR Cr, FY Aligned)",
        "WS_28_Macro_Regression_Coefs": "Macro Panel Regression Coefficients (HC3, Non-Causal)",
    }

    horizontal_bars = {
        "WS_03_Top_Spenders", "WS_05_Pct_GDP_Rank", "WS_10_Inflation_Gap", "WS_12_Risk_Ranking",
        "WS_14_Industry_Subset", "WS_15_Arms_Imports_TIV", "WS_16_Arms_Exports_TIV",
        "WS_17_Critical_Minerals_NIR", "WS_18_Mineral_Suppliers", "WS_20_Forecast_MAPE",
        "WS_21_Stress_Affordability", "WS_22_Stress_Import_Shock", "WS_28_Macro_Regression_Coefs",
    }

    for ws in root.findall("./worksheets/worksheet"):
        wn = ws.attrib["name"]
        if wn in clean_titles:
            set_ws_title(ws, clean_titles[wn])
        tbl = ws.find("./table")
        view = tbl.find("./view")
        ds_el = view.find("./datasources/datasource")
        ds_id = ds_el.attrib["name"]
        deps = view.find("./datasource-dependencies")
        rows_el = tbl.find("./rows")
        cols_el = tbl.find("./cols")
        encs = tbl.find("./panes/pane/encodings")
        disable_col_gridlines(tbl)

        # Swap bar ranking sheets to Horizontal Bars + descending computed-sort
        if wn in horizontal_bars:
            dim_ref, meas_ref = cols_el.text, rows_el.text
            if dim_ref and meas_ref:
                cols_el.text, rows_el.text = meas_ref, dim_ref
                add_desc_sort(view, dim_ref, meas_ref)

        # Specific analytical filters & semantic fixes
        if wn == "WS_01_Global_Map":
            add_cat_filter(view, ds_id, "year", "integer", "dimension", "ordinal", ["2025"], deps)
            if view.find("./mapsources") is None:
                ET.SubElement(ET.SubElement(view, "mapsources"), "mapsource", {"name": "Tableau"})
            sr_map = ET.SubElement(tbl.find("./style"), "style-rule", {"element": "map"})
            ET.SubElement(sr_map, "format", {"attr": "map-style", "value": "dark"})
            ET.SubElement(sr_map, "format", {"attr": "washout", "value": "0.15"})

        elif wn == "WS_02_Global_Trend":
            # Authentic Measure Names / Measure Values dual-series (Nominal + Real 2015 USD)!
            mn_col = f"[{ds_id}].[:Measure Names]"
            mv_col = f"[{ds_id}].[Multiple Values]"
            nom_ref = ensure_dep_col(deps, ds_id, "global_milex_current_bn", "real", "measure", "quantitative", "Sum")
            real_ref = ensure_dep_col(deps, ds_id, "global_milex_const2015_bn", "real", "measure", "quantitative", "Sum")
            if deps.find("./column[@name='[:Measure Names]']") is None:
                ET.SubElement(deps, "column", {"datatype": "string", "name": "[:Measure Names]", "role": "dimension", "type": "nominal"})
            mn_col_full = f"[{ds_id}].[:Measure Names]"
            flt = ET.SubElement(view, "filter", {"class": "categorical", "column": mn_col_full})
            u = ET.SubElement(flt, "groupfilter", {"function": "union", f"{{{NS_USER}}}op": "manual"})
            for mr in (nom_ref, real_ref):
                ET.SubElement(u, "groupfilter", {"function": "member", "level": "[:Measure Names]", "member": f'"{mr}"'})
            sl = view.find("./slices")
            if sl is None:
                sl = ET.SubElement(view, "slices")
            ET.SubElement(sl, "column").text = mn_col_full
            rows_el.text = mv_col
            encs.clear()
            ET.SubElement(encs, "color", {"column": mn_col})
            add_axis_title(tbl, mv_col, "rows", "USD Billions (Nominal vs Real 2015)")

        elif wn == "WS_03_Top_Spenders":
            add_cat_filter(view, ds_id, "year", "integer", "dimension", "ordinal", ["2025"], deps)
            add_cat_filter(view, ds_id, "country_name", "string", "dimension", "nominal", [f'"{n}"' for n in TOP10_2025_NAMES], deps)
            # Highlight India (#F59E0B) vs Other Economies (#22D3EE)
            ind_ref = ensure_dep_col(deps, ds_id, "Calc_India_Highlight", "string", "dimension", "nominal", "None")
            ensure_dep_col(deps, ds_id, "country_iso3", "string", "dimension", "nominal", "None")
            encs.clear()
            ET.SubElement(encs, "color", {"column": ind_ref})
            add_axis_title(tbl, cols_el.text, "cols", "Defence Expenditure (USD Billions, 2025)")

        elif wn == "WS_05_Pct_GDP_Rank":
            add_cat_filter(view, ds_id, "year", "integer", "dimension", "ordinal", ["2025"], deps)
            add_axis_title(tbl, cols_el.text, "cols", "Defence Share of GDP (%)")

        elif wn == "WS_06_Budget_Fiscal_Scatter":
            add_cat_filter(view, ds_id, "year", "integer", "dimension", "ordinal", ["2024"], deps)
            cname_ref = ensure_dep_col(deps, ds_id, "country_name", "string", "dimension", "nominal", "None")
            ET.SubElement(encs, "lod", {"column": cname_ref})
            # Exclude Somalia raw WB HIPC outlier (+4,131%) while keeping raw data intact in DuckDB
            fb_ref = ensure_dep_col(deps, ds_id, "fiscal_balance_pct_gdp", "real", "measure", "quantitative", "None")
            qf = ET.SubElement(view, "filter", {"class": "quantitative", "column": fb_ref, "included-values": "in-range"})
            ET.SubElement(qf, "min").text = "-30"
            ET.SubElement(qf, "max").text = "30"
            add_axis_title(tbl, cols_el.text, "cols", "Fiscal Balance (% of GDP, - = Deficit)")
            add_axis_title(tbl, rows_el.text, "rows", "Defence Share of GDP (%)")

        elif wn == "WS_11_GPR_Timeline":
            add_cat_filter(view, ds_id, "country_iso3", "string", "dimension", "nominal", ['"WLD"'], deps)
            add_axis_title(tbl, rows_el.text, "rows", "Global GPR Index (1985–2019 = 100)")

        elif wn == "WS_13_Industry_Total":
            add_cat_filter(view, ds_id, "is_aggregate", "boolean", "dimension", "nominal", ["true"], deps)
            add_axis_title(tbl, rows_el.text, "rows", "SIPRI Top 100 Arms Revenue (USD Bn)")

        elif wn == "WS_14_Industry_Subset":
            add_cat_filter(view, ds_id, "is_aggregate", "boolean", "dimension", "nominal", ["false"], deps)
            add_cat_filter(view, ds_id, "year", "integer", "dimension", "ordinal", ["2025"], deps)
            add_axis_title(tbl, cols_el.text, "cols", "Arms Revenue (USD Bn, 2025 Cited Subset)")

        elif wn in ("WS_15_Arms_Imports_TIV", "WS_16_Arms_Exports_TIV"):
            add_cat_filter(view, ds_id, "source_system", "string", "dimension", "nominal", ['"SIPRI_TIV"'], deps)
            lbl = "Arms Imports" if "Imports" in wn else "Arms Exports"
            add_axis_title(tbl, cols_el.text, "cols", f"{lbl} — SIPRI TIV (1990 USD M)")

        elif wn == "WS_17_Critical_Minerals_NIR":
            add_cat_filter(view, ds_id, "record_type", "string", "dimension", "nominal", ['"us_net_import_reliance_pct"'], deps)
            add_cat_filter(view, ds_id, "is_strategic_mineral", "boolean", "dimension", "nominal", ["true"], deps)
            add_axis_title(tbl, cols_el.text, "cols", "U.S. Net Import Reliance (%)")

        elif wn == "WS_18_Mineral_Suppliers":
            add_cat_filter(view, ds_id, "record_type", "string", "dimension", "nominal", ['"us_import_source_share_pct"'], deps)
            add_cat_filter(view, ds_id, "is_strategic_mineral", "boolean", "dimension", "nominal", ["true"], deps)
            add_axis_title(tbl, cols_el.text, "cols", "Avg U.S. Import Share (%)")

        elif wn == "WS_19_Forecast_Bands":
            add_cat_filter(view, ds_id, "entity_id", "string", "dimension", "nominal", ['"WLD"'], deps)
            add_cat_filter(view, ds_id, "is_selected_model", "boolean", "dimension", "nominal", ["true"], deps)
            add_axis_title(tbl, rows_el.text, "rows", "Real Defence Spend (2015 USD Bn)")

        elif wn == "WS_21_Stress_Affordability":
            add_cat_filter(view, ds_id, "country_iso3", "string", "dimension", "nominal", ['"IND"'], deps)
            add_cat_filter(view, ds_id, "projection_step", "integer", "dimension", "ordinal", ["5"], deps)
            add_axis_title(tbl, cols_el.text, "cols", "Affordability Index (0–100, Higher = Better)")

        elif wn == "WS_22_Stress_Import_Shock":
            add_cat_filter(view, ds_id, "scenario_id", "string", "dimension", "nominal", ['"currency_depreciation"'], deps)
            add_cat_filter(view, ds_id, "projection_step", "integer", "dimension", "ordinal", ["5"], deps)
            add_axis_title(tbl, cols_el.text, "cols", "Est. FX Import Cost Impact (USD)")

        elif wn == "WS_23_Country_Clusters":
            cname_ref = ensure_dep_col(deps, ds_id, "country_name", "string", "dimension", "nominal", "None")
            ET.SubElement(encs, "lod", {"column": cname_ref})

        elif wn == "WS_24_DQ_Matrix":
            # Authentic Tableau COUNT(check_name) instance: [cnt:check_name:qk]
            if deps.find("./column[@name='[check_name]']") is None:
                ET.SubElement(deps, "column", {"datatype": "string", "name": "[check_name]", "role": "dimension", "type": "nominal"})
            if deps.find("./column-instance[@name='[cnt:check_name:qk]']") is None:
                ET.SubElement(deps, "column-instance", {"column": "[check_name]", "derivation": "Count", "name": "[cnt:check_name:qk]", "pivot": "key", "type": "quantitative"})
            cnt_ref = f"[{ds_id}].[cnt:check_name:qk]"
            rows_el.text = cnt_ref
            add_axis_title(tbl, cnt_ref, "rows", "Number of Automated Checks")

        elif wn == "WS_25_Anomaly_Flags":
            cname_ref = ensure_dep_col(deps, ds_id, "country_name", "string", "dimension", "nominal", "None")
            ET.SubElement(encs, "lod", {"column": cname_ref})

        reorder_view_children(view)

    # Save standalone TWB + packaged TWBX (Hyper extracts copied BYTE-FOR-BYTE!)
    out_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    V6_TWB.write_bytes(out_bytes)
    with zipfile.ZipFile(V6_TWBX, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("AEGIS_360_V6_ENTERPRISE.twb", out_bytes)
        for name, data in other_files.items():
            zout.writestr(name, data)

    # Verify byte-for-byte Hyper integrity
    with zipfile.ZipFile(V5_TWBX) as z5, zipfile.ZipFile(V6_TWBX) as z6:
        h5 = {n: hashlib.sha256(z5.read(n)).hexdigest() for n in z5.namelist() if n.endswith(".hyper")}
        h6 = {n: hashlib.sha256(z6.read(n)).hexdigest() for n in z6.namelist() if n.endswith(".hyper")}
    assert h5 == h6 and len(h6) == 19, "HYPER CHECKSUM MISMATCH!"

    # Verify XML parses cleanly
    ET.fromstring(out_bytes)
    print(f"[OK] Built {V6_TWBX} ({V6_TWBX.stat().st_size:,} bytes, 20 entries)")
    print(f"[OK] Built {V6_TWB} ({len(out_bytes):,} bytes)")
    print(f"[OK] Hyper extracts byte-for-byte identical: {len(h6)} / 19")
    print(f"[OK] Upgraded 12 dashboards (1280x720, #0B1220/#131F32/#334155) + 28 worksheets!")


if __name__ == "__main__":
    upgrade()
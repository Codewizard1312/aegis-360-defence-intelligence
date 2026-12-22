from pathlib import Path

p = Path("src/aegis/build_tableau_workbook.py")
t = p.read_text(encoding="utf-8")

# 1. Add 4 new worksheets so ALL 19 Hyper extracts are actively used (0 unused datasources)
old_ws_end = '    ("WS_24_DQ_Matrix", "aegis_data_quality", "Bar", "Automated Pipeline Data Quality Checks", "table_name", "metric_value", "status", "NONE", "SUM", "color"),\n]'
new_ws_end = '''    ("WS_24_DQ_Matrix", "aegis_data_quality", "Bar", "Automated Pipeline Data Quality Checks", "table_name", "metric_value", "status", "NONE", "SUM", "color"),
    ("WS_25_Anomaly_Flags", "aegis_anomalies", "Circle", "Consensus Expenditure Anomaly Flags (1995-2025)", "year", "milex_yoy_real_pct", "consensus_anomaly", "NONE", "AVG", "color"),
    ("WS_26_India_Industrial_FC", "aegis_india_industrial_fc", "Bar", "India Industrial Small-N Trend Scenarios (2026-2030)", "year", "point_forecast", "metric_name", "NONE", "SUM", "color"),
    ("WS_27_India_Cap_Vs_Exports", "aegis_india_strategic", "Bar", "India Capital Outlay vs Exports (FY Aligned)", "fiscal_year", "capital_outlay_inr_cr", "exports_inr_cr", "NONE", "SUM", "detail"),
    ("WS_28_Macro_Regression_Coefs", "aegis_regression_coefs", "Bar", "Macro Panel Regression Coefficients (HC3, Non-Causal)", "term", "coef", "model", "NONE", "AVG", "color"),
]'''
assert old_ws_end in t, "WS_24 block not found"
t = t.replace(old_ws_end, new_ws_end)

# 2. Wire all 4 new worksheets cleanly into dashboards + sharpen subtitles for honest audit notes
old_db = '''DASHBOARDS = [
    ("01 Global Strategic Command Centre", "Global posture, 1990-2025 trajectory, top economies & regional shares", ["WS_01_Global_Map", "WS_02_Global_Trend", "WS_03_Top_Spenders", "WS_04_Regional_Share"]),
    ("02 Defence Budget Intelligence", "Fiscal burden, % of GDP rankings, debt pressure & budget shares", ["WS_05_Pct_GDP_Rank", "WS_06_Budget_Fiscal_Scatter", "WS_03_Top_Spenders"]),
    ("03 Indian Defence Intelligence", "Union Budget BE FY14-27, production, exports & strategic peer tracking", ["WS_07_India_Budget_Stack", "WS_08_India_Prod_Exports", "WS_09_India_Vs_Peers"]),
    ("04 Global Defence Economics", "Nominal vs real purchasing power, inflation gap & macro drivers", ["WS_02_Global_Trend", "WS_10_Inflation_Gap", "WS_06_Budget_Fiscal_Scatter"]),
    ("05 Geopolitical Risk Intelligence", "Caldara-Iacoviello GPR index, threats/acts & composite risk tiers", ["WS_11_GPR_Timeline", "WS_12_Risk_Ranking", "WS_01_Global_Map"]),
    ("06 Defence Industrial Intelligence", "SIPRI Top 100 aggregate revenues & cited global/Indian primes", ["WS_13_Industry_Total", "WS_14_Industry_Subset"]),
    ("07 Global Arms Trade Economics", "SIPRI TIV imports & exports (separated from UN Comtrade HS-93)", ["WS_15_Arms_Imports_TIV", "WS_16_Arms_Exports_TIV"]),
    ("08 Strategic Resource Intelligence", "USGS MCS 2026 critical minerals import reliance & supplier concentration", ["WS_17_Critical_Minerals_NIR", "WS_18_Mineral_Suppliers"]),
    ("09 Defence Expenditure Forecasting", "2026-2030 projections, uncertainty bands & backtest MAPE metrics", ["WS_19_Forecast_Bands", "WS_20_Forecast_MAPE"]),
    ("10 Economic Stress Testing", "Hypothetical shocks, Fisher real growth, affordability & FX impact", ["WS_21_Stress_Affordability", "WS_22_Stress_Import_Shock"]),
    ("11 International Benchmarking", "K-Means economic clusters (K=5), peer comparison & GDP share", ["WS_23_Country_Clusters", "WS_05_Pct_GDP_Rank", "WS_09_India_Vs_Peers"]),
    ("12 Data Intelligence and Governance", "Automated integrity checks, coverage audit & source provenance", ["WS_24_DQ_Matrix", "WS_12_Risk_Ranking"]),
]'''
new_db = '''DASHBOARDS = [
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
    ("11 International Benchmarking", "K-Means economic clusters (K=5, ARI=0.83), peer comparison & GDP share", ["WS_23_Country_Clusters", "WS_05_Pct_GDP_Rank", "WS_09_India_Vs_Peers"]),
    ("12 Data Intelligence and Governance", "Automated integrity checks, coverage warnings & source provenance", ["WS_24_DQ_Matrix", "WS_12_Risk_Ranking"]),
]'''
assert old_db in t, "DASHBOARDS block not found"
t = t.replace(old_db, new_db)

# 3. Attach ONLY calculated fields whose owner_ds matches ds_name
old_calc_call = 'include_calcs=(ds_name == "aegis_country_year_master")'
new_calc_call = 'owner_ds=ds_name'
t = t.replace(
    'def _add_hyper_datasource(ds_parent: ET.Element, ds_name: str, caption: str,\n                          hyper_rel_path: str, df: pd.DataFrame, include_calcs: bool)',
    'def _add_hyper_datasource(ds_parent: ET.Element, ds_name: str, caption: str,\n                          hyper_rel_path: str, df: pd.DataFrame, owner_ds: str)',
)
t = t.replace(old_calc_call, new_calc_call)
old_calc_loop = '''    if include_calcs:
        for cap, iname, formula, dt, role, fmt, domain, kind, desc in CALCULATED_FIELDS:'''
new_calc_loop = '''    for cap, iname, formula, dt, role, fmt, domain, kind, desc, ods in CALCULATED_FIELDS:
        if ods != owner_ds:
            continue'''
t = t.replace(old_calc_loop, new_calc_loop)
t = t.replace(
    '        for cap, iname, formula, dt, role, fmt, domain, kind, desc in CALCULATED_FIELDS:',
    '        for cap, iname, formula, dt, role, fmt, domain, kind, desc, ods in CALCULATED_FIELDS:',
)
# Fix indentation of body inside loop
t = t.replace(
    '''    for cap, iname, formula, dt, role, fmt, domain, kind, desc, ods in CALCULATED_FIELDS:
        if ods != owner_ds:
            continue
            attrs = {"caption": cap, "datatype": dt, "name": iname, "role": role, "type": "quantitative" if role == "measure" else "nominal"}
            if fmt:
                attrs["default-format"] = fmt
            cnode = ET.SubElement(ds, "column", attrs)
            ET.SubElement(cnode, "calculation", {"class": "tableau", "formula": formula})
            dnode = ET.SubElement(cnode, "desc")
            ft = ET.SubElement(dnode, "formatted-text")
            ET.SubElement(ft, "run").text = f"[{domain} | {kind}] {desc}"''',
    '''    for cap, iname, formula, dt, role, fmt, domain, kind, desc, ods in CALCULATED_FIELDS:
        if ods != owner_ds:
            continue
        attrs = {"caption": cap, "datatype": dt, "name": iname, "role": role, "type": "quantitative" if role == "measure" else "nominal"}
        if fmt:
            attrs["default-format"] = fmt
        cnode = ET.SubElement(ds, "column", attrs)
        ET.SubElement(cnode, "calculation", {"class": "tableau", "formula": formula})
        dnode = ET.SubElement(cnode, "desc")
        ft = ET.SubElement(dnode, "formatted-text")
        ET.SubElement(ft, "run").text = f"[{domain} | {kind}] {desc}"''',
)

# 4. Add Navigation buttons (Prev / Home / Next) into dashboard header strip
old_hdr_end = '    hdr = ET.SubElement(root_z, "zone", {"h": "9000", "id": gid(), "type-v2": "text", "w": "98000", "x": "1000", "y": "1000"})'
new_hdr_end = '    hdr = ET.SubElement(root_z, "zone", {"h": "9000", "id": gid(), "type-v2": "text", "w": "74000", "x": "1000", "y": "1000"})'
assert old_hdr_end in t, "hdr zone not found"
t = t.replace(old_hdr_end, new_hdr_end)

old_add_db_sig = 'def _add_dashboard(db_parent: ET.Element, title: str, subtitle: str, ws_names: list[str], next_id: list[int]) -> None:'
new_add_db_sig = 'def _add_dashboard(db_parent: ET.Element, title: str, subtitle: str, ws_names: list[str], next_id: list[int], idx: int, all_titles: list[str]) -> None:'
t = t.replace(old_add_db_sig, new_add_db_sig)

old_main_grid = '    # Main content grid (y=11000..93000, h=82000)'
nav_block = '''    # Genuine Tableau Navigation Button zones (Prev / Home / Next)
    nav_targets = [
        ("◀ Prev", all_titles[(idx - 1) % len(all_titles)], 76000),
        ("⌂ Home", all_titles[0], 83700),
        ("Next ▶", all_titles[(idx + 1) % len(all_titles)], 91400),
    ]
    for label, target_db, nx in nav_targets:
        nb = ET.SubElement(root_z, "zone", {"h": "9000", "id": gid(), "type-v2": "dashboard-object", "w": "7400", "x": str(nx), "y": "1000"})
        btn = ET.SubElement(nb, "button", {"action": f"tabdoc:goto-sheet window-id=&quot;{target_db}&quot;"})
        bs = ET.SubElement(btn, "button-visual-state")
        ET.SubElement(bs, "caption").text = label
        bzs = ET.SubElement(nb, "zone-style")
        ET.SubElement(bzs, "format", {"attr": "background-color", "value": PANEL_SLATE})
        ET.SubElement(bzs, "format", {"attr": "border-color", "value": ACCENT_CYAN})
        ET.SubElement(bzs, "format", {"attr": "border-style", "value": "solid"})
        ET.SubElement(bzs, "format", {"attr": "border-width", "value": "1"})

    # Main content grid (y=11000..93000, h=82000)'''
assert old_main_grid in t, "main grid marker not found"
t = t.replace(old_main_grid, nav_block)

t = t.replace(
    '    for title, subtitle, ws_names in DASHBOARDS:\n        _add_dashboard(dashboards, title, subtitle, ws_names, next_id)',
    '    all_titles = [d[0] for d in DASHBOARDS]\n    for idx, (title, subtitle, ws_names) in enumerate(DASHBOARDS):\n        _add_dashboard(dashboards, title, subtitle, ws_names, next_id, idx, all_titles)',
)

# 5. Add extra interactive cross-filter / highlight actions (total 5 actions)
old_act_end = '    ET.SubElement(cmd2, "param", {"name": "special-fields", "value": "all"})'
new_act_end = '''    ET.SubElement(cmd2, "param", {"name": "special-fields", "value": "all"})

    for aid, acap, adb, aws, acmd in [
        ("[Action_Filter_Risk_Tier]", "Filter by Risk Tier", DASHBOARDS[4][0], "WS_12_Risk_Ranking", "tsc:tsl-filter"),
        ("[Action_Filter_Cluster]", "Filter by Economic Cluster", DASHBOARDS[10][0], "WS_23_Country_Clusters", "tsc:tsl-filter"),
        ("[Action_Highlight_Scenario]", "Highlight Stress Scenario", DASHBOARDS[9][0], "WS_21_Stress_Affordability", "tsc:brush"),
    ]:
        ax = ET.SubElement(actions, "action", {"caption": acap, "name": aid})
        ET.SubElement(ax, "activation", {"auto-clear": "true", "type": "on-select"})
        ET.SubElement(ax, "source", {"dashboard": adb, "type": "sheet", "worksheet": aws})
        cm = ET.SubElement(ax, "command", {"command": acmd})
        ET.SubElement(cm, "param", {"name": "special-fields", "value": "all"})'''
assert old_act_end in t, "action end not found"
t = t.replace(old_act_end, new_act_end)

# 6. Update JSON catalogue exporter to include owner_ds
t = t.replace(
    '{"caption": c[0], "internal_name": c[1], "formula": c[2], "datatype": c[3], "role": c[4], "format": c[5], "domain": c[6], "type": c[7], "description": c[8]}',
    '{"caption": c[0], "internal_name": c[1], "formula": c[2], "datatype": c[3], "role": c[4], "format": c[5], "domain": c[6], "type": c[7], "description": c[8], "owner_ds": c[9]}',
)

p.write_text(t, encoding="utf-8")
print("Upgraded build_tableau_workbook.py to V2 cleanly!")
"""AEGIS 360 Modular ETL & DuckDB Data Warehouse Builder."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Any

import duckdb
import numpy as np
import pandas as pd

from .common import (
    CLEANED_DIR, COUNTRY_NAME_TO_ISO3, DUCKDB_PATH, END_YEAR, FOCUS_COUNTRIES,
    G7_ISO3, G20_ISO3, GPR_COLUMN_TO_ISO3, HISTORICAL_COUNTRY_NOTES,
    INTERIM_DIR, NATO_ISO3, BRICS_ISO3, RAW_DIR, SQL_DIR, START_YEAR,
    STRATEGIC_MINERALS, WB_AGGREGATE_CODES, ensure_dirs, read_json, utc_now_iso,
)
from .official_curated import (
    get_india_budget_df, get_india_production_df, get_industry_revenue_df,
)


def _to_parquet(df: pd.DataFrame, name: str) -> Path:
    path = INTERIM_DIR / f"{name}.parquet"
    df.to_parquet(path, index=False)
    return path


def _safe_float(val: Any) -> float | None:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    s = str(val).strip().replace(",", "").replace("$", "").replace("%", "")
    if s in ("", "NA", "W", "--", "E", "XX", "nan", "None", "null", "Less than 1/2 unit"):
        return None
    try:
        return float(s)
    except ValueError:
        m = re.match(r"^[><~]?\s*(-?\d+(?:\.\d+)?)", s)
        return float(m.group(1)) if m else None


def build_dim_region_and_country() -> tuple[pd.DataFrame, pd.DataFrame]:
    data = read_json(RAW_DIR / "world_bank" / "countries.json")
    items = data[1] if isinstance(data, list) and len(data) > 1 else []
    macro_map = {
        "EAS": "Asia-Pacific", "SAS": "South Asia", "ECS": "Europe & Eurasia",
        "NAC": "North America", "LCN": "Latin America & Caribbean",
        "MEA": "Middle East & North Africa", "SSF": "Sub-Saharan Africa",
    }
    regions_seen, countries = {}, []
    for it in items:
        iso3 = (it.get("id") or "").strip().upper()
        reg = it.get("region") or {}
        reg_code = (reg.get("id") or "NA").strip()
        reg_name = (reg.get("value") or "Unknown").strip()
        if reg_code == "NA" or iso3 in WB_AGGREGATE_CODES or len(iso3) != 3:
            continue
        regions_seen[reg_code] = {
            "region_code": reg_code, "region_name": reg_name,
            "macro_region": macro_map.get(reg_code, reg_name),
        }
        inc = it.get("incomeLevel") or {}
        countries.append({
            "country_iso3": iso3, "country_iso2": (it.get("iso2Code") or "").strip(),
            "country_name": (it.get("name") or iso3).strip(),
            "region_code": reg_code, "region_name": reg_name,
            "income_level_code": (inc.get("id") or "").strip(),
            "income_level_name": (inc.get("value") or "").strip(),
            "capital_city": (it.get("capitalCity") or "").strip(),
            "longitude": _safe_float(it.get("longitude")),
            "latitude": _safe_float(it.get("latitude")),
            "is_focus_country": iso3 in FOCUS_COUNTRIES,
            "is_nato_member": iso3 in NATO_ISO3,
            "is_brics_member": iso3 in BRICS_ISO3,
            "is_g7_member": iso3 in G7_ISO3,
            "is_g20_member": iso3 in G20_ISO3,
            "historical_note": HISTORICAL_COUNTRY_NOTES.get(iso3),
        })
    if "TWN" not in {c["country_iso3"] for c in countries}:
        regions_seen.setdefault("EAS", {"region_code": "EAS", "region_name": "East Asia & Pacific", "macro_region": "Asia-Pacific"})
        countries.append({
            "country_iso3": "TWN", "country_iso2": "TW", "country_name": "Taiwan",
            "region_code": "EAS", "region_name": "East Asia & Pacific",
            "income_level_code": "HIC", "income_level_name": "High income",
            "capital_city": "Taipei", "longitude": 121.565, "latitude": 25.033,
            "is_focus_country": True, "is_nato_member": False, "is_brics_member": False,
            "is_g7_member": False, "is_g20_member": False,
            "historical_note": "Added for GPR & critical mineral analytics; absent from WB WDI country list.",
        })
    return (
        pd.DataFrame(sorted(regions_seen.values(), key=lambda x: x["region_code"])),
        pd.DataFrame(countries).drop_duplicates("country_iso3").sort_values("country_iso3").reset_index(drop=True),
    )


def build_dim_date() -> pd.DataFrame:
    rows = []
    for y in range(START_YEAR, 2036):
        if y <= 2000:
            era = "Post-Cold War Transition (1990-2000)"
        elif y <= 2013:
            era = "Global Security Expansion (2001-2013)"
        elif y <= 2021:
            era = "Strategic Rebalancing (2014-2021)"
        elif y <= END_YEAR:
            era = "Heightened Volatility (2022-2025)"
        else:
            era = "Projection / Scenario Horizon (2026-2035)"
        rows.append({
            "year": y, "decade_label": f"{(y // 10) * 10}s", "era_label": era,
            "is_observed_window": y <= END_YEAR, "is_forecast_window": y > END_YEAR,
            "india_fy_label": f"FY {y}-{str(y + 1)[-2:]}",
        })
    return pd.DataFrame(rows)


def build_dim_currency() -> pd.DataFrame:
    return pd.DataFrame([
        ("USD", "US Dollar", "$", True), ("EUR", "Euro", "€", True),
        ("GBP", "British Pound Sterling", "£", True), ("INR", "Indian Rupee", "₹", False),
        ("CNY", "Chinese Yuan", "¥", True), ("JPY", "Japanese Yen", "¥", True),
        ("RUB", "Russian Ruble", "₽", False), ("KRW", "South Korean Won", "₩", False),
        ("LCU", "Local Currency Unit", "", False), ("TIV", "SIPRI Trend-Indicator Value (1990 USD)", "TIV", False),
    ], columns=["currency_code", "currency_name", "symbol", "is_reserve_anchor"])


def build_dim_source() -> pd.DataFrame:
    prov_path = RAW_DIR / "provenance_registry.json"
    pdates = {s["dataset_id"]: s.get("publication_date", "") for s in (read_json(prov_path).get("sources", []) if prov_path.exists() else [])}
    return pd.DataFrame([
        ("SIPRI_WB_WDI", "SIPRI Military Expenditure & Arms Transfers via WB WDI", "SIPRI / World Bank", "https://api.worldbank.org/v2/country/all/indicator/MS.MIL.XPND.CD", "CC BY 4.0 (WB); SIPRI attribution", "Annual", pdates.get("wb_wdi_panel", "2026-12-16"), "1990-2025; milex USD, % GDP, % govt exp, LCU, TIV imports/exports."),
        ("WB_WDI", "World Bank World Development Indicators", "World Bank / IMF / IEA", "https://data.worldbank.org/indicator", "CC BY 4.0", "Annual", pdates.get("wb_wdi_panel", "2026-12-16"), "1990-2025; GDP, CPI, debt, fiscal, FX, reserves, energy imports."),
        ("WB_WGI", "Worldwide Governance Indicators (Source 3)", "World Bank", "https://www.govindicators.org", "CC BY 4.0", "Annual", pdates.get("wb_wgi_panel", "2026"), "1996-2025; GOV_WGI_*.EST (-2.5 to +2.5) and PV.SC (0-100)."),
        ("GPR_CI", "Caldara & Iacoviello Geopolitical Risk Index", "Caldara & Iacoviello", "https://www.matteoiacoviello.com/gpr.htm", "Open academic/public with citation", "Monthly", pdates.get("gpr_index", "2026"), "Global GPR, GPRT, GPRA & 44 countries."),
        ("USGS_MCS2026", "USGS Mineral Commodity Summaries 2026", "USGS (NMIC)", "https://doi.org/10.5066/P1WKQ63T", "CC0 1.0 Public Domain", "Annual", "2026", "World mine production, reserves, US NIR & critical minerals."),
        ("UN_COMTRADE", "UN Comtrade Public Preview (HS-93)", "UN Statistics Division", "https://comtradeplus.un.org/", "UN Comtrade Terms of Use", "Annual", "2024", "HS-93 customs value USD; incompatible with SIPRI TIV."),
        ("INDIA_MOD_PIB", "India Union Budget, MoD, DDP & PIB Releases", "Government of India", "https://pib.gov.in/", "Public Official Releases", "Annual", "2026", "BE FY14-15 to FY26-27; prod/exports FY13-14 to FY25-26 + FY29 target."),
        ("SIPRI_ARMS_IND", "SIPRI Arms Industry Top 100 Releases", "SIPRI", "https://www.sipri.org/databases/arms-industry", "SIPRI Terms (attribution)", "Annual", "2026", "Aggregate 2019-2025 totals & cited company highlights."),
    ], columns=["source_id", "source_name", "organization", "url", "license_summary", "update_frequency", "publication_date", "coverage_notes"])


def build_dim_indicator() -> pd.DataFrame:
    return pd.DataFrame([
        ("MS.MIL.XPND.CD", "Military expenditure (current USD)", "Defence Spending", "USD", "SIPRI_WB_WDI", "observed", "SIPRI definition."),
        ("MS.MIL.XPND.GD.ZS", "Military expenditure (% of GDP)", "Defence Spending", "% GDP", "SIPRI_WB_WDI", "observed", "Nominal ratio."),
        ("MS.MIL.XPND.ZS", "Military expenditure (% of govt exp)", "Fiscal Burden", "% Govt Exp", "SIPRI_WB_WDI", "observed", "General govt share."),
        ("MS.MIL.XPND.CN", "Military expenditure (current LCU)", "Defence Spending", "LCU", "SIPRI_WB_WDI", "observed", "Local currency."),
        ("MILEX_CONST_2015_USD", "Military expenditure (constant 2015 USD)", "Defence Spending", "2015 USD", "SIPRI_WB_WDI", "derived", "US CPI deflated (2015=100)."),
        ("MS.MIL.MPRT.KD", "Arms imports (SIPRI TIV)", "Defence Trade", "1990 USD TIV", "SIPRI_WB_WDI", "observed", "Volume index, NOT sale price."),
        ("MS.MIL.XPRT.KD", "Arms exports (SIPRI TIV)", "Defence Trade", "1990 USD TIV", "SIPRI_WB_WDI", "observed", "Volume index, NOT sale price."),
        ("NY.GDP.MKTP.CD", "GDP (current USD)", "Macroeconomics", "USD", "WB_WDI", "observed", "Official FX."),
        ("NY.GDP.MKTP.KD", "GDP (constant 2015 USD)", "Macroeconomics", "2015 USD", "WB_WDI", "observed", "Real GDP."),
        ("NY.GDP.MKTP.KD.ZG", "GDP growth (annual %)", "Macroeconomics", "%", "WB_WDI", "observed", "Real growth."),
        ("FP.CPI.TOTL.ZG", "CPI inflation (annual %)", "Macroeconomics", "%", "WB_WDI", "observed", "Annual avg CPI."),
        ("GC.DOD.TOTL.GD.ZS", "Central govt debt (% of GDP)", "Fiscal Burden", "% GDP", "WB_WDI", "observed", "Central govt stock."),
        ("GC.NLD.TOTL.GD.ZS", "Fiscal balance (% of GDP)", "Fiscal Burden", "% GDP", "WB_WDI", "observed", "Negative = deficit."),
        ("GC.XPN.INTP.RV.ZS", "Interest payments (% of revenue)", "Fiscal Burden", "% Rev", "WB_WDI", "observed", "Debt service."),
        ("EG.IMP.CONS.ZS", "Net energy imports (% energy use)", "Resources", "% Energy", "WB_WDI", "observed", "Negative = exporter."),
        ("PA.NUS.FCRF", "Official exchange rate (LCU/USD)", "Macroeconomics", "LCU/USD", "WB_WDI", "observed", "Period avg."),
        ("GOV_WGI_PV.EST", "Political stability estimate", "Governance", "-2.5 to +2.5", "WB_WGI", "observed", "Higher = stabler."),
        ("GPR", "Global Geopolitical Risk Index", "Geopolitical Risk", "Index", "GPR_CI", "observed", "1985-2019=100."),
        ("GPRC", "Country Geopolitical Risk Index", "Geopolitical Risk", "Share %", "GPR_CI", "observed", "44 countries."),
        ("HS93_IMPORTS_USD", "HS-93 Arms & Ammo Imports", "Defence Trade", "USD", "UN_COMTRADE", "observed", "Customs value."),
    ], columns=["indicator_code", "indicator_name", "domain", "unit", "source_id", "measurement_type", "methodology_note"])


def build_dim_industry_and_company(ind_rev: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    sectors = sorted(ind_rev["industry_sector"].dropna().unique().tolist())
    sector_to_id = {s: f"IND_{i:02d}" for i, s in enumerate(sectors, start=1)}
    dim_ind = pd.DataFrame([
        {"industry_id": iid, "industry_name": s, "domain_group": "Aggregate" if "Aggregate" in s else "Defence Prime / Systems"}
        for s, iid in sector_to_id.items()
    ])
    comp_rows = []
    for name, grp in ind_rev.groupby("company_name"):
        first = grp.iloc[0]
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")[:32]
        iso3 = first["country_iso3"]
        own = "Aggregate" if first["is_aggregate"] else ("PSU/State-Owned" if iso3 == "IND" else "Publicly Listed / Private")
        comp_rows.append({
            "company_id": f"CMP_{slug}", "company_name": name, "country_iso3": iso3,
            "industry_id": sector_to_id.get(first["industry_sector"], "IND_01"),
            "is_aggregate": bool(first["is_aggregate"]), "ownership_type": own,
        })
    return dim_ind, pd.DataFrame(comp_rows).drop_duplicates("company_id").reset_index(drop=True)

def load_wdi_wide(valid_iso3: set[str]) -> pd.DataFrame:
    raw = pd.read_csv(RAW_DIR / "world_bank" / "wdi_panel_1990_2025.csv")
    raw = raw[raw["country_iso3"].isin(valid_iso3)].drop_duplicates(["country_iso3", "year", "indicator_code"], keep="last")
    wide = raw.pivot_table(index=["country_iso3", "year"], columns="indicator_code", values="value", aggfunc="first").reset_index()
    wide.columns.name = None
    return wide


def _col(df: pd.DataFrame, name: str) -> pd.Series:
    return df[name] if name in df.columns else pd.Series(np.nan, index=df.index)


def build_defence_and_macro(wide: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    us_ref = wide[wide["country_iso3"] == "USA"][["year", "FP.CPI.TOTL", "NY.GDP.DEFL.ZS"]].sort_values("year").copy()
    base_s = us_ref.loc[us_ref["year"] == 2015, "FP.CPI.TOTL"].dropna()
    base_val = float(base_s.iloc[0]) if len(base_s) else 100.0
    us_ref["us_cpi_deflator_factor"] = us_ref["FP.CPI.TOTL"] / base_val
    # Chain missing tail year (e.g. 2025) from observed US GDP deflator growth so 2025 real USD is not NaN
    us_ref = us_ref.reset_index(drop=True)
    for i in range(1, len(us_ref)):
        if pd.isna(us_ref.loc[i, "us_cpi_deflator_factor"]) and pd.notna(us_ref.loc[i - 1, "us_cpi_deflator_factor"]):
            d_cur, d_prev = us_ref.loc[i, "NY.GDP.DEFL.ZS"], us_ref.loc[i - 1, "NY.GDP.DEFL.ZS"]
            if pd.notna(d_cur) and pd.notna(d_prev) and d_prev > 0:
                us_ref.loc[i, "us_cpi_deflator_factor"] = us_ref.loc[i - 1, "us_cpi_deflator_factor"] * (d_cur / d_prev)
    merged = wide.merge(us_ref[["year", "us_cpi_deflator_factor"]], on="year", how="left")

    fact_macro = pd.DataFrame({
        "country_iso3": merged["country_iso3"], "year": merged["year"].astype(int),
        "gdp_current_usd": _col(merged, "NY.GDP.MKTP.CD"),
        "gdp_constant_2015_usd": _col(merged, "NY.GDP.MKTP.KD"),
        "gdp_growth_pct": _col(merged, "NY.GDP.MKTP.KD.ZG"),
        "gdp_deflator_index": _col(merged, "NY.GDP.DEFL.ZS"),
        "cpi_inflation_pct": _col(merged, "FP.CPI.TOTL.ZG"),
        "cpi_index_2010": _col(merged, "FP.CPI.TOTL"),
        "population": _col(merged, "SP.POP.TOTL"),
        "fx_lcu_per_usd": _col(merged, "PA.NUS.FCRF"),
        "public_debt_pct_gdp": _col(merged, "GC.DOD.TOTL.GD.ZS"),
        "fiscal_balance_pct_gdp": _col(merged, "GC.NLD.TOTL.GD.ZS"),
        "gov_expense_pct_gdp": _col(merged, "GC.XPN.TOTL.GD.ZS"),
        "interest_pct_revenue": _col(merged, "GC.XPN.INTP.RV.ZS"),
        "gov_revenue_pct_gdp": _col(merged, "GC.REV.XGRT.GD.ZS"),
        "trade_pct_gdp": _col(merged, "NE.TRD.GNFS.ZS"),
        "current_account_pct_gdp": _col(merged, "BN.CAB.XOKA.GD.ZS"),
        "fx_reserves_usd": _col(merged, "FI.RES.TOTL.CD"),
        "energy_imports_net_pct": _col(merged, "EG.IMP.CONS.ZS"),
        "energy_use_pcap_kgoe": _col(merged, "EG.USE.PCAP.KG.OE"),
        "us_cpi_deflator_factor": _col(merged, "us_cpi_deflator_factor"),
        "data_status": "observed_official", "source_id": "WB_WDI",
    })
    fact_macro["gdp_per_capita_usd"] = np.where(fact_macro["population"] > 0, fact_macro["gdp_current_usd"] / fact_macro["population"], np.nan)

    mcur = _col(merged, "MS.MIL.XPND.CD")
    mconst = np.where(merged["us_cpi_deflator_factor"] > 0, mcur / merged["us_cpi_deflator_factor"], np.nan)
    pop = _col(merged, "SP.POP.TOTL")
    fact_def = pd.DataFrame({
        "country_iso3": merged["country_iso3"], "year": merged["year"].astype(int),
        "milex_current_usd": mcur, "milex_constant_2015_usd": mconst,
        "milex_current_lcu": _col(merged, "MS.MIL.XPND.CN"),
        "milex_pct_gdp": _col(merged, "MS.MIL.XPND.GD.ZS"),
        "milex_pct_gov_exp": _col(merged, "MS.MIL.XPND.ZS"),
        "milex_per_capita_usd": np.where(pop > 0, mcur / pop, np.nan),
        "armed_forces_total": _col(merged, "MS.MIL.TOTL.P1"),
        "armed_forces_pct_labor": _col(merged, "MS.MIL.TOTL.TF.ZS"),
        "data_status": "observed_sipri_derived_const_usd", "source_id": "SIPRI_WB_WDI",
    }).dropna(subset=["milex_current_usd", "milex_pct_gdp", "milex_pct_gov_exp", "armed_forces_total"], how="all")
    fact_def = fact_def.sort_values(["country_iso3", "year"]).reset_index(drop=True)
    fact_def["milex_yoy_nominal_pct"] = (fact_def.groupby("country_iso3")["milex_current_usd"].pct_change(fill_method=None) * 100.0).replace([np.inf, -np.inf], np.nan)
    fact_def["milex_yoy_real_pct"] = (fact_def.groupby("country_iso3")["milex_constant_2015_usd"].pct_change(fill_method=None) * 100.0).replace([np.inf, -np.inf], np.nan)
    yr_tot = fact_def.groupby("year")["milex_current_usd"].transform("sum")
    fact_def["global_share_pct"] = np.where(yr_tot > 0, fact_def["milex_current_usd"] / yr_tot * 100.0, np.nan)
    return fact_def, fact_macro


def build_fact_defence_trade(wide: pd.DataFrame, fact_def: pd.DataFrame) -> pd.DataFrame:
    tiv = pd.DataFrame({
        "country_iso3": wide["country_iso3"], "year": wide["year"].astype(int),
        "source_system": "SIPRI_TIV",
        "arms_imports_tiv_usd": _col(wide, "MS.MIL.MPRT.KD"),
        "arms_exports_tiv_usd": _col(wide, "MS.MIL.XPRT.KD"),
    }).dropna(subset=["arms_imports_tiv_usd", "arms_exports_tiv_usd"], how="all").copy()
    tiv["net_arms_tiv_usd"] = tiv["arms_exports_tiv_usd"].fillna(0) - tiv["arms_imports_tiv_usd"].fillna(0)
    tiv["hs93_imports_usd"] = np.nan
    tiv["hs93_exports_usd"] = np.nan
    tiv["hs93_partner_count"] = pd.NA
    tiv["hs93_top_partner_share"] = np.nan
    tiv = tiv.merge(fact_def[["country_iso3", "year", "milex_current_usd"]], on=["country_iso3", "year"], how="left")
    tiv["arms_import_per_milex"] = np.where(tiv["milex_current_usd"] > 0, tiv["arms_imports_tiv_usd"] / tiv["milex_current_usd"] * 100.0, np.nan)
    tiv = tiv.drop(columns=["milex_current_usd"])
    tiv["data_status"] = "observed_sipri_tiv"
    tiv["source_id"] = "SIPRI_WB_WDI"
    frames = [tiv]

    ct_path = RAW_DIR / "un_comtrade" / "hs93_arms_trade_preview.csv"
    if ct_path.exists() and ct_path.stat().st_size > 20:
        ct = pd.read_csv(ct_path)
        if not ct.empty and "reporter_iso3" in ct.columns:
            ct["primary_value_usd"] = pd.to_numeric(ct["primary_value_usd"], errors="coerce")
            ct["partner_code"] = pd.to_numeric(ct["partner_code"], errors="coerce")
            ct["year"] = pd.to_numeric(ct["year"], errors="coerce")
            cw = ct[ct["partner_code"] == 0]
            cp = ct[(ct["partner_code"] != 0) & (ct["flow_code"] == "M")]
            mw = cw[cw["flow_code"] == "M"].groupby(["reporter_iso3", "year"], as_index=False)["primary_value_usd"].sum().rename(columns={"primary_value_usd": "hs93_imports_usd"})
            xw = cw[cw["flow_code"] == "X"].groupby(["reporter_iso3", "year"], as_index=False)["primary_value_usd"].sum().rename(columns={"primary_value_usd": "hs93_exports_usd"})
            ps = []
            for (rep, yr), g in cp.groupby(["reporter_iso3", "year"]):
                tot, top = g["primary_value_usd"].sum(), g["primary_value_usd"].max()
                ps.append({"reporter_iso3": rep, "year": yr, "hs93_partner_count": int(g["partner_code"].nunique()), "hs93_top_partner_share": float(top / tot * 100.0) if tot > 0 else np.nan})
            hs = mw.merge(xw, on=["reporter_iso3", "year"], how="outer").merge(
                pd.DataFrame(ps) if ps else pd.DataFrame(columns=["reporter_iso3", "year", "hs93_partner_count", "hs93_top_partner_share"]),
                on=["reporter_iso3", "year"], how="outer",
            ).rename(columns={"reporter_iso3": "country_iso3"})
            if not hs.empty:
                hs["year"] = hs["year"].astype(int)
                hs["source_system"] = "UN_COMTRADE_HS93"
                hs["arms_imports_tiv_usd"] = np.nan
                hs["arms_exports_tiv_usd"] = np.nan
                hs["net_arms_tiv_usd"] = np.nan
                hs["arms_import_per_milex"] = np.nan
                hs["data_status"] = "observed_customs_preview"
                hs["source_id"] = "UN_COMTRADE"
                frames.append(hs)
    return pd.concat(frames, ignore_index=True).drop_duplicates(["country_iso3", "year", "source_system"], keep="first")


def build_fact_gpr() -> pd.DataFrame:
    df = pd.read_excel(RAW_DIR / "gpr" / "data_gpr_export.xls", engine="xlrd")
    df["date"] = pd.to_datetime(df["month"], errors="coerce")
    df = df.dropna(subset=["date"]).copy()
    df["year"] = df["date"].dt.year.astype(int)
    df = df[df["year"] >= START_YEAR]
    rows = []
    for yr, g in df.groupby("year"):
        v = pd.to_numeric(g["GPR"], errors="coerce").dropna()
        if not v.empty:
            rows.append({
                "country_iso3": "WLD", "year": int(yr), "gpr_index_mean": float(v.mean()),
                "gpr_index_max": float(v.max()), "gpr_index_min": float(v.min()),
                "gpr_threats_mean": float(pd.to_numeric(g["GPRT"], errors="coerce").mean()) if "GPRT" in g.columns else np.nan,
                "gpr_acts_mean": float(pd.to_numeric(g["GPRA"], errors="coerce").mean()) if "GPRA" in g.columns else np.nan,
                "observations_months": int(len(v)), "data_status": "observed_official", "source_id": "GPR_CI",
            })
    for col_name, iso3 in GPR_COLUMN_TO_ISO3.items():
        if col_name not in df.columns:
            continue
        for yr, g in df.groupby("year"):
            v = pd.to_numeric(g[col_name], errors="coerce").dropna()
            if not v.empty:
                rows.append({
                    "country_iso3": iso3, "year": int(yr), "gpr_index_mean": float(v.mean()),
                    "gpr_index_max": float(v.max()), "gpr_index_min": float(v.min()),
                    "gpr_threats_mean": np.nan, "gpr_acts_mean": np.nan,
                    "observations_months": int(len(v)), "data_status": "observed_official", "source_id": "GPR_CI",
                })
    out = pd.DataFrame(rows).sort_values(["country_iso3", "year"]).reset_index(drop=True)
    out["gpr_yoy_pct"] = (out.groupby("country_iso3")["gpr_index_mean"].pct_change(fill_method=None) * 100.0).replace([np.inf, -np.inf], np.nan)
    out["gpr_trend_3y_pct"] = (out.groupby("country_iso3")["gpr_index_mean"].pct_change(periods=3, fill_method=None) * 100.0).replace([np.inf, -np.inf], np.nan)
    return out


def build_fact_governance(valid_iso3: set[str]) -> pd.DataFrame:
    raw = pd.read_csv(RAW_DIR / "wgi" / "wgi_panel_1996_2025.csv")
    raw = raw[raw["country_iso3"].isin(valid_iso3)].drop_duplicates(["country_iso3", "year", "indicator_code"], keep="last")
    wide = raw.pivot_table(index=["country_iso3", "year"], columns="indicator_code", values="value", aggfunc="first").reset_index()
    wide.columns.name = None
    out = pd.DataFrame({
        "country_iso3": wide["country_iso3"], "year": wide["year"].astype(int),
        "political_stability_est": _col(wide, "GOV_WGI_PV.EST"),
        "political_stability_sc": _col(wide, "GOV_WGI_PV.SC"),
        "govt_effectiveness_est": _col(wide, "GOV_WGI_GE.EST"),
        "rule_of_law_est": _col(wide, "GOV_WGI_RL.EST"),
        "control_corruption_est": _col(wide, "GOV_WGI_CC.EST"),
        "regulatory_quality_est": _col(wide, "GOV_WGI_RQ.EST"),
        "voice_accountability_est": _col(wide, "GOV_WGI_VA.EST"),
        "data_status": "observed_official", "source_id": "WB_WGI",
    })
    est_cols = ["political_stability_est", "govt_effectiveness_est", "rule_of_law_est", "control_corruption_est", "regulatory_quality_est", "voice_accountability_est"]
    out["wgi_composite_est"] = out[est_cols].mean(axis=1, skipna=True)
    return out


def build_fact_india_and_industry(dim_company: pd.DataFrame):
    ib = get_india_budget_df().sort_values("calendar_year").reset_index(drop=True)
    ib["capital_share_pct"] = np.where(ib["total_defence_inr_cr"] > 0, ib["capital_outlay_inr_cr"] / ib["total_defence_inr_cr"] * 100.0, np.nan)
    ib["pension_share_pct"] = np.where(ib["total_defence_inr_cr"] > 0, ib["defence_pensions_inr_cr"] / ib["total_defence_inr_cr"] * 100.0, np.nan)
    ib["yoy_total_growth_pct"] = ib["total_defence_inr_cr"].pct_change(fill_method=None) * 100.0
    ib["reporting_basis"] = np.where(ib["calendar_year"] >= 2020, "unified_4_demand_incl_pensions", "legacy_excl_pensions_civil")
    ib["comparable_yoy_pct"] = np.where(
        ib["reporting_basis"] == ib["reporting_basis"].shift(1),
        ib["yoy_total_growth_pct"],
        np.nan,
    )
    ib["source_id"] = "INDIA_MOD_PIB"

    ip = get_india_production_df().sort_values("calendar_year").reset_index(drop=True)
    ip["export_to_prod_ratio_pct"] = np.where(ip["production_total_inr_cr"] > 0, ip["exports_inr_cr"] / ip["production_total_inr_cr"] * 100.0, np.nan)
    m = ip["data_status"] != "policy_target"
    ip["production_yoy_pct"] = np.nan
    ip["exports_yoy_pct"] = np.nan
    ip.loc[m, "production_yoy_pct"] = ip.loc[m, "production_total_inr_cr"].pct_change(fill_method=None) * 100.0
    ip.loc[m, "exports_yoy_pct"] = ip.loc[m, "exports_inr_cr"].pct_change(fill_method=None) * 100.0
    ip["source_id"] = "INDIA_MOD_PIB"

    ind = get_industry_revenue_df().copy()
    ind["company_id"] = ind["company_name"].map(dict(zip(dim_company["company_name"], dim_company["company_id"])))
    ind = ind.rename(columns={"rank": "sipri_rank"})
    ind["source_id"] = "SIPRI_ARMS_IND"
    ind = ind[["company_id", "year", "company_name", "country_iso3", "industry_sector", "arms_revenue_usd_bn", "real_yoy_growth_pct", "sipri_rank", "is_aggregate", "data_status", "source_url", "notes", "source_id"]].drop_duplicates(["company_id", "year"])
    return ib, ip, ind


def build_fact_resource_economics() -> pd.DataFrame:
    from .usgs_parser import parse_usgs_mcs2026
    return parse_usgs_mcs2026()

def run_data_quality_checks(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    con = con.cursor()
    ts = utc_now_iso()
    rows = []
    def add(t, c, v, u, s, d):
        rows.append({"table_name": t, "check_name": c, "metric_value": float(v), "metric_unit": u, "status": s, "details": d, "checked_at": ts})
    for t in ["dim_region", "dim_country", "dim_date", "dim_indicator", "dim_currency", "dim_source", "dim_industry", "dim_company",
              "fact_defence_expenditure", "fact_macroeconomics", "fact_defence_trade", "fact_industry_revenue",
              "fact_geopolitical_risk", "fact_governance", "fact_india_budget", "fact_india_production", "fact_resource_economics"]:
        cnt = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        add(t, "row_count", cnt, "rows", "PASS" if cnt > 0 else "WARN", f"Loaded {cnt:,} rows")
    for t, pk in [("fact_defence_expenditure", "country_iso3, year"), ("fact_macroeconomics", "country_iso3, year"),
                  ("fact_defence_trade", "country_iso3, year, source_system"), ("fact_geopolitical_risk", "country_iso3, year"),
                  ("fact_governance", "country_iso3, year"), ("fact_india_budget", "fiscal_year, budget_stage")]:
        dups = con.execute(f"SELECT COUNT(*) FROM (SELECT {pk}, COUNT(*) c FROM {t} GROUP BY {pk} HAVING c > 1)").fetchone()[0]
        add(t, "duplicate_pk_count", dups, "duplicates", "PASS" if dups == 0 else "FAIL", f"PK ({pk})")
    orphans = con.execute("SELECT COUNT(*) FROM fact_defence_expenditure f LEFT JOIN dim_country c ON f.country_iso3=c.country_iso3 WHERE c.country_iso3 IS NULL").fetchone()[0]
    add("fact_defence_expenditure", "orphan_country_fk", orphans, "rows", "PASS" if orphans == 0 else "FAIL", "FK -> dim_country")
    cov = con.execute("SELECT COUNT(DISTINCT country_iso3) FROM fact_defence_expenditure WHERE milex_current_usd IS NOT NULL").fetchone()[0]
    add("fact_defence_expenditure", "countries_with_milex_usd", cov, "countries", "PASS" if cov >= 140 else "WARN", "Distinct ISO3")
    max_yr = con.execute("SELECT MAX(year) FROM fact_defence_expenditure WHERE milex_current_usd IS NOT NULL").fetchone()[0] or 0
    add("fact_defence_expenditure", "latest_observed_year", max_yr, "year", "PASS" if max_yr >= 2024 else "WARN", "Latest SIPRI milex year")
    neg = con.execute("SELECT COUNT(*) FROM fact_defence_expenditure WHERE milex_current_usd < 0").fetchone()[0]
    add("fact_defence_expenditure", "negative_milex_count", neg, "rows", "PASS" if neg == 0 else "FAIL", "Non-negative check")
    debt_null = con.execute("SELECT ROUND(100.0*SUM(CASE WHEN public_debt_pct_gdp IS NULL THEN 1 ELSE 0 END)/COUNT(*),2) FROM fact_macroeconomics").fetchone()[0] or 0
    add("fact_macroeconomics", "public_debt_missing_pct", debt_null, "pct", "INFO", "Expected structural missingness disclosed")
    return pd.DataFrame(rows)


def run_etl() -> None:
    ensure_dirs()
    print("=== AEGIS 360 ETL & DuckDB Warehouse Build Started ===")
    dim_region, dim_country = build_dim_region_and_country()
    dim_date, dim_currency, dim_source, dim_indicator = build_dim_date(), build_dim_currency(), build_dim_source(), build_dim_indicator()
    ind_raw = get_industry_revenue_df()
    dim_industry, dim_company = build_dim_industry_and_company(ind_raw)
    valid_iso3 = set(dim_country["country_iso3"])
    wide = load_wdi_wide(valid_iso3)
    fact_def, fact_macro = build_defence_and_macro(wide)
    fact_trade = build_fact_defence_trade(wide, fact_def)
    fact_gpr = build_fact_gpr()
    fact_gov = build_fact_governance(valid_iso3)
    fact_ib, fact_ip, fact_ind = build_fact_india_and_industry(dim_company)
    fact_res = build_fact_resource_economics()

    datasets = {
        "dim_region": dim_region, "dim_country": dim_country, "dim_date": dim_date,
        "dim_indicator": dim_indicator, "dim_currency": dim_currency, "dim_source": dim_source,
        "dim_industry": dim_industry, "dim_company": dim_company,
        "fact_defence_expenditure": fact_def, "fact_macroeconomics": fact_macro,
        "fact_defence_trade": fact_trade, "fact_industry_revenue": fact_ind,
        "fact_geopolitical_risk": fact_gpr, "fact_governance": fact_gov,
        "fact_india_budget": fact_ib, "fact_india_production": fact_ip,
        "fact_resource_economics": fact_res,
    }
    for name, df in datasets.items():
        _to_parquet(df, name)
        df.to_csv(CLEANED_DIR / f"{name}.csv", index=False)
        print(f"  [PARQUET/CSV] {name:28s}: {len(df):6d} rows")

    if DUCKDB_PATH.exists():
        DUCKDB_PATH.unlink()
    con = duckdb.connect(str(DUCKDB_PATH))
    con.execute((SQL_DIR / "ddl" / "01_schema.sql").read_text(encoding="utf-8"))
    for name, df in datasets.items():
        con.register("tmp_df", df)
        cols = con.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name='{name}' ORDER BY ordinal_position").fetchdf()["column_name"].tolist()
        sel = ", ".join(cols)
        con.execute(f"INSERT INTO {name} ({sel}) SELECT {sel} FROM tmp_df").fetchall()
        con.unregister("tmp_df")

    dq_df = run_data_quality_checks(con)
    con.register("tmp_dq", dq_df)
    con.execute("INSERT INTO fact_data_quality SELECT * FROM tmp_dq").fetchall()
    con.unregister("tmp_dq")
    dq_df.to_csv(CLEANED_DIR / "fact_data_quality.csv", index=False)
    _to_parquet(dq_df, "fact_data_quality")
    con.close()
    print(f"=== DuckDB Warehouse Built: {DUCKDB_PATH} ===")


if __name__ == "__main__":
    run_etl()
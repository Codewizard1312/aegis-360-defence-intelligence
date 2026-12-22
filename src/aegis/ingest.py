"""AEGIS 360 Automated Public Data Ingestion Pipeline.

Downloads legally accessible, public, unauthenticated datasets from:
1. World Bank Open Data API v2 (WDI macro + SIPRI-sourced milex & arms transfers TIV)
2. World Bank Worldwide Governance Indicators (WGI v2025/2026 GOV_WGI_*.EST / .SC)
3. Caldara & Iacoviello Geopolitical Risk (GPR) Index Excel export
4. USGS Mineral Commodity Summaries 2026 (ScienceBase CC0 public-domain CSVs)
5. UN Comtrade Public Preview API (HS Chapter 93 arms & ammunition bilateral trade sample)

Also inspects `data/raw/manual/` for optional user-supplied official files:
- SIPRI Military Expenditure Excel workbook
- SIPRI Arms Industry Top 100 Excel workbook
- NATO Defence Expenditure Excel/CSV report

Writes:
- data/raw/provenance_registry.json
- data/raw/dataset_manifest.json
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Any, Optional

import pandas as pd

from .common import (
    RAW_DIR, START_YEAR, END_YEAR, ensure_dirs, sha256_file, utc_now_iso, write_json,
)

USER_AGENT = "AEGIS360-Research/1.0 (Public Academic Portfolio Project)"

WB_WDI_INDICATORS: Dict[str, Dict[str, str]] = {
    "MS.MIL.XPND.CD": {"label": "Military expenditure (current USD)", "source_org": "SIPRI via World Bank WDI", "unit": "USD"},
    "MS.MIL.XPND.GD.ZS": {"label": "Military expenditure (% of GDP)", "source_org": "SIPRI via World Bank WDI", "unit": "pct_gdp"},
    "MS.MIL.XPND.ZS": {"label": "Military expenditure (% of general govt expenditure)", "source_org": "SIPRI via World Bank WDI", "unit": "pct_gov_exp"},
    "MS.MIL.XPND.CN": {"label": "Military expenditure (current LCU)", "source_org": "SIPRI via World Bank WDI", "unit": "LCU"},
    "MS.MIL.MPRT.KD": {"label": "Arms imports (SIPRI TIV, constant 1990 USD)", "source_org": "SIPRI via World Bank WDI", "unit": "TIV_1990_USD"},
    "MS.MIL.XPRT.KD": {"label": "Arms exports (SIPRI TIV, constant 1990 USD)", "source_org": "SIPRI via World Bank WDI", "unit": "TIV_1990_USD"},
    "MS.MIL.TOTL.P1": {"label": "Armed forces personnel, total", "source_org": "IISS via World Bank WDI", "unit": "persons"},
    "MS.MIL.TOTL.TF.ZS": {"label": "Armed forces personnel (% of total labor force)", "source_org": "IISS via World Bank WDI", "unit": "pct_labor"},
    "NY.GDP.MKTP.CD": {"label": "GDP (current USD)", "source_org": "World Bank WDI", "unit": "USD"},
    "NY.GDP.MKTP.KD": {"label": "GDP (constant 2015 USD)", "source_org": "World Bank WDI", "unit": "constant_2015_USD"},
    "NY.GDP.MKTP.KD.ZG": {"label": "GDP growth (annual %)", "source_org": "World Bank WDI", "unit": "pct_annual"},
    "NY.GDP.DEFL.ZS": {"label": "GDP deflator (base year varies by country)", "source_org": "World Bank WDI", "unit": "index"},
    "FP.CPI.TOTL.ZG": {"label": "Inflation, consumer prices (annual %)", "source_org": "IMF IFS via World Bank WDI", "unit": "pct_annual"},
    "FP.CPI.TOTL": {"label": "Consumer price index (2010 = 100)", "source_org": "IMF IFS via World Bank WDI", "unit": "index_2010_100"},
    "SP.POP.TOTL": {"label": "Population, total", "source_org": "World Bank WDI", "unit": "persons"},
    "PA.NUS.FCRF": {"label": "Official exchange rate (LCU per USD, period avg)", "source_org": "IMF IFS via World Bank WDI", "unit": "LCU_per_USD"},
    "GC.DOD.TOTL.GD.ZS": {"label": "Central government debt, total (% of GDP)", "source_org": "IMF GFS via World Bank WDI", "unit": "pct_gdp"},
    "GC.NLD.TOTL.GD.ZS": {"label": "Net lending (+) / net borrowing (-) (% of GDP)", "source_org": "IMF GFS via World Bank WDI", "unit": "pct_gdp"},
    "GC.XPN.TOTL.GD.ZS": {"label": "General govt expense (% of GDP)", "source_org": "IMF GFS via World Bank WDI", "unit": "pct_gdp"},
    "GC.XPN.INTP.RV.ZS": {"label": "Interest payments (% of revenue)", "source_org": "IMF GFS via World Bank WDI", "unit": "pct_revenue"},
    "GC.REV.XGRT.GD.ZS": {"label": "Revenue, excluding grants (% of GDP)", "source_org": "IMF GFS via World Bank WDI", "unit": "pct_gdp"},
    "EG.IMP.CONS.ZS": {"label": "Energy imports, net (% of energy use)", "source_org": "IEA via World Bank WDI", "unit": "pct_energy"},
    "EG.USE.PCAP.KG.OE": {"label": "Energy use (kg of oil equivalent per capita)", "source_org": "IEA via World Bank WDI", "unit": "kg_oe_per_capita"},
    "NE.TRD.GNFS.ZS": {"label": "Trade (% of GDP)", "source_org": "World Bank WDI", "unit": "pct_gdp"},
    "BN.CAB.XOKA.GD.ZS": {"label": "Current account balance (% of GDP)", "source_org": "IMF BoP via World Bank WDI", "unit": "pct_gdp"},
    "FI.RES.TOTL.CD": {"label": "Total reserves (includes gold, current USD)", "source_org": "IMF IFS via World Bank WDI", "unit": "USD"},
}

WGI_INDICATORS: Dict[str, str] = {
    "GOV_WGI_PV.EST": "Political Stability and Absence of Violence/Terrorism (Estimate)",
    "GOV_WGI_PV.SC": "Political Stability and Absence of Violence/Terrorism (Score 0-100)",
    "GOV_WGI_GE.EST": "Government Effectiveness (Estimate)",
    "GOV_WGI_RL.EST": "Rule of Law (Estimate)",
    "GOV_WGI_CC.EST": "Control of Corruption (Estimate)",
    "GOV_WGI_RQ.EST": "Regulatory Quality (Estimate)",
    "GOV_WGI_VA.EST": "Voice and Accountability (Estimate)",
}

# UN Comtrade M49 numeric codes for key economies (HS Chapter 93: Arms & Ammunition)
COMTRADE_REPORTERS = {
    "699": "IND", "842": "USA", "276": "DEU", "826": "GBR", "251": "FRA",
    "392": "JPN", "410": "KOR", "616": "POL", "036": "AUS", "380": "ITA",
    "792": "TUR", "076": "BRA", "124": "CAN", "724": "ESP", "528": "NLD",
    "682": "SAU", "376": "ISR", "804": "UKR", "702": "SGP", "360": "IDN",
}


def http_get_bytes(url: str, timeout: int = 45, retries: int = 3) -> bytes:
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as e:
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def fetch_wb_indicator(indicator: str, source_id: Optional[int] = None,
                       start_year: int = START_YEAR, end_year: int = END_YEAR) -> tuple[List[dict], str]:
    rows: List[dict] = []
    last_updated = ""
    page = 1
    total_pages = 1
    src_q = f"&source={source_id}" if source_id is not None else ""
    while page <= total_pages:
        url = (
            f"https://api.worldbank.org/v2/country/all/indicator/{indicator}"
            f"?format=json&date={start_year}:{end_year}&per_page=10000&page={page}{src_q}"
        )
        payload = json.loads(http_get_bytes(url, timeout=60))
        if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
            break
        meta = payload[0]
        last_updated = meta.get("lastupdated", last_updated)
        total_pages = int(meta.get("pages", 1))
        for item in payload[1]:
            if item.get("value") is None:
                continue
            rows.append({
                "indicator_code": indicator,
                "country_iso3": item.get("countryiso3code") or "",
                "country_iso2": (item.get("country") or {}).get("id") or "",
                "country_name": (item.get("country") or {}).get("value") or "",
                "year": int(item["date"]),
                "value": float(item["value"]),
                "unit": item.get("unit") or "",
                "decimal": item.get("decimal"),
            })
        page += 1
    return rows, last_updated


def ingest_world_bank_countries(manifest: list, provenance: list) -> None:
    out_path = RAW_DIR / "world_bank" / "countries.json"
    url = "https://api.worldbank.org/v2/country?format=json&per_page=400"
    raw = http_get_bytes(url)
    out_path.write_bytes(raw)
    data = json.loads(raw)
    last_updated = data[0].get("lastupdated", "") if data else ""
    rows = data[1] if len(data) > 1 else []
    manifest.append({
        "dataset_id": "wb_countries",
        "path": str(out_path.relative_to(RAW_DIR.parent.parent)),
        "rows": len(rows),
        "bytes": out_path.stat().st_size,
        "sha256": sha256_file(out_path),
        "source_last_updated": last_updated,
        "ingested_at": utc_now_iso(),
    })
    provenance.append({
        "dataset_id": "wb_countries",
        "source_name": "World Bank Country Metadata API",
        "url": url,
        "license": "CC BY 4.0 (World Bank Open Data Terms)",
        "publication_date": last_updated,
        "method_notes": "Official ISO3, region, income level and lending metadata for economies and aggregates.",
    })
    print(f"  [OK] wb_countries: {len(rows)} entries")


def ingest_world_bank_wdi(manifest: list, provenance: list) -> None:
    out_dir = RAW_DIR / "world_bank"
    out_dir.mkdir(parents=True, exist_ok=True)
    all_rows = []
    last_updated = ""
    for code, meta in WB_WDI_INDICATORS.items():
        try:
            ind_rows, lu = fetch_wb_indicator(code)
            last_updated = lu or last_updated
            all_rows.extend(ind_rows)
            print(f"  [OK] WDI {code:22s}: {len(ind_rows):6d} obs (updated {lu})")
        except Exception as e:
            print(f"  [WARN] WDI {code}: {e}")
    df = pd.DataFrame(all_rows)
    out_path = out_dir / "wdi_panel_1990_2025.csv"
    df.to_csv(out_path, index=False)
    manifest.append({
        "dataset_id": "wb_wdi_panel",
        "path": str(out_path.relative_to(RAW_DIR.parent.parent)),
        "rows": len(df),
        "bytes": out_path.stat().st_size,
        "sha256": sha256_file(out_path),
        "source_last_updated": last_updated,
        "ingested_at": utc_now_iso(),
    })
    provenance.append({
        "dataset_id": "wb_wdi_panel",
        "source_name": "World Bank WDI Open Data API v2 (incl. SIPRI military expenditure & TIV)",
        "url": "https://api.worldbank.org/v2/country/all/indicator/",
        "license": "CC BY 4.0 (SIPRI underlying series: SIPRI Terms & Conditions, non-commercial attribution)",
        "publication_date": last_updated,
        "method_notes": "MS.MIL.XPND.* and MS.MIL.MPRT/XPRT.KD originate from SIPRI databases; macro series from WB/IMF/IEA.",
    })


def ingest_wgi(manifest: list, provenance: list) -> None:
    out_dir = RAW_DIR / "wgi"
    out_dir.mkdir(parents=True, exist_ok=True)
    all_rows = []
    last_updated = ""
    for code in WGI_INDICATORS:
        try:
            ind_rows, lu = fetch_wb_indicator(code, source_id=3, start_year=1996, end_year=END_YEAR)
            last_updated = lu or last_updated
            all_rows.extend(ind_rows)
            print(f"  [OK] WGI {code:18s}: {len(ind_rows):6d} obs (updated {lu})")
        except Exception as e:
            print(f"  [WARN] WGI {code}: {e}")
    df = pd.DataFrame(all_rows)
    out_path = out_dir / "wgi_panel_1996_2025.csv"
    df.to_csv(out_path, index=False)
    manifest.append({
        "dataset_id": "wb_wgi_panel",
        "path": str(out_path.relative_to(RAW_DIR.parent.parent)),
        "rows": len(df),
        "bytes": out_path.stat().st_size,
        "sha256": sha256_file(out_path),
        "source_last_updated": last_updated,
        "ingested_at": utc_now_iso(),
    })
    provenance.append({
        "dataset_id": "wb_wgi_panel",
        "source_name": "Worldwide Governance Indicators (World Bank Source 3)",
        "url": "https://api.worldbank.org/v2/source/3/indicator?format=json",
        "license": "CC BY 4.0 (World Bank)",
        "publication_date": last_updated,
        "method_notes": "Migrated from legacy PV.EST etc. to GOV_WGI_*.EST (-2.5 to +2.5) and GOV_WGI_PV.SC (0-100).",
    })


def ingest_gpr(manifest: list, provenance: list) -> None:
    out_dir = RAW_DIR / "gpr"
    out_dir.mkdir(parents=True, exist_ok=True)
    url = "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls"
    out_path = out_dir / "data_gpr_export.xls"
    raw = http_get_bytes(url, timeout=60)
    out_path.write_bytes(raw)
    df = pd.read_excel(out_path, engine="xlrd")
    manifest.append({
        "dataset_id": "gpr_index",
        "path": str(out_path.relative_to(RAW_DIR.parent.parent)),
        "rows": len(df),
        "bytes": out_path.stat().st_size,
        "sha256": sha256_file(out_path),
        "source_last_updated": str(df["month"].max()) if "month" in df.columns else "",
        "ingested_at": utc_now_iso(),
    })
    provenance.append({
        "dataset_id": "gpr_index",
        "source_name": "Caldara & Iacoviello Geopolitical Risk (GPR) Index",
        "url": "https://www.matteoiacoviello.com/gpr.htm",
        "license": "Open academic/public use with citation (Caldara & Iacoviello, 2022, AER)",
        "publication_date": str(df["month"].max()) if "month" in df.columns else "",
        "method_notes": "Monthly newspaper-based global GPR, GPRT (threats), GPRA (acts) and 44 country GPR indices.",
    })
    print(f"  [OK] gpr_index: {len(df)} monthly rows, cols={len(df.columns)}")


def ingest_usgs_mcs2026(manifest: list, provenance: list) -> None:
    out_dir = RAW_DIR / "usgs"
    out_dir.mkdir(parents=True, exist_ok=True)
    item_id = "696a75d5d4be0228872d3bf8"
    meta_url = f"https://www.sciencebase.gov/catalog/item/{item_id}?format=json&fields=title,files,dates,citation"
    meta = json.loads(http_get_bytes(meta_url))
    wanted = {
        "MCS2026_Commodities_Data.csv",
        "MCS2026_Fig2_Net_Import_Reliance.csv",
        "MCS2026_Fig3_Major_Import_Sources.csv",
        "MCS2026_T4_Country_Export_Control.csv",
        "MCS2026_T6_Critical_Minerals_End_Use.csv",
        "MCS2026_T7_Critical_Minerals_Salient.csv",
        "MCS2026_T1_Mineral_Industry_Trends.csv",
    }
    downloaded = 0
    for f in meta.get("files", []):
        name = f.get("name", "")
        if name not in wanted:
            continue
        furl = f.get("url")
        if not furl:
            continue
        out_path = out_dir / name
        raw = http_get_bytes(furl, timeout=60)
        out_path.write_bytes(raw)
        rows = sum(1 for _ in out_path.open("r", encoding="utf-8", errors="replace")) - 1
        manifest.append({
            "dataset_id": f"usgs_{out_path.stem.lower()}",
            "path": str(out_path.relative_to(RAW_DIR.parent.parent)),
            "rows": max(rows, 0),
            "bytes": out_path.stat().st_size,
            "sha256": sha256_file(out_path),
            "source_last_updated": "2026",
            "ingested_at": utc_now_iso(),
        })
        downloaded += 1
        print(f"  [OK] USGS {name}: {rows} rows ({out_path.stat().st_size:,} bytes)")
    provenance.append({
        "dataset_id": "usgs_mcs2026",
        "source_name": "USGS Mineral Commodity Summaries 2026 Data Release",
        "url": "https://doi.org/10.5066/P1WKQ63T",
        "license": "CC0 1.0 Public Domain (U.S. Government Work)",
        "publication_date": "2026",
        "method_notes": "Global mine production, reserves, U.S. net import reliance, major import sources and critical minerals data.",
    })
    print(f"  [OK] USGS total files downloaded: {downloaded}")


def ingest_un_comtrade_hs93(manifest: list, provenance: list) -> None:
    out_dir = RAW_DIR / "un_comtrade"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    years = [2019, 2020, 2021, 2022, 2023, 2024]
    # Query bilateral HS-93 (Arms and ammunition) in chunks respecting public preview rate limits
    for reporter_code, reporter_iso3 in list(COMTRADE_REPORTERS.items())[:12]:
        for yr in years:
            url = (
                f"https://comtradeapi.un.org/public/v1/preview/C/A/HS"
                f"?reporterCode={reporter_code}&period={yr}&cmdCode=93&flowCode=M,X&maxRecords=100"
            )
            try:
                j = json.loads(http_get_bytes(url, timeout=25, retries=2))
                for rec in j.get("data", []) or []:
                    rows.append({
                        "reporter_iso3": reporter_iso3,
                        "reporter_code": rec.get("reporterCode"),
                        "partner_code": rec.get("partnerCode"),
                        "partner2_code": rec.get("partner2Code"),
                        "year": rec.get("period"),
                        "flow_code": rec.get("flowCode"),
                        "cmd_code": rec.get("cmdCode"),
                        "primary_value_usd": rec.get("primaryValue"),
                        "cif_value_usd": rec.get("cifvalue"),
                        "fob_value_usd": rec.get("fobvalue"),
                    })
                time.sleep(0.35)
            except Exception as e:
                print(f"  [WARN] Comtrade {reporter_iso3} {yr}: {e}")
                time.sleep(1.0)
    df = pd.DataFrame(rows)
    out_path = out_dir / "hs93_arms_trade_preview.csv"
    df.to_csv(out_path, index=False)
    manifest.append({
        "dataset_id": "un_comtrade_hs93",
        "path": str(out_path.relative_to(RAW_DIR.parent.parent)),
        "rows": len(df),
        "bytes": out_path.stat().st_size if out_path.exists() else 0,
        "sha256": sha256_file(out_path) if out_path.exists() else "",
        "source_last_updated": "2024",
        "ingested_at": utc_now_iso(),
    })
    provenance.append({
        "dataset_id": "un_comtrade_hs93",
        "source_name": "UN Comtrade Public Preview API (HS Chapter 93)",
        "url": "https://comtradeplus.un.org/",
        "license": "UN Comtrade Terms of Use (free preview API, max 500 records/call)",
        "publication_date": "2024-latest available",
        "method_notes": "HS-93 customs value (USD) captures arms & ammunition merchandise; excludes many state-to-state major platform transfers and differs fundamentally from SIPRI TIV.",
    })
    print(f"  [OK] un_comtrade_hs93: {len(df)} records")


def run_ingestion(skip_comtrade: bool = False) -> None:
    ensure_dirs()
    manifest: List[Dict[str, Any]] = []
    provenance: List[Dict[str, Any]] = []
    print("=== AEGIS 360 Data Ingestion Started ===")
    ingest_world_bank_countries(manifest, provenance)
    ingest_world_bank_wdi(manifest, provenance)
    ingest_wgi(manifest, provenance)
    ingest_gpr(manifest, provenance)
    ingest_usgs_mcs2026(manifest, provenance)
    if not skip_comtrade:
        ingest_un_comtrade_hs93(manifest, provenance)

    write_json(RAW_DIR / "dataset_manifest.json", {
        "generated_at": utc_now_iso(),
        "datasets": manifest,
    })
    write_json(RAW_DIR / "provenance_registry.json", {
        "generated_at": utc_now_iso(),
        "sources": provenance,
    })
    print("=== AEGIS 360 Data Ingestion Completed ===")


if __name__ == "__main__":
    run_ingestion()
"""Shared paths, constants, metadata registries and utility helpers for AEGIS 360."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "config"
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
CLEANED_DIR = DATA_DIR / "cleaned"
WAREHOUSE_DIR = DATA_DIR / "warehouse"
MARTS_DIR = DATA_DIR / "marts"
TABLEAU_CSV_DIR = DATA_DIR / "tableau_csv"
MODELS_DIR = PROJECT_ROOT / "models"
MODEL_ARTIFACTS_DIR = MODELS_DIR / "artifacts"
MODEL_OUTPUTS_DIR = MODELS_DIR / "outputs"
TABLEAU_DIR = PROJECT_ROOT / "tableau"
TABLEAU_EXTRACTS_DIR = TABLEAU_DIR / "extracts"
TABLEAU_SPECS_DIR = TABLEAU_DIR / "specs"
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"
DOCS_DIR = PROJECT_ROOT / "docs"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"

DUCKDB_PATH = WAREHOUSE_DIR / "aegis360.duckdb"

START_YEAR = 1990
END_YEAR = 2025

# World Bank non-country aggregate codes to exclude when building country grain
WB_AGGREGATE_CODES = {
    "AFE", "AFW", "ARB", "CEB", "CSS", "EAP", "EAR", "EAS", "ECA", "ECS",
    "EMU", "EUU", "FCS", "HIC", "HPC", "IBD", "IBT", "IDA", "IDB", "IDX",
    "INX", "LAC", "LCN", "LDC", "LIC", "LMC", "LMY", "LTE", "MEA", "MIC",
    "MNA", "NAC", "OED", "OSS", "PRE", "PSS", "PST", "SAS", "SSA", "SSF",
    "SST", "TEA", "TEC", "TLA", "TMN", "TSA", "TSS", "UMC", "WLD", "XKX",
    "CHI", "SXM", "MAF", "VGB",
}

# Strategic focus ISO3 countries for detailed benchmarking, clustering & tooltips
FOCUS_COUNTRIES = [
    "USA", "CHN", "RUS", "IND", "DEU", "GBR", "FRA", "JPN", "KOR", "SAU",
    "AUS", "ISR", "UKR", "POL", "ITA", "TUR", "BRA", "CAN", "ESP", "NLD",
    "PAK", "IDN", "EGY", "SGP", "TWN", "NOR", "SWE", "FIN", "GRC", "IRN",
    "ARE", "QAT", "OMN", "KWT", "IRQ", "COL", "MEX", "CHL", "ARG", "ZAF",
    "NGA", "DZA", "MAR", "VNM", "THA", "PHL", "MYS", "BGD", "LKA", "NPL",
    "KAZ", "UZB", "AZE", "BEL", "DNK", "PRT", "CHE", "AUT", "CZE", "ROU",
    "HUN", "NZL", "PER", "KEN", "ETH", "TZA", "JOR", "LBN", "BHR", "KHM",
    "MMR", "PRK", "SVK", "BGR", "HRV", "EST", "LTU", "LVA", "SRB", "BLR",
]

# NATO member ISO3 codes (32 allies as of 2024-2026)
NATO_ISO3 = {
    "ALB", "BEL", "BGR", "CAN", "HRV", "CZE", "DNK", "EST", "FIN", "FRA",
    "DEU", "GRC", "HUN", "ISL", "ITA", "LVA", "LTU", "LUX", "MNE", "NLD",
    "MKD", "NOR", "POL", "PRT", "ROU", "SVK", "SVN", "ESP", "SWE", "TUR",
    "GBR", "USA",
}

# BRICS+ (original 5 + 2024/2025 expansion) ISO3 codes for analytical grouping
BRICS_ISO3 = {"BRA", "RUS", "IND", "CHN", "ZAF", "EGY", "ETH", "IRN", "ARE", "IDN"}

# G7 & G20 ISO3 groupings
G7_ISO3 = {"CAN", "FRA", "DEU", "ITA", "JPN", "GBR", "USA"}
G20_ISO3 = {
    "ARG", "AUS", "BRA", "CAN", "CHN", "FRA", "DEU", "IND", "IDN", "ITA",
    "JPN", "KOR", "MEX", "RUS", "SAU", "ZAF", "TUR", "GBR", "USA",
}

# Mapping from country names appearing in GPR / USGS / SIPRI press releases to ISO3
COUNTRY_NAME_TO_ISO3 = {
    "united states": "USA", "usa": "USA", "u.s.": "USA", "u.s": "USA",
    "united states of america": "USA",
    "china": "CHN", "people's republic of china": "CHN",
    "russia": "RUS", "russian federation": "RUS", "ussr": "RUS",
    "india": "IND",
    "germany": "DEU",
    "united kingdom": "GBR", "uk": "GBR",
    "france": "FRA",
    "japan": "JPN",
    "south korea": "KOR", "korea, republic of": "KOR", "korea, south": "KOR", "korea": "KOR",
    "saudi arabia": "SAU",
    "australia": "AUS",
    "israel": "ISR",
    "ukraine": "UKR",
    "poland": "POL",
    "italy": "ITA",
    "turkey": "TUR", "türkiye": "TUR", "turkiye": "TUR",
    "brazil": "BRA",
    "canada": "CAN",
    "spain": "ESP",
    "netherlands": "NLD",
    "pakistan": "PAK",
    "indonesia": "IDN",
    "egypt": "EGY",
    "singapore": "SGP",
    "taiwan": "TWN",
    "norway": "NOR",
    "sweden": "SWE",
    "finland": "FIN",
    "greece": "GRC",
    "iran": "IRN",
    "united arab emirates": "ARE", "uae": "ARE",
    "qatar": "QAT",
    "mexico": "MEX",
    "chile": "CHL",
    "argentina": "ARG",
    "south africa": "ZAF",
    "nigeria": "NGA",
    "algeria": "DZA",
    "morocco": "MAR",
    "vietnam": "VNM", "viet nam": "VNM",
    "thailand": "THA",
    "philippines": "PHL",
    "malaysia": "MYS",
    "bangladesh": "BGD",
    "colombia": "COL",
    "peru": "PER",
    "belgium": "BEL",
    "denmark": "DNK",
    "portugal": "PRT",
    "switzerland": "CHE",
    "austria": "AUT",
    "czechia": "CZE", "czech republic": "CZE",
    "hungary": "HUN",
    "romania": "ROU",
    "venezuela": "VEN",
    "hong kong": "HKG",
    "tunisia": "TUN",
    "congo (kinshasa)": "COD", "democratic republic of the congo": "COD", "congo, dem. rep.": "COD",
    "kazakhstan": "KAZ",
    "uzbekistan": "UZB",
    "new zealand": "NZL",
    "myanmar": "MMR",
    "guinea": "GIN",
    "gabon": "GAB",
    "ghana": "GHA",
    "zambia": "ZMB",
    "zimbabwe": "ZWE",
    "madagascar": "MDG",
    "mozambique": "MOZ",
    "bolivia": "BOL",
    "cuba": "CUB",
    "jamaica": "JAM",
    "guatemala": "GTM",
    "mongolia": "MNG",
    "north korea": "PRK",
    "papua new guinea": "PNG",
    "new caledonia": "NCL",
    "malawi": "MWI",
    "namibia": "NAM",
    "botswana": "BWA",
    "iran, islamic rep.": "IRN",
    "egypt, arab rep.": "EGY",
    "turkiye": "TUR",
    "slovakia": "SVK", "slovak republic": "SVK",
    "ireland": "IRL",
}

# GPR country columns mapped to ISO3 (Caldara-Iacoviello 44-country GPR export)
GPR_COLUMN_TO_ISO3 = {
    "GPRC_ARG": "ARG", "GPRC_AUS": "AUS", "GPRC_BEL": "BEL", "GPRC_BRA": "BRA",
    "GPRC_CAN": "CAN", "GPRC_CHE": "CHE", "GPRC_CHL": "CHL", "GPRC_CHN": "CHN",
    "GPRC_COL": "COL", "GPRC_DEU": "DEU", "GPRC_DNK": "DNK", "GPRC_EGY": "EGY",
    "GPRC_ESP": "ESP", "GPRC_FIN": "FIN", "GPRC_FRA": "FRA", "GPRC_GBR": "GBR",
    "GPRC_HKG": "HKG", "GPRC_HUN": "HUN", "GPRC_IDN": "IDN", "GPRC_IND": "IND",
    "GPRC_ISR": "ISR", "GPRC_ITA": "ITA", "GPRC_JPN": "JPN", "GPRC_KOR": "KOR",
    "GPRC_MEX": "MEX", "GPRC_MYS": "MYS", "GPRC_NLD": "NLD", "GPRC_NOR": "NOR",
    "GPRC_PER": "PER", "GPRC_PHL": "PHL", "GPRC_POL": "POL", "GPRC_PRT": "PRT",
    "GPRC_RUS": "RUS", "GPRC_SAU": "SAU", "GPRC_SWE": "SWE", "GPRC_THA": "THA",
    "GPRC_TUN": "TUN", "GPRC_TUR": "TUR", "GPRC_TWN": "TWN", "GPRC_UKR": "UKR",
    "GPRC_USA": "USA", "GPRC_VEN": "VEN", "GPRC_VNM": "VNM", "GPRC_ZAF": "ZAF",
}

# Historical country lineage notes (documented transparently; never silently spliced)
HISTORICAL_COUNTRY_NOTES = {
    "RUS": "Post-1991 Russian Federation; USSR historical figures (pre-1992) not spliced into Russian Federation rows.",
    "DEU": "Reunified Federal Republic of Germany from Oct 1990 onward.",
    "CZE": "Czechia from 1993 onward (dissolution of Czechoslovakia).",
    "SVK": "Slovakia from 1993 onward (dissolution of Czechoslovakia).",
    "SRB": "Serbia series separate from former Yugoslavia / Serbia and Montenegro prior to 2006.",
    "SSD": "South Sudan independent from 2011.",
    "TLS": "Timor-Leste independent from 2002.",
    "UKR": "SIPRI excludes certain occupied territory GDP adjustments; methodological breaks flagged.",
}

# Strategic critical minerals relevant to aerospace, defence electronics & energy systems
STRATEGIC_MINERALS = {
    "Lithium", "Cobalt", "Nickel", "Rare Earths", "Gallium", "Germanium",
    "Graphite (Natural)", "Titanium Mineral Concentrates", "Tungsten",
    "Vanadium", "Manganese", "Chromium", "Copper", "Aluminum", "Bauxite",
    "Platinum", "Palladium", "Antimony", "Niobium", "Tantalum", "Beryllium",
    "Magnesium", "Molybdenum", "Tin", "Zinc", "Silicon", "Bismuth", "Indium",
    "Fluorspar", "Scandium", "Tellurium", "Zirconium", "Hafnium", "Barite",
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_dirs() -> None:
    for d in (
        RAW_DIR, INTERIM_DIR, CLEANED_DIR, WAREHOUSE_DIR, MARTS_DIR,
        TABLEAU_CSV_DIR, MODEL_ARTIFACTS_DIR, MODEL_OUTPUTS_DIR,
        TABLEAU_EXTRACTS_DIR, TABLEAU_SPECS_DIR, REPORTS_DIR, DOCS_DIR,
        SCREENSHOTS_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False, default=str)


def read_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def fiscal_year_to_calendar_year(fy_label: str) -> Optional[int]:
    """Map Indian fiscal year '2024-25' to starting calendar year 2024 (Apr-Mar)."""
    s = str(fy_label).strip().replace("FY", "").replace("–", "-").strip()
    if "-" in s:
        parts = s.split("-")
        try:
            return int(parts[0])
        except ValueError:
            return None
    try:
        return int(s[:4])
    except ValueError:
        return None
"""Exact parser for USGS Mineral Commodity Summaries 2026 Data Release CSVs."""

from __future__ import annotations

import re
import numpy as np
import pandas as pd

from .common import COUNTRY_NAME_TO_ISO3, RAW_DIR, STRATEGIC_MINERALS


def _num(val) -> float | None:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    s = str(val).strip().replace(",", "").replace("$", "").replace("%", "")
    if s in ("", "NA", "W", "--", "E", "XX", "nan", "None", "null"):
        return None
    m = re.match(r"^[><~]?\s*(-?\d+(?:\.\d+)?)", s)
    return float(m.group(1)) if m else None


def parse_usgs_mcs2026() -> pd.DataFrame:
    ud = RAW_DIR / "usgs"
    rows = []
    nir_map: dict[str, float] = {}
    end_use_map: dict[str, str] = {}

    # 1. End-use descriptions (T6)
    t6 = ud / "MCS2026_T6_Critical_Minerals_End_Use.csv"
    if t6.exists():
        df6 = pd.read_csv(t6, encoding="utf-8-sig")
        for _, r in df6.iterrows():
            cm = str(r.get("Critical_Mineral", "")).strip()
            app = str(r.get("Primary_Applications", "")).strip()
            if cm and cm.lower() != "nan":
                end_use_map[cm.lower()] = app[:240]

    # 2. US Net Import Reliance (Fig 2)
    f2 = ud / "MCS2026_Fig2_Net_Import_Reliance.csv"
    if f2.exists():
        df2 = pd.read_csv(f2, encoding="utf-8-sig")
        for _, r in df2.iterrows():
            comm = str(r.get("Commodity", "")).strip()
            val = _num(r.get("Net_Import_Reliance_pct_2025"))
            if not comm or comm.lower() == "nan":
                continue
            if val is not None:
                nir_map[comm.lower()] = val
            src_note = str(r.get("Major_Import_Sources_2021_24", "")).strip()
            rows.append({
                "commodity": comm, "country_name": "United States", "country_iso3": "USA",
                "year": 2025, "record_type": "us_net_import_reliance_pct",
                "value_numeric": val, "unit": "pct",
                "is_strategic_mineral": any(s.lower() in comm.lower() for s in STRATEGIC_MINERALS),
                "net_import_reliance_pct": val,
                "end_use_note": f"Sources: {src_note}"[:240],
                "data_status": "observed_usgs_2026", "source_id": "USGS_MCS2026",
            })

    # 3. Major import sources concentration (Fig 3)
    f3 = ud / "MCS2026_Fig3_Major_Import_Sources.csv"
    if f3.exists():
        df3 = pd.read_csv(f3, encoding="utf-8-sig")
        for _, r in df3.iterrows():
            comm = str(r.get("Commodity", "")).strip()
            src = str(r.get("Import_Source_2021_24", "")).strip()
            pct = _num(r.get("Percent"))
            nir = _num(r.get("NIR"))
            is_cm = str(r.get("Critical_Mineral", "")).strip().upper() == "Y"
            if not comm or not src or pct is None:
                continue
            rows.append({
                "commodity": comm, "country_name": src,
                "country_iso3": COUNTRY_NAME_TO_ISO3.get(src.lower()),
                "year": 2024, "record_type": "us_import_source_share_pct",
                "value_numeric": pct, "unit": "pct_share",
                "is_strategic_mineral": is_cm or any(s.lower() in comm.lower() for s in STRATEGIC_MINERALS),
                "net_import_reliance_pct": nir,
                "end_use_note": end_use_map.get(comm.lower(), "Major U.S. import supplier (2021-24 avg)"),
                "data_status": "observed_usgs_2026", "source_id": "USGS_MCS2026",
            })

    # 4. World production, reserves & salient statistics (latin1 encoding)
    mc = ud / "MCS2026_Commodities_Data.csv"
    if mc.exists():
        dfm = pd.read_csv(mc, encoding="latin1", low_memory=False)
        for _, r in dfm.iterrows():
            comm = str(r.get("Commodity", "")).strip()
            ctry = str(r.get("Country", "")).strip()
            stat = str(r.get("Statistics", "")).strip()
            val = _num(r.get("Value"))
            yr = _num(r.get("Year"))
            if val is None or not comm or comm.lower() == "nan":
                continue
            if stat not in ("Production", "Reserves", "Mine production", "World production", "Refinery production", "Apparent consumption"):
                continue
            iso3 = "WLD" if ctry.lower().startswith("world total") or ctry.lower() == "world" else COUNTRY_NAME_TO_ISO3.get(ctry.lower())
            is_cm = str(r.get("Is critical mineral 2025", "")).strip().lower() == "yes"
            rows.append({
                "commodity": comm, "country_name": ctry or "Global", "country_iso3": iso3,
                "year": int(yr) if yr and 1990 <= yr <= 2030 else 2025,
                "record_type": stat.lower().replace(" ", "_"),
                "value_numeric": val, "unit": str(r.get("Unit", "")).strip()[:40],
                "is_strategic_mineral": is_cm or any(s.lower() in comm.lower() for s in STRATEGIC_MINERALS),
                "net_import_reliance_pct": nir_map.get(comm.lower()),
                "end_use_note": str(r.get("Statistics_detail", "")).strip()[:200],
                "data_status": "observed_usgs_2026", "source_id": "USGS_MCS2026",
            })

    return pd.DataFrame(rows)
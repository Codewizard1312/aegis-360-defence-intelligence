import json, time, urllib.request
from pathlib import Path
import pandas as pd
from src.aegis.common import RAW_DIR, sha256_file, utc_now_iso, write_json

out_dir = RAW_DIR / "un_comtrade"
out_dir.mkdir(parents=True, exist_ok=True)
reps = {"699": "IND", "842": "USA", "276": "DEU", "826": "GBR", "251": "FRA", "392": "JPN", "410": "KOR", "616": "POL"}
rows = []
for rcode, iso3 in reps.items():
    for yr in (2020, 2021, 2022, 2023, 2024):
        url = f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode={rcode}&period={yr}&cmdCode=93&flowCode=M,X&maxRecords=50"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AEGIS360-Research/1.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                j = json.loads(r.read())
            recs = j.get("data") or []
            for rec in recs:
                rows.append({
                    "reporter_iso3": iso3, "reporter_code": rec.get("reporterCode"),
                    "partner_code": rec.get("partnerCode"), "year": rec.get("period"),
                    "flow_code": rec.get("flowCode"), "cmd_code": rec.get("cmdCode"),
                    "primary_value_usd": rec.get("primaryValue"),
                })
            print(f"  [OK] {iso3} {yr}: {len(recs)} rows")
        except Exception as e:
            print(f"  [SKIP] {iso3} {yr}: {e}")
        time.sleep(0.2)

df = pd.DataFrame(rows)
ct_path = out_dir / "hs93_arms_trade_preview.csv"
df.to_csv(ct_path, index=False)
print(f"Saved {len(df)} Comtrade HS-93 rows -> {ct_path}")

# Rebuild full dataset_manifest.json & provenance_registry.json
manifest = []
for p in sorted(RAW_DIR.rglob("*")):
    if p.is_file() and p.suffix.lower() in (".csv", ".json", ".xls", ".xlsx") and p.name not in ("dataset_manifest.json", "provenance_registry.json"):
        manifest.append({
            "dataset_id": p.stem,
            "path": str(p.relative_to(RAW_DIR.parent.parent)).replace("\\", "/"),
            "bytes": p.stat().st_size,
            "sha256": sha256_file(p),
            "ingested_at": utc_now_iso(),
        })

provenance = [
    {"dataset_id": "wb_countries", "source_name": "World Bank Country API v2", "url": "https://api.worldbank.org/v2/country?format=json&per_page=400", "license": "CC BY 4.0", "method_notes": "Official country/ISO3/region/income metadata."},
    {"dataset_id": "wb_wdi_panel", "source_name": "World Bank WDI API v2 (incl. SIPRI milex & TIV)", "url": "https://api.worldbank.org/v2/country/all/indicator/", "license": "CC BY 4.0 (SIPRI underlying series attribution)", "method_notes": "26 macro, fiscal, energy, military expenditure & SIPRI TIV indicators 1990-2025."},
    {"dataset_id": "wb_wgi_panel", "source_name": "Worldwide Governance Indicators (World Bank Source 3)", "url": "https://api.worldbank.org/v2/source/3/indicator?format=json", "license": "CC BY 4.0", "method_notes": "7 governance series (GOV_WGI_*.EST & PV.SC) 1996-2025."},
    {"dataset_id": "gpr_index", "source_name": "Caldara & Iacoviello GPR Index", "url": "https://www.matteoiacoviello.com/gpr.htm", "license": "Open academic/public use with citation (AER 2022)", "method_notes": "Monthly global GPR/GPRT/GPRA & 44 country indices."},
    {"dataset_id": "usgs_mcs2026", "source_name": "USGS Mineral Commodity Summaries 2026 Data Release", "url": "https://doi.org/10.5066/P1WKQ63T", "license": "CC0 1.0 Public Domain", "method_notes": "7 CSV tables covering world production, reserves, US NIR & critical minerals."},
    {"dataset_id": "un_comtrade_hs93", "source_name": "UN Comtrade Public Preview API (HS Chapter 93)", "url": "https://comtradeplus.un.org/", "license": "UN Comtrade Terms of Use", "method_notes": "Customs merchandise value USD for HS-93 (Arms & ammunition); incompatible with SIPRI TIV."},
    {"dataset_id": "india_mod_pib", "source_name": "India Union Budget, MoD/DDP & PIB Official Releases", "url": "https://pib.gov.in/", "license": "Public Official Government Releases", "method_notes": "BE allocations FY14-15 to FY26-27; prod/exports FY13-14 to FY25-26 + FY29 target."},
    {"dataset_id": "sipri_arms_industry", "source_name": "SIPRI Arms Industry Database (Public Press Releases)", "url": "https://www.sipri.org/databases/arms-industry", "license": "SIPRI Terms & Conditions (non-commercial attribution)", "method_notes": "Top 100 aggregate totals 2019-2025 & cited company highlights."},
]
write_json(RAW_DIR / "dataset_manifest.json", {"generated_at": utc_now_iso(), "datasets": manifest})
write_json(RAW_DIR / "provenance_registry.json", {"generated_at": utc_now_iso(), "sources": provenance})
print(f"Manifest written: {len(manifest)} raw files hashed.")
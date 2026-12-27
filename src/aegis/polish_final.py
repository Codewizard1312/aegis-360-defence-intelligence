"""Surgical polish on top of the REAL native Tableau Desktop 2026.2 saved AEGIS_360_FINAL.twbx.

Reads:  backups/pre_final_repair_20261227/tableau__AEGIS_360_FINAL.twbx (untouched)
Writes: tableau/AEGIS_360_FINAL_POLISHED.twbx (separate candidate until GUI-verified!)

Applies ONLY 4 verified targeted fixes using authentic Tableau-saved XML structures from FINAL.twbx:
  1. Reset WS_01_Global_Map EPSG:3857 projection bounds from cropped (-68°..+238° lon) to full world (-175°..+175° lon, -56°..+76° lat).
  2. Update WS_03_Top_Spenders India HIghlight palette from Tableau default (#4e79a7/#f28e2b) to AEGIS Cyan/Amber (#22d3ee/#f59e0b).
  3. Align Dashboard 12 canvas width from 1200x720 to uniform 1280x720 fixed.
  4. Apply native <computed-sort direction="DESC"> (copied from Tableau Desktop's own WS_03_Top_Spenders)
     to the remaining 12 horizontal bar ranking sheets (valid under FINAL.twbx's native <SortTagCleanup /> manifest).
"""
from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

SRC_TWBX = Path("backups/pre_final_repair_20261227/tableau__AEGIS_360_FINAL.twbx")
OUT_TWBX = Path("tableau/AEGIS_360_FINAL_POLISHED.twbx")
OUT_TWB = Path("tableau/AEGIS_360_FINAL_POLISHED.twb")

NS_USER = "http://www.tableausoftware.com/xml/user"
ET.register_namespace("user", NS_USER)

RANK_SHEETS = [
    "WS_05_Pct_GDP_Rank",
    "WS_10_Inflation_Gap",
    "WS_12_Risk_Ranking",
    "WS_14_Industry_Subset",
    "WS_15_Arms_Imports_TIV",
    "WS_16_Arms_Exports_TIV",
    "WS_17_Critical_Minerals_NIR",
    "WS_18_Mineral_Suppliers",
    "WS_20_Forecast_MAPE",
    "WS_21_Stress_Affordability",
    "WS_22_Stress_Import_Shock",
    "WS_28_Macro_Regression_Coefs",
]


def polish() -> None:
    with zipfile.ZipFile(SRC_TWBX, "r") as zin:
        twb_name = [n for n in zin.namelist() if n.endswith(".twb")][0]
        raw_xml = zin.read(twb_name).decode("utf-8")
        other_files = {n: zin.read(n) for n in zin.namelist() if not n.endswith(".twb")}
        src_hypers = {n: hashlib.sha256(zin.read(n)).hexdigest() for n in zin.namelist() if n.endswith(".hyper")}

    root = ET.fromstring(raw_xml)
    assert root.find("./document-format-change-manifest/SortTagCleanup") is not None, (
        "FINAL.twbx must contain native <SortTagCleanup /> before inserting <computed-sort>!"
    )

    # Fix 1: WS_01_Global_Map full-world EPSG:3857 viewport (stop clipping USA/Canada/Americas!)
    ws1 = root.find("./worksheets/worksheet[@name='WS_01_Global_Map']")
    assert ws1 is not None
    fixed_axes = 0
    for enc in ws1.findall("./table/style/style-rule[@element='axis']/encoding[@attr='space']"):
        fld = enc.attrib.get("field", "")
        if "Longitude" in fld:
            enc.attrib["min"] = "-19500000.0"
            enc.attrib["max"] = "19500000.0"
            fixed_axes += 1
        elif "Latitude" in fld:
            enc.attrib["min"] = "-7550000.0"
            enc.attrib["max"] = "13400000.0"
            fixed_axes += 1
    assert fixed_axes == 2, f"Expected 2 map axis encodings fixed, got {fixed_axes}"

    # Fix 2: WS_03_Top_Spenders enterprise palette (#f59e0b Amber for India, #22d3ee Cyan for Other Economies)
    mds = root.find("./datasources/datasource[@name='federated.aegis_country_year_master']")
    assert mds is not None
    color_fixed = 0
    for enc in mds.findall("./style/style-rule[@element='mark']/encoding[@field='[none:Calculation_0174010149711872:nk]']"):
        for mp in enc.findall("./map"):
            b = mp.find("./bucket")
            if b is None or not b.text:
                continue
            if "India" in b.text:
                mp.attrib["to"] = "#f59e0b"
                color_fixed += 1
            elif "Other Economies" in b.text:
                mp.attrib["to"] = "#22d3ee"
                color_fixed += 1
    assert color_fixed == 2, f"Expected 2 palette buckets updated, got {color_fixed}"

    # Fix 3: Align Dashboard 12 width to uniform 1280x720 fixed
    db12 = root.find("./dashboards/dashboard[@name='12 Data Intelligence and Governance']")
    assert db12 is not None
    sz12 = db12.find("./size")
    assert sz12 is not None
    sz12.attrib["minwidth"] = "1280"
    sz12.attrib["maxwidth"] = "1280"

    # Fix 4: Add authentic native <computed-sort direction="DESC"> on the 12 remaining ranking sheets
    sorted_added = []
    for wn in RANK_SHEETS:
        ws = root.find(f"./worksheets/worksheet[@name='{wn}']")
        assert ws is not None, f"Missing worksheet {wn}"
        tbl = ws.find("./table")
        view = tbl.find("./view")
        dim_ref = (tbl.find("./rows").text or "").strip()
        meas_ref = (tbl.find("./cols").text or "").strip()
        assert dim_ref and meas_ref, f"Empty shelf on {wn}"
        # Skip if already sorted on dim_ref
        if any(s.attrib.get("column") == dim_ref for s in view.findall("./computed-sort")):
            continue
        cs_el = ET.Element("computed-sort", {
            "column": dim_ref,
            "direction": "DESC",
            "using": meas_ref,
        })
        # Authentic position: after last <filter> (or after last <datasource-dependencies>), before <slices>/<aggregation>
        children = list(view)
        insert_idx = len(children)
        for i, ch in enumerate(children):
            if ch.tag in ("slices", "aggregation"):
                insert_idx = i
                break
        view.insert(insert_idx, cs_el)
        sorted_added.append((wn, dim_ref.split(".")[-1], meas_ref.split(".")[-1]))

    out_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    OUT_TWB.write_bytes(out_bytes)
    with zipfile.ZipFile(OUT_TWBX, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("AEGIS_360_FINAL_POLISHED.twb", out_bytes)
        for name, data in other_files.items():
            zout.writestr(name, data)

    # Verify byte-for-byte Hyper parity
    with zipfile.ZipFile(OUT_TWBX, "r") as zout:
        out_hypers = {n: hashlib.sha256(zout.read(n)).hexdigest() for n in zout.namelist() if n.endswith(".hyper")}
    assert out_hypers == src_hypers and len(out_hypers) == 19, "HYPER CHECKSUM MISMATCH!"
    ET.fromstring(out_bytes)

    print(f"[OK] Built {OUT_TWBX} ({OUT_TWBX.stat().st_size:,} bytes) & {OUT_TWB} ({len(out_bytes):,} bytes)")
    print(f"[OK] Fixed WS_01_Global_Map EPSG:3857 viewport (lon -175°..+175°, lat -56°..+76°)")
    print(f"[OK] Updated WS_03 India highlight palette (#f59e0b Amber / #22d3ee Cyan)")
    print(f"[OK] Aligned Dashboard 12 canvas to 1280x720 fixed")
    print(f"[OK] Added {len(sorted_added)} native <computed-sort direction='DESC'> entries (total now {len(list(root.iter('computed-sort')))})")
    for s in sorted_added:
        print(f"     - {s[0]}: {s[1]} DESC by {s[2]}")
    print(f"[OK] Hyper parity verified: {len(out_hypers)}/19 identical SHA-256")


if __name__ == "__main__":
    polish()

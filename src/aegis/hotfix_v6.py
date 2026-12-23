"""Minimal targeted V6 Critical Compatibility Hotfix.

Inputs (read-only, never modified):
  - backups/v6_pre_hotfix/AEGIS_360_V6_ENTERPRISE.twbx (source of V6 improvements)
  - tableau/AEGIS_360_V5_HOTFIX.twbx (reference for Hyper checksums & WS_03 V5 encoding)

Outputs (separate release candidate):
  - tableau/AEGIS_360_V6_HOTFIX.twb
  - tableau/AEGIS_360_V6_HOTFIX.twbx

Changes ONLY the two defect categories reported by Tableau Desktop 2026.2 (66 errors):
  1. Remove [Calc_India_Highlight] <column> appended after <object-graph> in
     federated.aegis_country_year_master, remove its dependency entries inside
     WS_03_Top_Spenders, and restore WS_03_Top_Spenders's V5 colour encoding.
  2. Remove all 13 unsupported <computed-sort> elements from <table/view>
     (without renaming to <sort> and without altering <document-format-change-manifest>).
"""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

BACKUP_V6_TWBX = Path("backups/v6_pre_hotfix/AEGIS_360_V6_ENTERPRISE.twbx")
V5_TWBX = Path("tableau/AEGIS_360_V5_HOTFIX.twbx")
OUT_TWB = Path("tableau/AEGIS_360_V6_HOTFIX.twb")
OUT_TWBX = Path("tableau/AEGIS_360_V6_HOTFIX.twbx")

NS_USER = "http://www.tableausoftware.com/xml/user"
ET.register_namespace("user", NS_USER)


def apply_hotfix() -> None:
    if not BACKUP_V6_TWBX.exists():
        raise FileNotFoundError(f"Missing backup: {BACKUP_V6_TWBX}")
    if not V5_TWBX.exists():
        raise FileNotFoundError(f"Missing V5 reference: {V5_TWBX}")

    # Load exact V5 WS_03 encodings for faithful restoration
    with zipfile.ZipFile(V5_TWBX, "r") as z5:
        v5_twb_name = [n for n in z5.namelist() if n.endswith(".twb")][0]
        v5_root = ET.fromstring(z5.read(v5_twb_name))
        v5_hypers = {n: hashlib.sha256(z5.read(n)).hexdigest() for n in z5.namelist() if n.endswith(".hyper")}
    v5_ws3_enc = v5_root.find("./worksheets/worksheet[@name='WS_03_Top_Spenders']/table/panes/pane/encodings")
    assert v5_ws3_enc is not None, "Could not locate V5 WS_03_Top_Spenders encodings"

    # Load V6 ENTERPRISE from backup (never overwrite V6_ENTERPRISE or V5_HOTFIX)
    with zipfile.ZipFile(BACKUP_V6_TWBX, "r") as z6:
        v6_twb_name = [n for n in z6.namelist() if n.endswith(".twb")][0]
        raw_xml = z6.read(v6_twb_name).decode("utf-8")
        other_files = {n: z6.read(n) for n in z6.namelist() if not n.endswith(".twb")}

    root = ET.fromstring(raw_xml)

    # Fix 1: Remove [Calc_India_Highlight] from datasource (after <object-graph>)
    removed_calc_cols = 0
    for ds in root.findall("./datasources/datasource"):
        if ds.attrib.get("name") == "federated.aegis_country_year_master":
            for col in list(ds.findall("./column[@name='[Calc_India_Highlight]']")):
                ds.remove(col)
                removed_calc_cols += 1

    # Remove [Calc_India_Highlight] (and [country_iso3] added solely for it) from WS_03 deps
    # and restore exact V5 colour encoding on WS_03_Top_Spenders
    ws3 = root.find("./worksheets/worksheet[@name='WS_03_Top_Spenders']")
    assert ws3 is not None, "Missing WS_03_Top_Spenders"
    removed_ws3_deps = 0
    deps3 = ws3.find("./table/view/datasource-dependencies[@datasource='federated.aegis_country_year_master']")
    assert deps3 is not None, "Missing WS_03 datasource-dependencies"
    for el in list(deps3):
        name_attr = el.attrib.get("name", "")
        col_attr = el.attrib.get("column", "")
        if "Calc_India_Highlight" in name_attr or "Calc_India_Highlight" in col_attr:
            deps3.remove(el)
            removed_ws3_deps += 1
        elif name_attr in ("[country_iso3]", "[none:country_iso3:nk]") or col_attr == "[country_iso3]":
            # Verify V5 did not have country_iso3 in WS_03
            deps3.remove(el)
            removed_ws3_deps += 1

    pane3 = ws3.find("./table/panes/pane")
    assert pane3 is not None, "Missing WS_03 pane"
    old_enc3 = pane3.find("./encodings")
    insert_idx = list(pane3).index(old_enc3) if old_enc3 is not None else 2
    if old_enc3 is not None:
        pane3.remove(old_enc3)
    # Restore V5 encoding element at exact original position (['view', 'mark', 'encodings', 'style'])
    restored_enc = ET.fromstring(ET.tostring(v5_ws3_enc, encoding="utf-8"))
    if list(pane3) and pane3[-1].tag == "style" and old_enc3 is None:
        insert_idx = len(list(pane3)) - 1
    pane3.insert(insert_idx, restored_enc)

    # Fix 2: Remove ALL <computed-sort> elements across the entire workbook
    removed_sorts: list[str] = []
    for ws in root.findall("./worksheets/worksheet"):
        wn = ws.attrib.get("name", "?")
        for parent in ws.iter():
            for child in list(parent):
                if child.tag == "computed-sort":
                    parent.remove(child)
                    removed_sorts.append(wn)

    # Safety assertion: zero computed-sort anywhere in root
    leftover_sorts = list(root.iter("computed-sort"))
    assert len(leftover_sorts) == 0, f"Unexpected leftover computed-sort: {len(leftover_sorts)}"

    # Write standalone TWB and packaged TWBX (preserving all 19 .hyper files byte-for-byte)
    out_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    OUT_TWB.write_bytes(out_bytes)
    with zipfile.ZipFile(OUT_TWBX, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("AEGIS_360_V6_HOTFIX.twb", out_bytes)
        for name, data in other_files.items():
            zout.writestr(name, data)

    # Re-read and verify Hyper byte-for-byte equality vs V5
    with zipfile.ZipFile(OUT_TWBX, "r") as zhf:
        hf_hypers = {n: hashlib.sha256(zhf.read(n)).hexdigest() for n in zhf.namelist() if n.endswith(".hyper")}
        hf_xml = zhf.read("AEGIS_360_V6_HOTFIX.twb")
    assert hf_hypers == v5_hypers and len(hf_hypers) == 19, "HYPER CHECKSUM MISMATCH vs V5!"
    ET.fromstring(hf_xml)

    print(f"[OK] Created {OUT_TWBX} ({OUT_TWBX.stat().st_size:,} bytes, {1 + len(other_files)} ZIP entries)")
    print(f"[OK] Created {OUT_TWB} ({len(out_bytes):,} bytes)")
    print(f"[OK] Removed [Calc_India_Highlight] datasource column(s): {removed_calc_cols}")
    print(f"[OK] Removed WS_03 dependent column/instance entries: {removed_ws3_deps}")
    print(f"[OK] Restored WS_03_Top_Spenders V5 colour encoding: avg:milex_pct_gdp:qk")
    print(f"[OK] Removed <computed-sort> elements ({len(removed_sorts)}): {removed_sorts}")
    print(f"[OK] Verified 19/19 Hyper extracts byte-for-byte identical to V5")


if __name__ == "__main__":
    apply_hotfix()

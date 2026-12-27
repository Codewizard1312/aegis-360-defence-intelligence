"""Standalone structural, manifest, packaging, size, and secret validation for CI and local use.

Note: Static XML/structural checks do NOT substitute for Tableau Desktop GUI runtime acceptance.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def validate_json_and_docs() -> None:
    for p in Path("tableau/specs").glob("*.json"):
        json.loads(p.read_text(encoding="utf-8-sig"))
    for p in ("automation/repair_memory.json", "automation/artifact_manifest.json"):
        json.loads(Path(p).read_text(encoding="utf-8"))
    for p in ("sql/ddl/01_schema.sql", "sql/queries/03_advanced_analytics_65_queries.sql", "docs/index.html"):
        assert Path(p).exists(), f"Missing required file: {p}"
    print("[OK] JSON specs, automation manifests, SQL files, and docs/index.html valid.")


def validate_workbooks() -> None:
    pol = Path("tableau/AEGIS_360_FINAL_POLISHED.twbx")
    v6h = Path("tableau/AEGIS_360_V6_HOTFIX.twbx")
    assert pol.exists() and v6h.exists(), "Missing release candidate TWBX!"

    with zipfile.ZipFile(pol) as z:
        names = z.namelist()
        hypers = [n for n in names if n.endswith(".hyper")]
        assert len(hypers) == 19, f"Expected 19 hypers, got {len(hypers)}"
        twb = ET.fromstring(z.read("AEGIS_360_FINAL_POLISHED.twb"))
        assert len(twb.findall("./worksheets/worksheet")) == 28
        assert len(twb.findall("./dashboards/dashboard")) == 12
        assert len(twb.findall("./windows/window")) == 40
        assert twb.find("./document-format-change-manifest/SortTagCleanup") is not None
        assert twb.find("./document-format-change-manifest/MapboxVectorStylesAndLayers") is not None
        assert len(list(twb.iter("computed-sort"))) == 13
        ws1 = twb.find("./worksheets/worksheet[@name='WS_01_Global_Map']")
        assert ws1 is not None
        for enc in ws1.findall("./table/style/style-rule[@element='axis']/encoding[@attr='space']"):
            if "Longitude" in enc.attrib.get("field", ""):
                assert float(enc.attrib["min"]) <= -18_000_000 and float(enc.attrib["max"]) >= 18_000_000
        for db in twb.findall("./dashboards/dashboard"):
            sz = db.find("./size")
            assert sz is not None and sz.attrib["minwidth"] == "1280" and sz.attrib["minheight"] == "720"
        h_pol = {n: hashlib.sha256(z.read(n)).hexdigest() for n in hypers}

    with zipfile.ZipFile(v6h) as z:
        twb6 = ET.fromstring(z.read("AEGIS_360_V6_HOTFIX.twb"))
        assert len(list(twb6.iter("computed-sort"))) == 0
        h_v6h = {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.endswith(".hyper")}

    assert h_pol == h_v6h and len(h_pol) == 19, "Hyper checksum mismatch between V6_HOTFIX and FINAL_POLISHED!"
    print("[OK] AEGIS_360_FINAL_POLISHED.twbx & V6_HOTFIX.twbx structural + 19/19 Hyper parity checks PASS.")


def validate_hygiene() -> None:
    pat = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[0-9A-Za-z]{36}|gho_[0-9A-Za-z]{36}|BEGIN (RSA|PRIVATE) KEY)")
    bad: list[str] = []
    for p in Path(".").rglob("*"):
        if any(part in (".git", "backups", "__pycache__", ".pytest_cache") for part in p.parts) or not p.is_file():
            continue
        if p.stat().st_size > 50 * 1024 * 1024:
            bad.append(f"LARGE (>50MB): {p} ({p.stat().st_size:,} bytes)")
        if p.suffix in (".py", ".md", ".yml", ".yaml", ".json", ".html", ".sql", ".txt", ".ps1"):
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if pat.search(txt):
                bad.append(f"SECRET?: {p}")
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    print("[OK] File-size (<50MB) and secret hygiene checks PASS.")


def main() -> None:
    validate_json_and_docs()
    validate_workbooks()
    validate_hygiene()


if __name__ == "__main__":
    main()

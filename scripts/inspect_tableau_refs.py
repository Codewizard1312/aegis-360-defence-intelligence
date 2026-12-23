import zipfile, xml.etree.ElementTree as ET
from collections import Counter

refs = [
    ("Superstore", r"C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\Superstore.twbx"),
    ("WorldIndicators", r"C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\World Indicators.twbx"),
]

for label, path in refs:
    print(f"\n==================== {label} ====================")
    with zipfile.ZipFile(path) as z:
        twb = [n for n in z.namelist() if n.endswith(".twb")][0]
        root = ET.fromstring(z.read(twb).decode("utf-8"))

    # 1. All mark classes
    marks = Counter(m.attrib.get("class") for m in root.findall(".//mark"))
    print("Mark classes:", dict(marks))

    # 2. All encoding child tags
    enc_tags = Counter(ch.tag for enc in root.findall(".//encodings") for ch in enc)
    print("Encoding tags:", dict(enc_tags))
    # Show sample <lod>
    lods = root.findall(".//encodings/lod")
    if lods:
        print("Sample <lod>:", [ET.tostring(x, encoding="unicode").strip() for x in lods[:3]])

    # 3. All dashboard style-rule element attributes & formats
    db_sr = Counter(sr.attrib.get("element") for db in root.findall("./dashboards/dashboard") for sr in db.findall("./style/style-rule"))
    print("Dashboard style-rule elements:", dict(db_sr))
    for db in root.findall("./dashboards/dashboard"):
        st = db.find("./style")
        if st is not None and len(list(st)) > 0:
            print("Sample db <style>:", ET.tostring(st, encoding="unicode")[:400])
            break

    # 4. ALL style-rule element values across ENTIRE workbook
    all_sr = Counter(sr.attrib.get("element") for sr in root.findall(".//style-rule"))
    print("All style-rule elements:", dict(all_sr))

    # 5. Worksheet style-rule elements & format attrs
    ws_sr = Counter((sr.attrib.get("element"), f.attrib.get("attr")) for ws in root.findall("./worksheets/worksheet") for sr in ws.findall("./table/style/style-rule") for f in sr.findall("./format"))
    print("Sample ws style-rule (el, attr):", dict(list(ws_sr.items())[:12]))

    # 6. Zone type-v2 values
    zt = Counter(z.attrib.get("type-v2") for z in root.findall(".//zone") if "type-v2" in z.attrib)
    print("Zone type-v2 values:", dict(zt))

    # 7. Any button / navigation / goto-sheet XML
    btns = root.findall(".//button")
    print("Count <button>:", len(btns))
    navs = root.findall(".//zone[@type-v2='dashboard-object']")
    print("Count dashboard-object zones:", len(navs))
    if navs:
        print("Sample dashboard-object:", ET.tostring(navs[0], encoding="unicode")[:400])

    # 8. Sample Geographic / Map worksheet (if it uses Latitude (generated))
    for ws in root.findall("./worksheets/worksheet"):
        txt = ET.tostring(ws, encoding="unicode")
        if "Latitude (generated)" in txt or "Multipolygon" in txt or "Polygon" in txt:
            print(f"\n--- MAP WORKSHEET: {ws.attrib['name']} ---")
            for el_name in ("mapsources",):
                pass
            rows = ws.find("./table/rows")
            cols = ws.find("./table/cols")
            panes = ws.find("./table/panes")
            print("  rows:", rows.text if rows is not None else None)
            print("  cols:", cols.text if cols is not None else None)
            print("  marks:", [m.attrib for m in panes.findall(".//mark")])
            print("  encodings:", [ET.tostring(e, encoding="unicode").strip()[:220] for e in panes.findall(".//encodings")])
            # Show column-instance for lat/lon
            cis = [ET.tostring(ci, encoding="unicode").strip() for ci in ws.findall(".//column-instance") if "Latitude" in ET.tostring(ci, encoding="unicode") or "Longitude" in ET.tostring(ci, encoding="unicode")]
            print("  lat/lon column-instances:", cis[:4])
            # Show datasource <column> for geo
            gcols = [ET.tostring(c, encoding="unicode").strip() for c in ws.findall(".//datasource-dependencies/column") if "semantic-role" in c.attrib or "Latitude" in c.attrib.get("name","") or "Longitude" in c.attrib.get("name","")]
            print("  geo dep cols:", gcols[:5])
            break

    # 9. Check <mapsources> at workbook root
    ms = root.find("mapsources")
    if ms is not None:
        print("Root <mapsources>:", ET.tostring(ms, encoding="unicode")[:400])
    # 10. Check <zone-style> format attrs
    zsa = Counter(f.attrib.get("attr") for f in root.findall(".//zone-style/format"))
    print("zone-style format attrs:", dict(zsa))
    # 11. Check <actions> command values
    ac = [(a.attrib.get("caption"), [cm.attrib.get("command") for cm in a.findall("./command")], [p.attrib for p in a.findall("./command/param")][:3]) for a in root.findall("./actions/action")]
    print("Actions:", ac[:5])
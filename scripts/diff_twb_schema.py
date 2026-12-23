import zipfile, xml.etree.ElementTree as ET

def extract_vocab(root):
    tags = set()
    tag_attrs = {}
    enums = {
        "mark/@class": set(),
        "style-rule/@element": set(),
        "zone/@type-v2": set(),
        "action/command/@command": set(),
        "encodings/*": set(),
        "relation/@type": set(),
        "format/@attr": set(),
        "size/@sizing-mode": set(),
        "column/@param-domain-type": set(),
    }
    for el in root.iter():
        tags.add(el.tag)
        tag_attrs.setdefault(el.tag, set()).update(el.attrib.keys())
        if el.tag == "mark" and "class" in el.attrib:
            enums["mark/@class"].add(el.attrib["class"])
        if el.tag == "style-rule" and "element" in el.attrib:
            enums["style-rule/@element"].add(el.attrib["element"])
        if el.tag == "zone" and "type-v2" in el.attrib:
            enums["zone/@type-v2"].add(el.attrib["type-v2"])
        if el.tag == "command" and "command" in el.attrib:
            enums["action/command/@command"].add(el.attrib["command"])
        if el.tag == "encodings":
            for ch in el:
                enums["encodings/*"].add(ch.tag)
        if el.tag == "relation" and "type" in el.attrib:
            enums["relation/@type"].add(el.attrib["type"])
        if el.tag == "format" and "attr" in el.attrib:
            enums["format/@attr"].add(el.attrib["attr"])
        if el.tag == "size" and "sizing-mode" in el.attrib:
            enums["size/@sizing-mode"].add(el.attrib["sizing-mode"])
        if el.tag == "column" and "param-domain-type" in el.attrib:
            enums["column/@param-domain-type"].add(el.attrib["param-domain-type"])
    return tags, tag_attrs, enums

ref_tags, ref_ta, ref_enums = set(), {}, {}
for p in [
    r"C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\Superstore.twbx",
    r"C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\World Indicators.twbx",
]:
    with zipfile.ZipFile(p) as z:
        twb = [n for n in z.namelist() if n.endswith(".twb")][0]
        r = ET.fromstring(z.read(twb).decode("utf-8"))
        tg, ta, en = extract_vocab(r)
        ref_tags |= tg
        for k, v in ta.items():
            ref_ta.setdefault(k, set()).update(v)
        for k, v in en.items():
            ref_enums.setdefault(k, set()).update(v)

# Also inspect exact Sale Map <style> and <map> and dashboard <style> + <zone>
with zipfile.ZipFile(r"C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\Superstore.twbx") as z:
    ss = ET.fromstring(z.read("Superstore.twb").decode("utf-8"))
    for ws in ss.findall("./worksheets/worksheet"):
        if ws.attrib["name"] == "Sale Map":
            print("=== AUTHENTIC SALE MAP <style> ===")
            print(ET.tostring(ws.find("./table/style"), encoding="unicode")[:700])
            print("=== AUTHENTIC SALE MAP <panes> ===")
            print(ET.tostring(ws.find("./table/panes"), encoding="unicode")[:700])
    # Show a text zone with background-color
    for z_el in ss.findall(".//zone[@type-v2='text']"):
        print("=== AUTHENTIC TEXT ZONE ===")
        print(ET.tostring(z_el, encoding="unicode")[:600])
        break

# Now compare AEGIS_360.twb (V2) against authentic reference union
aegis = ET.fromstring(open("tableau/AEGIS_360.twb", "r", encoding="utf-8").read())
a_tags, a_ta, a_enums = extract_vocab(aegis)

print("\n=== TAGS IN AEGIS V2 NOT IN AUTHENTIC TABLEAU SAMPLES ===")
print(sorted(a_tags - ref_tags))

print("\n=== ENUM VALUES IN AEGIS V2 NOT IN AUTHENTIC SAMPLES ===")
for k, vals in a_enums.items():
    diff = sorted(vals - ref_enums.get(k, set()))
    if diff:
        print(f"  {k}: {diff}  (authentic: {sorted(ref_enums.get(k, set()))})")

print("\n=== ATTRIBUTES IN AEGIS V2 NOT IN AUTHENTIC SAMPLES (FOR SHARED TAGS) ===")
for tg in sorted(a_tags & ref_tags):
    diff = sorted(a_ta[tg] - ref_ta[tg])
    if diff:
        print(f"  <{tg}>: {diff}")

print("\n=== CHECK AEGIS <dashboard> <size> & <windows> ===")
for sz in aegis.findall("./dashboards/dashboard/size")[:1]:
    print("  AEGIS size:", sz.attrib)
print("  Ref sizes:", set(str(s.attrib) for s in ss.findall("./dashboards/dashboard/size")))
print("  AEGIS <windows>:", ET.tostring(aegis.find("./windows"), encoding="unicode").strip())
print("  Ref <window> sample:", ET.tostring(ss.findall("./windows/window")[0], encoding="unicode").strip()[:400])
print("  AEGIS <action> sample:", ET.tostring(aegis.findall("./actions/action")[0], encoding="unicode").strip())
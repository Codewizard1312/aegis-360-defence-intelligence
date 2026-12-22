import urllib.request, json

HEADERS = {"User-Agent": "AEGIS360-Research/1.0 (https://github.com/aegis-360-defence-intelligence)"}

def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())

wb_indicators = [
    "MS.MIL.XPND.CD", "MS.MIL.XPND.GD.ZS", "MS.MIL.XPND.ZS", "MS.MIL.XPND.CN",
    "MS.MIL.TOTL.P1", "MS.MIL.TOTL.TF.ZS", "MS.MIL.MPRT.KD", "MS.MIL.XPRT.KD",
    "NY.GDP.MKTP.CD", "NY.GDP.MKTP.KD", "NY.GDP.MKTP.KD.ZG", "NY.GDP.DEFL.ZS",
    "FP.CPI.TOTL.ZG", "FP.CPI.TOTL", "SP.POP.TOTL", "PA.NUS.FCRF",
    "GC.DOD.TOTL.GD.ZS", "GC.NLD.TOTL.GD.ZS", "GC.XPN.TOTL.GD.ZS", "GC.XPN.INTP.RV.ZS",
    "GC.REV.XGRT.GD.ZS", "EG.IMP.CONS.ZS", "EG.USE.PCAP.KG.OE", "NE.TRD.GNFS.ZS",
    "PV.EST", "GE.EST", "RL.EST", "CC.EST", "RQ.EST", "VA.EST",
    "BN.CAB.XOKA.GD.ZS", "FI.RES.TOTL.CD",
]

for ind in wb_indicators:
    try:
        j = get_json(f"https://api.worldbank.org/v2/country/IND;USA/indicator/{ind}?format=json&date=2018:2025&per_page=30")
        if len(j) >= 2 and j[1]:
            non_null = [(x["countryiso3code"], x["date"], x["value"]) for x in j[1] if x["value"] is not None]
            yrs = sorted(set(x[1] for x in non_null))
            print(f"OK {ind:22s} last={j[0].get('lastupdated')} yrs={yrs} sample={non_null[:2]}")
        else:
            print(f"EMPTY {ind:22s} msg={j}")
    except Exception as e:
        print(f"ERR {ind:22s} {e}")

# Also inspect USGS 2026 item files with download URLs
for iid in ["696a75d5d4be0228872d3bf8", "69837e43b66b01367d7ec7c7"]:
    j = get_json(f"https://www.sciencebase.gov/catalog/item/{iid}?format=json&fields=title,files,dates,citation")
    print(f"\nUSGS {iid}: {j.get('title')}")
    for f in j.get("files", []):
        print("  file:", f.get("name"), f.get("size"), f.get("url"))
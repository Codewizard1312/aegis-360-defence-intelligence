import urllib.request, json, re

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"}

def fetch_bytes(url, limit=300000):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.status, r.headers.get("Content-Type"), r.read(limit)

tests = {
    "wb_milex": "https://api.worldbank.org/v2/country/IND;USA;CHN/indicator/MS.MIL.XPND.CD?format=json&date=2020:2025&per_page=50",
    "wb_wgi": "https://api.worldbank.org/v2/country/IND;USA/indicator/PV.EST?format=json&source=3&date=2020:2025&per_page=50",
    "imf_gdp": "https://www.imf.org/external/datamapper/api/v1/NGDP_RPCH/IND/USA/CHN",
    "gpr_xls": "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls",
    "sipri_milex_page": "https://www.sipri.org/databases/milex",
    "sipri_ind_page": "https://www.sipri.org/databases/arms-industry",
    "nato_page": "https://www.nato.int/cps/en/natohq/news_246944.htm",
    "usgs_sb": "https://www.sciencebase.gov/catalog/items?q=Data+release+for+mineral+commodity+summaries+2026&format=json&max=3&fields=title,files,id",
    "comtrade_preview": "https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=699&period=2023&cmdCode=93&flowCode=M&maxRecords=5",
}

for name, url in tests.items():
    try:
        status, ctype, data = fetch_bytes(url)
        info = f"OK {status} {ctype} len={len(data)}"
        if name == "wb_milex":
            j = json.loads(data)
            info += f" last={j[0].get('lastupdated')} sample={[(x['countryiso3code'], x['date'], x['value']) for x in j[1][:3]]}"
        elif name == "wb_wgi":
            j = json.loads(data)
            info += f" last={j[0].get('lastupdated')} sample={[(x['countryiso3code'], x['date'], x['value']) for x in j[1][:3]]}"
        elif name == "imf_gdp":
            j = json.loads(data)
            ind_vals = j.get("values", {}).get("NGDP_RPCH", {}).get("IND", {})
            info += f" IND_2022_2026={ {k: ind_vals.get(k) for k in ['2022','2023','2024','2025','2026']} }"
        elif name in ("sipri_milex_page", "sipri_ind_page"):
            html = data.decode("utf-8", errors="replace")
            links = re.findall(r'href="([^"]*\.(?:xlsx?|csv)[^"]*)"', html, re.I)
            info += f" file_links={links[:6]}"
        elif name == "nato_page":
            html = data.decode("utf-8", errors="replace")
            links = re.findall(r'href="([^"]*\.(?:xlsx?|pdf|csv)[^"]*)"', html, re.I)
            info += f" file_links={links[:6]}"
        elif name == "usgs_sb":
            j = json.loads(data)
            items = j.get("items", [])
            info += f" items={[(it.get('id'), it.get('title'), [f.get('name') for f in it.get('files', [])][:4]) for it in items]}"
        elif name == "comtrade_preview":
            j = json.loads(data)
            info += f" count={j.get('count')} error={j.get('error')}"
        print(f"[{name}] {info}")
    except Exception as e:
        print(f"[{name}] ERR: {e}")
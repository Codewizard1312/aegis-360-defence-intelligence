import urllib.request, json
for url in [
    "https://api.worldbank.org/v2/source/3/indicator?format=json&per_page=100",
    "https://api.worldbank.org/v2/country/IND/indicator/PV.EST?format=json&source=3",
    "https://api.worldbank.org/v2/indicator?format=json&source=3&per_page=50",
    "https://data360api.worldbank.org/data360/indicators?datasetId=WB_WGI",
]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "AEGIS360-Research/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read(1500).decode("utf-8", errors="replace")
            print("OK", url, "\n ", body[:400])
    except Exception as e:
        print("ERR", url, e)
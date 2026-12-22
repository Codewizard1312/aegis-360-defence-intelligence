# 1. Patch etl.py to chain 2025 USA deflator via observed USA GDP deflator (NY.GDP.DEFL.ZS)
p = "src/aegis/etl.py"
t = open(p, "r", encoding="utf-8").read()
old = '''    us_cpi = wide[wide["country_iso3"] == "USA"][["year", "FP.CPI.TOTL"]].dropna().copy()
    base_s = us_cpi.loc[us_cpi["year"] == 2015, "FP.CPI.TOTL"]
    base_val = float(base_s.iloc[0]) if len(base_s) else 100.0
    us_cpi["us_cpi_deflator_factor"] = us_cpi["FP.CPI.TOTL"] / base_val
    merged = wide.merge(us_cpi[["year", "us_cpi_deflator_factor"]], on="year", how="left")'''
new = '''    us_ref = wide[wide["country_iso3"] == "USA"][["year", "FP.CPI.TOTL", "NY.GDP.DEFL.ZS"]].sort_values("year").copy()
    base_s = us_ref.loc[us_ref["year"] == 2015, "FP.CPI.TOTL"].dropna()
    base_val = float(base_s.iloc[0]) if len(base_s) else 100.0
    us_ref["us_cpi_deflator_factor"] = us_ref["FP.CPI.TOTL"] / base_val
    # Chain missing tail year (e.g. 2025) from observed US GDP deflator growth so 2025 real USD is not NaN
    us_ref = us_ref.reset_index(drop=True)
    for i in range(1, len(us_ref)):
        if pd.isna(us_ref.loc[i, "us_cpi_deflator_factor"]) and pd.notna(us_ref.loc[i - 1, "us_cpi_deflator_factor"]):
            d_cur, d_prev = us_ref.loc[i, "NY.GDP.DEFL.ZS"], us_ref.loc[i - 1, "NY.GDP.DEFL.ZS"]
            if pd.notna(d_cur) and pd.notna(d_prev) and d_prev > 0:
                us_ref.loc[i, "us_cpi_deflator_factor"] = us_ref.loc[i - 1, "us_cpi_deflator_factor"] * (d_cur / d_prev)
    merged = wide.merge(us_ref[["year", "us_cpi_deflator_factor"]], on="year", how="left")'''
assert old in t, "Target block not found in etl.py"
t = t.replace(old, new)
open(p, "w", encoding="utf-8").write(t)
print("Patched etl.py deflator chaining.")
# Data Sources & Licensing Register — AEGIS 360

All datasets used in AEGIS 360 are **legally accessible, publicly available, and non-sensitive**.
No classified locations, operational vulnerabilities, tactical intelligence, or paywalled data are included.

| Source ID | Dataset | Publisher | Access URL | License / Terms | Attribution Requirement | Coverage |
|---|---|---|---|---|---|---|
| `SIPRI_WB_WDI` | Military Expenditure & Arms Transfers (TIV) via World Bank WDI | SIPRI / World Bank | https://api.worldbank.org/v2/country/all/indicator/MS.MIL.XPND.CD | CC BY 4.0 (WB); SIPRI underlying terms | Cite SIPRI & World Bank WDI | 1990–2025 |
| `WB_WDI` | World Development Indicators (GDP, CPI, Debt, Fiscal, FX, Energy) | World Bank / IMF / IEA | https://data.worldbank.org/indicator | CC BY 4.0 | Cite World Bank Open Data | 1990–2025 |
| `WB_WGI` | Worldwide Governance Indicators (Source 3, `GOV_WGI_*.EST` / `.SC`) | World Bank | https://www.govindicators.org | CC BY 4.0 | Cite World Bank WGI | 1996–2025 |
| `GPR_CI` | Geopolitical Risk (GPR) Index | Dario Caldara & Matteo Iacoviello | https://www.matteoiacoviello.com/gpr.htm | Open academic/public use | Cite Caldara & Iacoviello (2022), *AER* | 1990–latest monthly |
| `USGS_MCS2026` | Mineral Commodity Summaries 2026 Data Release | U.S. Geological Survey (NMIC) | https://doi.org/10.5066/P1WKQ63T | CC0 1.0 Public Domain | U.S. Government Work (cite DOI) | 2021–2025 |
| `UN_COMTRADE` | UN Comtrade Public Preview API (HS Chapter 93) | UN Statistics Division | https://comtradeplus.un.org/ | UN Comtrade Terms of Use | Cite UN Comtrade | 2020–2024 sample |
| `INDIA_MOD_PIB` | India Union Budget BE, Defence Production & Exports | MoF / MoD / DDP / PIB / PRS | https://pib.gov.in/ | Public Official Releases | Cite GoI MoD / PIB / PRS | FY13-14 to FY26-27 BE |
| `SIPRI_ARMS_IND` | SIPRI Top 100 Aggregate Totals & Cited Highlights | SIPRI | https://www.sipri.org/databases/arms-industry | SIPRI Terms (non-commercial) | Cite SIPRI Arms Industry Database | 2019–2025 |

## Manual Drop Instructions (Optional Full Official Excel Files)
Because SIPRI web downloads reset automated scripts (connection policy) and NATO reports rotate URLs, users wanting full company-level or NATO national-currency breakdowns can download them manually in a browser and save to `data/raw/manual/`:
1. **SIPRI Military Expenditure Database**: https://www.sipri.org/databases/milex (click *Download Excel*)
2. **SIPRI Arms Industry Top 100**: https://www.sipri.org/databases/arms-industry (click *Data for the SIPRI Top 100*)
3. **NATO Defence Expenditure Reports**: https://www.nato.int/ (search *Defence Expenditure of NATO Countries Excel*)
4. **SIPRI Arms Transfers Register**: https://armstransfers.sipri.org/ (filter → *Download as CSV*)

> **Methodological Warning**: SIPRI TIV (volume indicator in constant 1990 USD prices) and UN Comtrade HS-93 (customs merchandise value in current USD) measure fundamentally different quantities and are **never summed together**.
# AEGIS 360 — Security & Public Data Licensing Report

- **Secret Scan (`git grep` + CI workflow)**: `0` AWS keys, GitHub tokens, API keys, or private keys in tracked files.
- **Large File Audit**: Largest tracked file is `data/raw/world_bank/wdi_panel_1990_2025.csv` (`9.35 MB`); `.gitignore` excludes `backups/`, `*.duckdb`, standalone `tableau/extracts/*.hyper`, raw `.xls/.xlsx/.zip/.pdf`, and local runtime screenshots.
- **Sensitive Content Check**: Exclusively public, aggregate economic/industrial statistics; zero classified information, military locations, operational vulnerabilities, tactical intelligence, or PII.
- **Source Redistribution Register**: Verified against `DATA_LICENSES.md`:
  - World Bank WDI / WGI (CC BY 4.0) — public redistribution OK with attribution.
  - USGS MCS 2026 (CC0 1.0 Public Domain) — public redistribution OK.
  - Caldara & Iacoviello GPR (open academic/public use) — cite Caldara & Iacoviello (2022), *AER*.
  - GoI MoF / MoD / DDP / PIB public releases — public redistribution OK with attribution.
  - SIPRI Top 100 aggregate & cited highlights / SIPRI TIV — non-commercial portfolio use with attribution.
  - UN Comtrade public preview HS-93 (2020–2024) — UN Comtrade Terms of Use with attribution.
- **Host Security Note**: Windows Defender Controlled Folder Access (`EnableControlledFolderAccess=1`) was respected and NOT disabled or modified.

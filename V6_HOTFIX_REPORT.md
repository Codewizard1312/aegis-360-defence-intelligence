# AEGIS 360 — V6 Critical Compatibility Hotfix Report

**Date**: 2026-12-23
**Base Commit**: `f440081d0b6c092b9b4c412b64d083c194807396`
**Hotfix Script**: `src/aegis/hotfix_v6.py`
**Release Candidate**: `tableau/AEGIS_360_V6_HOTFIX.twbx` (`2,922,555` bytes, 20 ZIP entries) & `tableau/AEGIS_360_V6_HOTFIX.twb` (`795,037` bytes)
**Backup Location**: `backups/v6_pre_hotfix/` (contains untouched `AEGIS_360_V6_ENTERPRISE.twbx`, `.twb`, `upgrade_v5_to_v6.py`, `test_aegis_pipeline.py`)
**Preserved Working Base**: `tableau/AEGIS_360_V5_HOTFIX.twbx` (untouched; SHA-256 verified identical across all 19 `.hyper` extracts)
**Tableau Desktop GUI Acceptance**: **PENDING USER OPEN** (CLI environment cannot operate the Tableau Desktop GUI; automated XML/structural checks do NOT guarantee GUI acceptance)

---

## 1. Exact Tableau Desktop 2026.2 Error Log Diagnosis (66 Errors)

From `C:\Users\Ayush Bhushan\Documents\My Tableau Repository\Logs\log.txt` (line 882, `detailed-error-msg`), opening `tableau/AEGIS_360_V6_ENTERPRISE.twbx` produced **exactly 66 parser validation errors** across **2 defect categories**:

### Defect Category 1 — Invalid `<column>` Placement inside `<datasource>` (1 error)
- **Line**: `Error(1519,262)`
- **Message**: `element 'column' is not allowed for content model '(repository-location?,connection?,utility-dimensions?,dimension*,overridable-settings?,aliases?,column,column-instance,group?,mapped-images?,drill-paths?,unlinked-server-hierarchies?,folders-common?,folders-parameters?,actions?,calculated-members?,extract?,layout?,style,semantic-values?,date-options?,default-date-format?,default-sorts?,field-sort-info?,datasource-dependencies*,explainability?,filter,object-graph?)'`
- **Root Cause**: `src/aegis/upgrade_v5_to_v6.py` called `ET.SubElement(m_ds, "column", ...)` for `[Calc_India_Highlight]`, appending `<column>` **after `<object-graph>`** in `federated.aegis_country_year_master`.
- **Fix Applied**: Removed `[Calc_India_Highlight]` from `federated.aegis_country_year_master`, removed the 2 dependent `<column>` and 2 `<column-instance>` entries added for it inside `WS_03_Top_Spenders` (`[Calc_India_Highlight]`, `[none:Calc_India_Highlight:nk]`, `[country_iso3]`, `[none:country_iso3:nk]`), and restored `WS_03_Top_Spenders`'s exact V5 `<encodings>` (`<color column="[federated.aegis_country_year_master].[avg:milex_pct_gdp:qk]" />`) at the exact original `<pane>` child index (`['view', 'mark', 'encodings', 'style']`).

### Defect Category 2 — Unsupported `<computed-sort>` Elements (65 errors = 13 × 5)
- **Lines**: `6109, 6210, 6470, 6574, 6678, 6730, 6782, 6834, 6886, 6990, 7042, 7094, 7406`
- **Messages** (5 per element):
  - `no declaration found for element 'computed-sort'`
  - `attribute 'column' is not declared for element 'computed-sort'`
  - `attribute 'direction' is not declared for element 'computed-sort'`
  - `attribute 'using' is not declared for element 'computed-sort'`
  - `element 'computed-sort' is not allowed for content model '(datasources?,mapsources?,datasource-dependencies*,filter,sort,perspectives,slices?,aggregation)'`
- **Root Cause**: Authentic sample workbooks (`World Indicators.twbx`, `Superstore.twbx`) include `<SortTagCleanup />` inside `<document-format-change-manifest>`, which enables `<computed-sort>` / `<manual-sort>`. The Tableau-saved V5 workbook does **not** include `<SortTagCleanup />`, so Tableau Desktop 2026.2 enforces the `<table/view>` model containing `<sort>` and rejects `<computed-sort>`.
- **Fix Applied**: Removed **all 13 `<computed-sort>` elements** completely across these worksheets (without renaming them to `<sort>` and without modifying `<document-format-change-manifest>`):
  - `WS_03_Top_Spenders`, `WS_05_Pct_GDP_Rank`, `WS_10_Inflation_Gap`, `WS_12_Risk_Ranking`, `WS_14_Industry_Subset`, `WS_15_Arms_Imports_TIV`, `WS_16_Arms_Exports_TIV`, `WS_17_Critical_Minerals_NIR`, `WS_18_Mineral_Suppliers`, `WS_20_Forecast_MAPE`, `WS_21_Stress_Affordability`, `WS_22_Stress_Import_Shock`, `WS_28_Macro_Regression_Coefs`
- Horizontal bar orientation (`rows` = dimension, `cols` = measure) is preserved on all 13 worksheets.

---

## 2. Exact Element-Count Diff (`V6_ENTERPRISE` → `V6_HOTFIX`)

| XML Element | `V6_ENTERPRISE` | `V6_HOTFIX` | Delta | Reason |
|---|---:|---:|---:|---|
| `<calculation>` | 107 | 106 | -1 | Removed `[Calc_India_Highlight]` |
| `<column>` | 284 | 281 | -3 | 1 datasource col + 2 `WS_03` dep cols (`[Calc_India_Highlight]`, `[country_iso3]`) |
| `<column-instance>` | 109 | 107 | -2 | 2 `WS_03` dep instances (`none:Calc_India_Highlight:nk`, `none:country_iso3:nk`) |
| `<computed-sort>` | 13 | 0 | -13 | Removed all 13 unsupported `<computed-sort>` elements |
| All other elements | unchanged | unchanged | 0 | Zero unrelated modifications |

- **Calculated field columns (incl. parameters)**: `V5 = 99`, `V6_HOTFIX = 99` (exact match).
- **`<document-format-change-manifest>`**: Byte-for-byte identical to Tableau-saved V5.
- **19 `.hyper` extracts**: SHA-256 identical to Tableau-saved V5 (`19/19`).
- **XML `<workbook>` namespace**: Clean `xmlns:user="http://www.tableausoftware.com/xml/user"` (`0` mangled `ns0:` prefixes).

---

## 3. Preserved V6 Improvements

All non-conflicting V6 improvements remain intact:
- Enterprise palette (`#0B1220` navy canvas, `#131F32` slate cards, `#334155` borders, `#F8FAFC` / `#94A3B8` text).
- Responsive `1280×720` minimum dashboard sizing (`sizing-mode="range"`).
- Business-friendly worksheet titles and updated executive subtitles.
- Disabled vertical column gridlines (`scope="cols" value="off"`).
- Snapshot year filters (`WS_01`, `WS_03`, `WS_05`, `WS_14`: `2025`; `WS_06`: `2024`).
- `WS_02_Global_Trend` dual-series `Measure Names` / `Measure Values` (Nominal + Real 2015 USD).
- `WS_11_GPR_Timeline` filtered to `country_iso3 = "WLD"`.
- `WS_13_Industry_Total` (`is_aggregate = true`) vs `WS_14_Industry_Subset` (`is_aggregate = false`, `2025`).
- `WS_15` / `WS_16` filtered to `source_system = "SIPRI_TIV"`.
- `WS_17` / `WS_18` strategic mineral `record_type` + `is_strategic_mineral = true`.
- `WS_19_Forecast_Bands` filtered to `entity_id = "WLD"` and `is_selected_model = true`.
- `WS_21_Stress_Affordability` (`IND`, `projection_step = 5`) and `WS_22_Stress_Import_Shock` (`currency_depreciation`, `projection_step = 5`).
- Country-level `<lod>` detail on `WS_06`, `WS_23`, `WS_25`.
- `WS_24_DQ_Matrix` using `cnt:check_name:qk`.
- Horizontal bar orientation preserved on all 13 ranking sheets.

---

## 4. Verification Results

| Check | Command | Exit Code | Result |
|---|---|---:|---|
| Automated Pytest suite (incl. 4 new V6 regression tests) | `python -m pytest -v tests/test_aegis_pipeline.py` | `0` | **32 passed in 4.99s** |
| Analytical SQL audit | `python scripts/audit_sql_65.py` | `0` | **65/65 PASSED, 0 FAILED** |
| Hyper extract parity vs V5 | SHA-256 check in `hotfix_v6.py` & `test_31` | `0` | **19/19 identical** |
| Tableau Desktop `2026.2` GUI open | Manual user check required | — | **PENDING** |

---

## 5. Explanation of Previous Commands That Exited with Code 1

Per request, here are the exact reasons earlier session commands returned exit code `1`:
1. **Early `pip install` / `python -c` probes**: Sandbox lacked network access, PowerShell 5.1 stripped inner quotes in `python -c`, or `duckdb` was not yet installed.
2. **Package install tasks (`task-15`, `task-39`)**: `pip` printed `[notice]` / `WARNING` lines to `stderr`, which PowerShell 5.1 converts to `NativeCommandError` (exit code `1`) under `2>&1` even when installation succeeded.
3. **Sandboxed `pytest` (`task-176`)**: `_duckdb` native DLL failed to load inside the sandbox (`0xc0000008`); running outside the sandbox (`BypassSandbox: true`) passes cleanly.
4. **Zip inspection helper**: One probe script placed `z.read(twb)` outside its `with zipfile.ZipFile(...) as z:` block, raising `ValueError: Attempt to use ZIP archive that was already closed`.
5. **V6 verification task (`task-304`)**: Both `pytest` (`28/28`) and `audit_sql_65.py` (`65/65`) actually succeeded, but piping `python scripts/audit_sql_65.py 2>&1 | Select-Object -First 3` closed the pipe early, causing PowerShell / Python to emit exit code `1`.
6. **Sandboxed `git commit`**: Sandbox denied write access to `.git/index.lock`; committing with `BypassSandbox: true` succeeded cleanly.
7. **This turn's bare `pytest` call**: `pytest` was not directly on `PATH`; running `python -m pytest` passed `32/32` with exit code `0`.

---

## 6. Controlled Fallback Plan (If `AEGIS_360_V6_HOTFIX.twbx` Fails to Open)

1. Stop editing `V6_HOTFIX` and revert to the confirmed working Tableau-saved **`tableau/AEGIS_360_V5_HOTFIX.twbx`**.
2. Inspect the newest error block in `Documents\My Tableau Repository\Logs\log.txt`.
3. Apply **one** category of changes at a time (e.g., palette/sizing → snapshot filters → dual-series `WS_02` → `WS_01` dark map style), opening and saving in Tableau Desktop 2026.2 after each batch.
4. See [V6_MANUAL_SORT_COLOR_GUIDE.md](file:///c:/Users/Ayush%20Bhushan/Desktop/B.tech%20CSE%20AIML/Data_Analytics_Portfolio/Tableau_projects/AEGIS%20360/V6_MANUAL_SORT_COLOR_GUIDE.md) for completing descending sorts and India amber highlight natively inside Tableau Desktop.

# TABLEAU_V5_HOTFIX_REPORT.md — Minimal Targeted Schema Hotfix

**Pre-Hotfix Git Commit**: `dd45fb2` (backup preserved at `backups/v4_pre_schema_hotfix/`)  
**Target Workbook**: **`tableau/AEGIS_360_V5_HOTFIX.twbx`** (`2,673,716 bytes`, 20 entries)  
**Companion Standalone XML**: `tableau/AEGIS_360_V5_HOTFIX.twb` (`384,310 bytes`)

---

## 1. Original 156 Error Messages Diagnosed
All 156 errors in Tableau Desktop `2026.2` came from **52 invalid `<simple-id uuid="{...}"/>` elements** (3 errors per element: undeclared element, undeclared `uuid` attribute, disallowed in content model):
- **12** `<simple-id>` inside `<dashboard>` (`lines 6339–6950`) → 36 errors
- **28** `<simple-id>` inside `<window class="worksheet">` (`lines 6976–7801`) → 84 errors
- **12** `<simple-id>` inside `<window class="dashboard">` (`lines 6976–7801`) → 36 errors
- **Total**: **`52 × 3 = 156` errors**.

*(Why samples accepted `<simple-id>`: authentic `Superstore.twb` and `World Indicators.twb` include `<WindowsPersistSimpleIdentifiers/>` inside `<document-format-change-manifest>`; our workbook does not.)*

## 2. Minimal Generator Changes (`src/aegis/build_tableau_workbook.py`)
- Removed **only** the 3 `<simple-id>` emission lines (and unused `import uuid`).
- Switched output target to `AEGIS_360_V5_HOTFIX.twb` / `.twbx`.
- Also stripped `<simple-id>` from the 3 minimal diagnostic workbooks (`TEST_01_native_csv.twb`: 1 removed, `TEST_02_native_hyper.twbx`: 1 removed, `TEST_05_dashboard_2ws.twbx`: 4 removed).

## 3. Exact V4 vs V5 XML Diff
- **Added lines**: **`0`**
- **Removed lines**: **`52`** *(all 52 are `<simple-id .../>` lines!)*
- **Non-`simple-id` removed lines**: **`0`** (`[]`)
- Full diff snippet saved in `reports/v4_vs_v5_xml_diff.txt`.

## 4. Preserved Structures & Content Models
- **28 / 28** worksheet `<window class="worksheet" hidden="true">` registrations preserved (preventing V3 runtime assert `0x2805CF18`!), child model: `('cards', 'viewpoint')`.
- **12 / 12** dashboard `<window class="dashboard">` registrations preserved, child model: `('viewpoints', 'active')` *(verified valid without `<device-preview>` via `World Indicators.twb` → `Global Indicators`)*.
- **12 / 12** `<dashboard>` child model: `('style', 'size', 'zones')`.
- **ALL** V3 repairs preserved (`Multipolygon`, `<lod>`, zero `element="dash"`, zero `<button>`).
- **ALL** 90 calculated fields, 28 worksheets, 12 dashboards, DuckDB warehouse, SQL queries, models, risk/stress engines untouched.

## 5. Hyper Extract Checksum Comparison
- **SHA-256 comparison (V4 TWBX vs V5 TWBX)**: **`19 / 19` `.hyper` extracts BYTE-FOR-BYTE IDENTICAL**.

## 6. Automated Regression Test Results *(NOT GUI Acceptance)*
- **Pytest**: **`28 / 28 PASSED in 2.14s`** (includes new `test_28_v5_no_simple_id_and_hyper_checksums_unchanged` and updated `test_27`).
- **SQL Audit**: **`65 / 65 PASSED, 0 FAILED`**.

## 7. Remaining Limitations & GUI Acceptance Status
- **Actual Tableau Desktop `2026.2` GUI Acceptance**: **⏳ PENDING USER OPEN**.
- Do **not** deploy to Tableau Public or GitHub until Tableau Desktop opens `tableau/AEGIS_360_V5_HOTFIX.twbx` cleanly.
- **If V5 still fails**: Stop generating full workbooks immediately and open `TEST_01_native_csv.twb` → `TEST_02_native_hyper.twbx` → `TEST_05_dashboard_2ws.twbx` (plus inspect the newest log in `My Tableau Repository\Logs\`) to isolate the exact smallest failing element before switching to a native Tableau-saved base workbook.
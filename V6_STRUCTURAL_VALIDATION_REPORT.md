# AEGIS 360 — V6 Structural Validation Report

**Target File**: `tableau/AEGIS_360_V6_HOTFIX.twbx` / `tableau/AEGIS_360_V6_HOTFIX.twb`
**Validator Coverage**: `src/aegis/hotfix_v6.py` + `tests/test_aegis_pipeline.py` (`test_29`–`test_32`)
**Authoritative Reference**: Verbatim Tableau Desktop `2026.2` content models printed in `Documents\My Tableau Repository\Logs\log.txt` (line 882) + authentic Tableau-saved `AEGIS_360_V5_HOTFIX.twbx`.

> **Important Distinction**: Passing XML well-formedness, structural content-model checks, and Pytest regression tests is **not** equivalent to Tableau Desktop GUI acceptance. GUI acceptance remains **PENDING** until the user opens `tableau/AEGIS_360_V6_HOTFIX.twbx` in Tableau Desktop 2026.2.

---

## 1. Content Models Checked (Verbatim from Tableau Desktop 2026.2)

1. **`<datasource>` content model**:
   `(repository-location?, connection?, utility-dimensions?, dimension*, overridable-settings?, aliases?, column, column-instance, group?, mapped-images?, drill-paths?, unlinked-server-hierarchies?, folders-common?, folders-parameters?, actions?, calculated-members?, extract?, layout?, style, semantic-values?, date-options?, default-date-format?, default-sorts?, field-sort-info?, datasource-dependencies*, explainability?, filter, object-graph?)`
2. **`<table/view>` content model** (without `<SortTagCleanup />`):
   `(datasources?, mapsources?, datasource-dependencies*, filter, sort, perspectives, slices?, aggregation)`
3. **`<dashboard>` content model** (with `<WindowsPersistSimpleIdentifiers />` permitting `<simple-id>` as written by Tableau-saved V5):
   `(((layout-options?) | (repository-location?)), style, size?, datasources, datasource-dependencies*, zones, devicelayouts, simple-id?)`
4. **`<pane>` child order**: Matched exactly against Tableau-saved V5 for all 28 worksheets.

---

## 2. Structural Validation Results (`V6_HOTFIX`)

| Check | Status | Details |
|---|---|---|
| `<datasource>` element ordering (20 datasources) | ✅ PASS | `0` violations (previously 1: `[Calc_India_Highlight]` after `<object-graph>`) |
| `<table/view>` element ordering (28 worksheets) | ✅ PASS | `0` violations (previously 13 `<computed-sort>` elements) |
| Unsupported `<computed-sort>` absent | ✅ PASS | `0` occurrences workbook-wide |
| Removed `[Calc_India_Highlight]` absent | ✅ PASS | `0` references workbook-wide |
| `<pane>` child order vs V5 (28 worksheets) | ✅ PASS | `28/28` exact match (`WS_03_Top_Spenders` = `['view', 'mark', 'encodings', 'style']`) |
| `<dashboard>` child order vs V5 (12 dashboards) | ✅ PASS | `12/12` match Tableau-saved V5 (`<simple-id>` allowed by `<WindowsPersistSimpleIdentifiers />`) |
| `<window>` child tags vs V5 (40 windows) | ✅ PASS | `40/40` exact match (`28` worksheet + `12` dashboard) |
| `<document-format-change-manifest>` preserved | ✅ PASS | Byte-for-byte identical to Tableau-saved V5 |
| Duplicate worksheet / dashboard / window / zone IDs | ✅ PASS | `28` unique WS, `12` unique DB, `40` unique windows, `0` duplicate zone IDs |
| Dashboard worksheet reference integrity | ✅ PASS | `0` dangling references |
| Filter references resolved in `<datasource-dependencies>` | ✅ PASS | `100%` resolved across all 28 worksheets |
| Negative regression check (`test_32`) | ✅ PASS | Validator correctly catches `1` `<column>` violation + `13` `<computed-sort>` elements in `backups/v6_pre_hotfix/AEGIS_360_V6_ENTERPRISE.twb` |
| XML namespace prefix check | ✅ PASS | Clean `xmlns:user` on root; `0` mangled `ns0:` prefixes |
| TWBX ZIP & Hyper integrity | ✅ PASS | `20` ZIP entries; `19/19` `.hyper` SHA-256 identical to V5 |
| `<slices>` completeness check | ⚠️ 1 WARN | See Section 3 below |

---

## 3. Non-Blocking Structural Note (`1` Warning)

- **`WS_06_Budget_Fiscal_Scatter`**: The quantitative range filter on `[federated.aegis_country_year_master].[none:fiscal_balance_pct_gdp:qk]` (`[-30, 30]`) is present inside `<table/view>` and its dependency exists, but it is **not** listed inside `<slices>`. In Tableau's authentic `Superstore.twbx`, `13/13` quantitative filters are listed in `<slices>`. Because this hotfix enforces strictly minimal scope, `<slices>` was left untouched; verify visually after opening `V6_HOTFIX` that the Somalia raw WB/IMF GFS HIPC outlier (`+4,131.74%`) is filtered out (or drag `fiscal_balance_pct_gdp` range `-30` to `30` onto Filters natively in Tableau Desktop).

---

## 4. Defect Caught *Before* Delivery During Structural Audit

The initial draft of `src/aegis/hotfix_v6.py` called `pane3.append(restored_enc)` when restoring `WS_03_Top_Spenders`'s V5 `<encodings>`, placing `<encodings>` *after* `<style>` (`['view', 'mark', 'style', 'encodings']`). The structural validator caught this immediately against V5 (`['view', 'mark', 'encodings', 'style']`), and `hotfix_v6.py` was patched to insert at the original index before re-running.

---

## 5. Automated Verification Summary

- `python -m pytest -v tests/test_aegis_pipeline.py`: **32 passed in 4.99s** (exit code `0`)
- `python scripts/audit_sql_65.py`: **65/65 PASSED, 0 FAILED** (exit code `0`)
- **Note**: Full XSD validation is unavailable because Tableau Desktop 2026.2 does not ship standalone `.xsd`/`.dtd` files locally.

# V3_REGRESSION_TEST_REPORT.md — Automated Test & SQL Verification

**Executed**: 2026-12-23  
**Pytest Command**: `python -m pytest tests/test_aegis_pipeline.py -v`  
**Result**: **`26 / 26 PASSED in 2.15s`**

## Validation Layers (Clearly Distinguished)
1. **Data / Warehouse / Model / Reconciliation Tests (`test_01`–`test_13`, `test_17`–`test_20`)**: **PASS**
2. **XML Well-Formedness & TWBX Packaging (`test_14`, `test_16`, `test_26`)**: **PASS**
3. **V3 Schema Regression Guards (`test_21`–`test_24`)**:
   - `test_21_v3_no_invalid_map_mark_type` — **PASS**
   - `test_22_v3_no_invalid_detail_encoding` — **PASS**
   - `test_23_v3_no_invalid_dash_style_rule` — **PASS**
   - `test_24_v3_no_fabricated_navigation_buttons` — **PASS**
4. **Authentic Reference Vocabulary Validation (`test_25`)**: **PASS** (checked live against `Superstore.twbx` & `World Indicators.twbx`)
5. **SQL Audit (`scripts/audit_sql_65.py`)**: **`65 / 65 PASSED, 0 FAILED`**
6. **Actual Tableau Desktop 2026.2 GUI Acceptance Test**: **⏳ PENDING USER CONFIRMATION** *(these automated tests do NOT prove live GUI rendering)*.
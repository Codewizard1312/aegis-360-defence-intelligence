# ROOT_CAUSE_ANALYSIS_V4.md — Exact Diagnosis & Generator Fix

## Confirmed Root Cause of Error `0x2805CF18`
- **Condition**: `m_windowDoc->HasVisualDoc(doc->GetLocator()) == false`
- **Location**: `DashboardController_VisualControllers.cpp:357`
- **Mechanism**: When Tableau Desktop builds a dashboard widget (`CreateDashboardWidget -> InitZoneControllersFromZones -> CreateIVisualController`), every worksheet placed inside a dashboard's `<zones>` **must already exist as a `<window class="worksheet">` entry inside `<windows>`** so `m_windowDoc` holds its visual document locator.
- **Comparison Against Authentic Tableau Desktop 2026.2 Samples**:
  | Workbook | Worksheets | `<window class='worksheet'>` | Dashboard WS Missing from `<windows>` |
  |---|---:|---:|---:|
  | `World Indicators.twb` | 11 | 11 | **0 (`[]`)** |
  | `Superstore.twb` | 21 | 21 | **0 (`[]`)** |
  | `AEGIS_360_V3_SAFE.twb` | 28 | **0** | **28 (ALL!)** |
  | **`AEGIS_360_V4_RECOVERY.twb`** | **28** | **28 (`hidden="true"`)** | **0 (`[]`)** |

## Exact Fix Applied in `src/aegis/build_tableau_workbook.py`
1. Added `<window class="worksheet" hidden="true" name="<ws_name>">` for **all 28 worksheets** (mirroring `World Indicators.twb` → `Biz Tax rate` and `Superstore.twb` → `CommissionProjection`) with authentic minimal `<cards>` (`left`/`top` strips), `<viewpoint/>`, and deterministic `<simple-id uuid="{...}"/>`. Using `hidden="true"` keeps the bottom tab strip clean (displaying only the 12 dashboards).
2. Populated `<viewpoints><viewpoint name="..."><zoom type="entire-view"/></viewpoint></viewpoints>` inside all 12 `<window class="dashboard">` elements.
3. Added deterministic `<simple-id uuid="{...}"/>` to every `<dashboard>` and `<window>`.
4. Added permanent regression guard **`test_27_v4_all_dashboard_worksheets_have_window_entries`** to `tests/test_aegis_pipeline.py`.
5. **Did NOT overwrite V3 SAFE or V2 backups** — emitted **`tableau/AEGIS_360_V4_RECOVERY.twbx`** (`2,675,529 bytes`, 20 entries).
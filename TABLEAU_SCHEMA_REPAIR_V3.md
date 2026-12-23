# TABLEAU_SCHEMA_REPAIR_V3.md — Root-Cause Repair of All 136 Tableau Desktop 2026.2 Errors

**Pre-Repair Git Commit**: `ecd67f3` (`backups/v2_pre_schema_repair/`)  
**Target Workbook Release Candidate**: **`tableau/AEGIS_360_V3_SAFE.twbx`** (`2,672,993 bytes`, 20 entries)  
**Companion Standalone XML**: `tableau/AEGIS_360_V3_SAFE.twb` (`362,545 bytes`)  
**Authentic References Used**: Installed Tableau Desktop 2026.2 sample workbooks (`Superstore.twbx` & `World Indicators.twbx` in `C:\Program Files\Tableau\Tableau 2026.2\help\Workbooks\en_US\`). *No standalone `.xsd`/`.dtd`/`.rng` files ship inside the Tableau 2026.2 installation directory.*

---

## Original 136 Errors — Breakdown & Exact Root-Cause Fixes

| Category | Error Count | Exact V2 Defect (Line / Evidence) | Root Cause | Exact V3 Generator Fix (`src/aegis/build_tableau_workbook.py`) |
|---|---:|---|---|---|
| **A: Invalid Map Enum** | **1** | Line `4827`: `<mark class="Map"/>` | `'Map'` is not in Tableau's mark class enum (`Area, Automatic, Bar, Circle, Line, Multipolygon, Square`) | Changed to `<mark class="Multipolygon"/>` mirroring `Superstore.twb` (`Sale Map`); added `[Latitude (generated)]` rows, `[Longitude (generated)]` cols, `<lod>` on `country_name`, `<geometry column="[...].[Geometry (generated)]"/>`, and root `<mapsources><mapsource name="Tableau"/></mapsources>`. |
| **B: Invalid Detail Encoding** | **15** | 5 lines × 3 errors each: `4883` (`WS_02_Global_Trend`), `5207` (`WS_08_India_Prod_Exports`), `5315` (`WS_10_Inflation_Gap`), `5369` (`WS_11_GPR_Timeline`), `6233` (`WS_27_India_Cap_Vs_Exports`) | `<detail>` element does not exist in Tableau's `<encodings>` content model | Replaced all `<detail column="..."/>` with authentic **`<lod column="..."/>`** (used 31× in `Superstore.twb`, 20× in `World Indicators.twb`). Fixed measure aggregation guard so `_pct`/`_mean`/`_index`/`ratio` fields aggregate via `AVG`, not `SUM`. |
| **C: Invalid Dash Enum** | **12** | 12 dashboards: `<style-rule element="dash">` | `'dash'` is not in Tableau's `<style-rule>` element enum (authentic dashboard container element is `dash-container`) | Removed all 12 invalid `<style-rule element="dash">` blocks; applied empty `<style/>` matching `World Indicators.twb` and placed Midnight Navy `#0b1220` cleanly on the root `<zone>`'s `<zone-style><format attr="background-color" value="#0b1220"/></zone-style>`. |
| **D: Invalid Nav Buttons** | **108** | 36 buttons × 3 errors each: `<zone type-v2="dashboard-object"><button action="..."><button-visual-state>...` | Fabricated `<button>` / `<button-visual-state>` / `dashboard-object` XML not present in Tableau samples | Removed all 36 fabricated navigation button zones cleanly; restored full-width (`w="98000"`) dashboard header banner; registered all **12 dashboards in `<windows>`** for immediate native Tableau dashboard tab navigation. |
| **Total Reported** | **136** | Exact `1 + 15 + 12 + 108 = 136` match | — | **136 / 136 eliminated inside generator (not manual patch).** |

---

## Additional Hidden Schema Mismatches Prevented Proactively
Comparing V2 against the union vocabulary of `Superstore.twb` ∪ `World Indicators.twb` also caught and fixed:
1. **`size/@sizing-mode='fixed'` & `size/@maxwidth`** → Changed to verified `minheight="900" minwidth="1600" sizing-mode="range"`.
2. **`column/@param-domain-type='any'`** (on `Param_Country_A` / `Param_Country_B`) → Changed to verified `param-domain-type="list"` with 22 focus economies dropdown.
3. **`<action><command>` missing `target` param** → Added explicit `<param name="target" value="<dashboard name>"/>` matching `Superstore.twb`.
4. **Unverified `('worksheet', 'color')` style-rule pair** → Removed (retained verified `table/background-color` and `label/color`).
5. **Unverified `[Country].[Name]` / `[Country].[ISO3166_3]` semantic roles** → Switched `country_name` to verified `[Country].[ISO3166_2]` matching both Tableau samples; omitted unverified `ISO3166_3` attribute on `country_iso3`.

## Why `AEGIS_360_V3_FULL.twbx` Was Intentionally NOT Generated
Per strict compatibility rules, `AEGIS_360_V3_FULL.twbx` must only be generated if authentic Tableau-saved navigation XML references exist. Because neither `Superstore.twbx` nor `World Indicators.twbx` contains native navigation button objects, **no fabricated `V3_FULL.twbx` was emitted**.
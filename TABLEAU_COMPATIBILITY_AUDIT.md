# TABLEAU_COMPATIBILITY_AUDIT.md — Full XML Vocabulary & Structural Audit (V3 SAFE)

| Audit Check | V2 Result | V3 SAFE Result | Reference Basis |
|---|---|---|---|
| XML Well-Formedness | PASS | PASS | `xml.etree.ElementTree` |
| Unknown XML Tags (vs Tableau 2026.2 samples) | **3 (`button`, `button-visual-state`, `detail`)** | **0 (`[]`)** | `Superstore.twb` ∪ `World Indicators.twb` |
| Unknown `mark/@class` | **1 (`Map`)** | **0 (`Multipolygon`)** | `Superstore.twb` (`Sale Map`) |
| Unknown `encodings/*` | **1 (`detail`)** | **0 (`lod`, `color`, `geometry`)** | Both samples |
| Unknown `style-rule/@element` | **1 (`dash`)** | **0 (`[]`)** | Both samples |
| Unknown `style-rule` `(element, attr)` pairs | **1 (`worksheet/color`)** | **0 (`[]`)** | Both samples |
| Unknown `zone/@type-v2` | **1 (`dashboard-object`)** | **0 (`[]`)** | Both samples |
| Unknown `size/@sizing-mode` / attrs | **`fixed`, `maxwidth`** | **0 (`range`, `minwidth`, `minheight`)** | `World Indicators.twb` |
| Unknown `param-domain-type` | **`any`** | **0 (`range`, `list`)** | Both samples |
| Unknown `semantic-role` | **`[Country].[Name]`, `[Country].[ISO3166_3]`** | **0 (`[Country].[ISO3166_2]`)** | Both samples |
| Absolute Windows paths in TWB | `0` | `0` | Regex scan |
| Unused datasources | `0` | `0` (all 19 Hyper extracts bound to 28 WS) | Automated check |
| Duplicate worksheet names | `0` | `0` | Automated check |
| Duplicate zone IDs per dashboard | `0` | `0` | Automated check |
| TWBX ZIP entries / Hyper extracts | `20 / 19` | `20 / 19` (`missing = []`) | `zipfile` check |
| Action `target` param present | Missing | **5 / 5 valid** | Automated check |
| **Actual Tableau Desktop 2026.2 GUI Open** | **FAIL (136 errors)** | **PENDING USER CHECKPOINT** | Requires interactive desktop open |

## Known Remaining Schema Note
- **`('connection', 'relation')`**: Authentic Tableau samples wrap `<relation>` with `<_.fcp.ObjectModelEncapsulateLegacy...relation>` manifest tags, whereas V3 uses plain `<relation>` inside `<connection class="federated">`. Zero of the 136 V2 Tableau errors flagged `<relation>`. If Tableau Desktop 2026.2 reports anything on `<relation>` or `[Geometry (generated)]` when opening `AEGIS_360_V3_SAFE.twbx`, share the exact error line and we will fix it in minutes.
- **No XSD File Locally**: Validation used Tableau 2026.2's genuine installed sample workbooks — not an official XSD.
# AEGIS 360 — Persistent Repair Playbook

1. **Always check `automation/repair_memory.json` before modifying any workbook XML.**
2. **Never test XML well-formedness alone** — validate ordered content models (`<datasource>`, `<table/view>`, `<pane>`, `<dashboard>`, `<window>`) AND launch actual Tableau Desktop `2026.2` while tailing `Documents\My Tableau Repository\Logs\log.txt`.
3. **Manifest gating rule**:
   - `<simple-id>` requires `<WindowsPersistSimpleIdentifiers />`.
   - `<computed-sort>` requires `<SortTagCleanup />`.
   - Never add manifest flags speculatively; only use tags already enabled by Tableau Desktop's own save (`AEGIS_360_FINAL.twbx` natively has both).
4. **Never append `<column>` at the end of `<datasource>`** — create calculated fields natively in Tableau Desktop or preserve exact column-block ordering before `<layout>`/`<style>`/`<semantic-values>`/`<object-graph>`.
5. **Always preserve `<pane>` child order**: `['view', 'mark', 'encodings', 'style']`.
6. **Never overwrite the confirmed working V5 master** (`tableau/AEGIS_360_V5_HOTFIX.twbx`) or `backups/pre_final_repair_20261227/`.
7. **Always verify full-world EPSG:3857 map bounds** (`lon -175..+175 deg`, `lat -56..+76 deg`) so USA/Alaska/Americas are never cropped.
8. **Three-failure circuit breaker**: if 3 consecutive automated repairs fail, stop repeating the patch, capture logs/screenshot, and switch to an authentic native Tableau-saved structure or smaller incremental change.

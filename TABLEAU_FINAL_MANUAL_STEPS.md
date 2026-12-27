# AEGIS 360 — Remaining Unavoidable Manual Steps (Only 2)

Everything that could be automated safely has been executed. Only **two** actions require your direct Windows/account interaction:

## 1. Allow Tableau / Hyper Through Windows Defender Controlled Folder Access (1 min)
During automated launch, Tableau Desktop `2026.2` opened `tableau\AEGIS_360_FINAL_POLISHED.twbx` with **0 XML parser errors**, but Defender Controlled Folder Access (`Event ID 1123`) blocked `hyperd.exe` from rotating `Documents\My Tableau Repository\Logs\hyperd.log` (`Error Code: AC0843EA`).
1. Open **Windows Security → Virus & threat protection → Ransomware protection → Manage ransomware protection → Allow an app through Controlled folder access**.
2. Add:
   - `C:\Program Files\Tableau\Tableau 2026.2\bin\tableau.exe`
   - `C:\Program Files\Tableau\Tableau 2026.2\bin\hyper\hyperd.exe`
3. Open `tableau\AEGIS_360_FINAL_POLISHED.twbx` in Tableau Desktop `2026.2`.
4. Visually inspect all 12 dashboards (confirm `WS_01_Global_Map` shows the full world incl. USA, `WS_03_Top_Spenders` shows Amber India & Cyan others sorted descending, all 12 ranking sheets sorted descending, `WS_06` excludes Somalia `+4,131%` raw outlier, and DB 12 is `1280×720`), then **File → Save**.
5. Optional: export real Tableau screenshots (**Dashboard → Export Image…**) to replace the companion gallery if desired.

## 2. Publish to Tableau Public (2 min, Requires Account Sign-In)
1. In Tableau Desktop `2026.2`, click **Server → Tableau Public → Save to Tableau Public…**.
2. Sign in to your Tableau Public account.
3. Title: **`AEGIS 360 — Defence & Strategic Economic Intelligence`**.
4. Copy the published URL and share/paste it into `docs/index.html` and `README.md` (note: workbook is a static 1990–2025 public-data snapshot — not a live auto-refresh connection).

# DEPLOYMENT_GUIDE.md — Zero-Cost Deployment (GitHub + GitHub Pages + Tableau Public)

Total recurring cost: **$0 / month**.

---

## 1. Publish to Tableau Public (Free)
1. Open **`tableau/AEGIS_360.twbx`** in **Tableau Desktop 2026.2** (or **Tableau Public Desktop**).
2. Confirm all data shown is public (YES — zero sensitive or private data is included).
3. Click **Server → Tableau Public → Save to Tableau Public…**
   - Sign in to your free Tableau Public account.
   - Workbook Title: `AEGIS 360 — Global Defence, Geopolitical Risk & Strategic Economic Intelligence`
   - Click **Save**.
4. On the Tableau Public web page that opens:
   - Click **Share** → copy the **Link** and the **Embed Code**.
   - Enable **"Allow workbook download"** (optional, great for recruiters).
5. Paste your live Tableau Public URL into `README.md` (under *Live Tableau Public Link*) and paste the embed snippet into `docs/index.html` replacing the placeholder box.

## 2. Create GitHub Repository & Push (`aegis-360-defence-intelligence`)
Run these commands inside the `AEGIS 360` folder:

```powershell
# 1. Initialize git repository
git init -b main

# 2. Check status (confirm .gitignore excludes large raw xls/xlsx, .duckdb, .hyper)
git status

# 3. Stage & commit
git add .
git commit -m "feat: initial AEGIS 360 strategic economic intelligence platform"

# 4. Create empty repo on GitHub named 'aegis-360-defence-intelligence' (no README/license)
#    Then connect & push:
git remote add origin https://github.com/<YOUR-USERNAME>/aegis-360-defence-intelligence.git
git push -u origin main
```

> **Optional**: Add `tableau/AEGIS_360.twbx` (~2.6 MB, well below GitHub's 100 MB limit!) — note `.gitignore` ignores loose `tableau/extracts/*.hyper` while keeping `AEGIS_360.twbx` and `AEGIS_360.twb` ready to download!

## 3. Enable GitHub Pages (Free Hosting for `docs/index.html`)
1. Open your GitHub repository → **Settings → Pages**.
2. Under **Build and deployment**:
   - Source: **Deploy from a branch**
   - Branch: **`main`** / Folder: **`/docs`**
   - Click **Save**.
3. Wait 1–2 minutes and verify your live URL:
   `https://<YOUR-USERNAME>.github.io/aegis-360-defence-intelligence/`
4. Check that all 6 screenshots render cleanly (if GitHub Pages serves from `/docs`, copy `screenshots/` into `docs/screenshots/` or update `<img src="../screenshots/...">` to raw GitHub URLs — note: raw URLs or copying `screenshots/` into `docs/screenshots/` ensures 100% reliable image loading on Pages!).
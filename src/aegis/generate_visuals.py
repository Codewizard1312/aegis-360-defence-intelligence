"""Generate 6 high-resolution (1600x900) Midnight Navy analytical preview visuals from DuckDB.

Note: These are real-data Python analytical renders saved to `screenshots/` as companion
visuals for README & GitHub Pages until live Tableau Desktop screenshots are exported.
"""

from __future__ import annotations

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import DUCKDB_PATH, MODEL_OUTPUTS_DIR, SCREENSHOTS_DIR, ensure_dirs

BG = "#0B1220"
PANEL = "#162032"
GRID = "#26354D"
TXT = "#F1F5F9"
MUTED = "#94A3B8"
CYAN = "#22D3EE"
BLUE = "#38BDF8"
AMBER = "#F59E0B"
RED = "#EF4444"
EMERALD = "#10B981"
PURPLE = "#A78BFA"


def _style_ax(ax, title: str, subtitle: str = "") -> None:
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=9.5)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(color=GRID, linestyle="--", linewidth=0.6, alpha=0.7)
    ax.set_axisbelow(True)
    ax.set_title(title, color=TXT, fontsize=12.5, fontweight="bold", loc="left", pad=10)
    if subtitle:
        ax.text(0, 1.01, subtitle, transform=ax.transAxes, color=MUTED, fontsize=8.5)


def _brand_fig(fig, title: str, subtitle: str) -> None:
    fig.patch.set_facecolor(BG)
    fig.text(0.03, 0.945, f"AEGIS 360  |  {title}", color=CYAN, fontsize=17, fontweight="bold")
    fig.text(0.03, 0.912, subtitle, color=MUTED, fontsize=10)
    fig.text(
        0.03, 0.02,
        "Data: SIPRI via WB WDI (1990–2025), WB WGI, Caldara-Iacoviello GPR, USGS MCS 2026, India MoD/PIB  •  Python Analytical Companion Render (Interactive Workbook: tableau/AEGIS_360.twbx)",
        color=MUTED, fontsize=8,
    )


def build_all_visuals() -> None:
    ensure_dirs()
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)

    # 1. Global Strategic Command Centre
    fig = plt.figure(figsize=(16, 9), dpi=100)
    _brand_fig(fig, "01 Global Strategic Command Centre", "35-year global defence expenditure trajectory, 2025 top spenders & regional shift")
    gs = fig.add_gridspec(2, 2, left=0.05, right=0.97, top=0.86, bottom=0.08, hspace=0.35, wspace=0.22)

    g = con.execute("SELECT * FROM vw_global_annual_summary ORDER BY year").fetchdf()
    ax1 = fig.add_subplot(gs[0, 0])
    _style_ax(ax1, "Global Military Expenditure: Nominal vs Real (2015 USD)")
    ax1.plot(g["year"], g["global_milex_current_bn"], color=CYAN, lw=2.6, label="Nominal USD Bn")
    ax1.plot(g["year"], g["global_milex_const2015_bn"], color=AMBER, lw=2.2, ls="--", label="Real 2015 USD Bn (US-CPI deflated)")
    ax1.fill_between(g["year"], g["global_milex_const2015_bn"], alpha=0.12, color=AMBER)
    ax1.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.5)
    ax1.set_ylabel("USD Billions", color=MUTED, fontsize=9)

    top = con.execute("SELECT country_name, milex_current_usd_bn, milex_pct_gdp FROM vw_country_year_master WHERE year=2025 AND milex_current_usd IS NOT NULL ORDER BY milex_current_usd DESC LIMIT 10").fetchdf().iloc[::-1]
    ax2 = fig.add_subplot(gs[0, 1])
    _style_ax(ax2, "Top 10 Economies by Defence Expenditure (2025, USD Bn)")
    bars = ax2.barh(top["country_name"], top["milex_current_usd_bn"], color=CYAN, alpha=0.9)
    for b, pct in zip(bars, top["milex_pct_gdp"]):
        ax2.text(b.get_width() + 10, b.get_y() + b.get_height()/2, f"${b.get_width():.0f}B ({pct:.1f}% GDP)", va="center", color=TXT, fontsize=8.2)
    ax2.set_xlim(0, top["milex_current_usd_bn"].max() * 1.32)

    reg = con.execute("SELECT year, region_name, regional_milex_current_bn FROM vw_regional_annual_summary WHERE year BETWEEN 1995 AND 2025").fetchdf()
    piv = reg.pivot_table(index="year", columns="region_name", values="regional_milex_current_bn", aggfunc="sum").fillna(0)
    ax3 = fig.add_subplot(gs[1, 0])
    _style_ax(ax3, "Regional Defence Expenditure Composition (1995–2025)")
    cols_pal = [CYAN, BLUE, AMBER, EMERALD, PURPLE, RED, "#64748B"]
    ax3.stackplot(piv.index, [piv[c] for c in piv.columns], labels=list(piv.columns), colors=cols_pal[:len(piv.columns)], alpha=0.85)
    ax3.legend(loc="upper left", ncol=2, facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=7.5)
    ax3.set_ylabel("USD Billions", color=MUTED, fontsize=9)

    ax4 = fig.add_subplot(gs[1, 1])
    _style_ax(ax4, "Strategic Bloc Spending Trajectory (NATO vs BRICS+ vs G7)")
    ax4.plot(g["year"], g["nato_milex_bn"], color=BLUE, lw=2.3, label="NATO Allies")
    ax4.plot(g["year"], g["g7_milex_bn"], color=CYAN, lw=1.9, ls="--", label="G7")
    ax4.plot(g["year"], g["brics_milex_bn"], color=AMBER, lw=2.3, label="BRICS+ (2025 group)")
    ax4.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.5)
    ax4.set_ylabel("USD Billions", color=MUTED, fontsize=9)

    fig.savefig(SCREENSHOTS_DIR / "01_global_strategic_command.png", dpi=110)
    plt.close(fig)

    # 2. Indian Defence Intelligence
    fig = plt.figure(figsize=(16, 9), dpi=100)
    _brand_fig(fig, "02 Indian Defence Intelligence", "Union Budget BE allocations (FY14–27), domestic production & exports vs FY2028–29 policy targets")
    gs = fig.add_gridspec(2, 2, left=0.055, right=0.97, top=0.86, bottom=0.08, hspace=0.35, wspace=0.22)

    ib = con.execute("SELECT * FROM fact_india_budget ORDER BY calendar_year").fetchdf()
    ax1 = fig.add_subplot(gs[0, 0])
    _style_ax(ax1, "India Union Budget Defence Allocation (BE, ₹ Lakh Crore)")
    ax1.bar(ib["fiscal_year"], ib["total_defence_inr_cr"] / 1e5, color=CYAN, alpha=0.88, label="Total Defence BE")
    ax1.bar(ib["fiscal_year"], ib["capital_outlay_inr_cr"] / 1e5, color=EMERALD, alpha=0.95, label="Capital Outlay")
    ax1.tick_params(axis="x", rotation=40)
    ax1.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.5)
    ax1.set_ylabel("₹ Lakh Crore", color=MUTED, fontsize=9)

    ip = con.execute("SELECT * FROM fact_india_production WHERE data_status != 'policy_target' ORDER BY calendar_year").fetchdf()
    ax2 = fig.add_subplot(gs[0, 1])
    _style_ax(ax2, "India Defence Exports & Production (₹ Crore, Observed)")
    ip_p = ip.dropna(subset=["production_total_inr_cr"])
    ax2.bar(ip_p["fiscal_year"], ip_p["production_total_inr_cr"], color=BLUE, alpha=0.75, label="Total Production")
    ax2.plot(ip_p["fiscal_year"], ip_p["exports_inr_cr"], color=AMBER, marker="o", lw=2.5, label="Defence Exports")
    ax2.tick_params(axis="x", rotation=30)
    ax2.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.5)
    ax2.set_ylabel("₹ Crore", color=MUTED, fontsize=9)

    peers = con.execute("SELECT year, country_iso3, milex_current_usd_bn FROM vw_country_year_master WHERE country_iso3 IN ('IND','CHN','PAK','JPN','KOR') AND year BETWEEN 2005 AND 2025").fetchdf()
    ax3 = fig.add_subplot(gs[1, 0])
    _style_ax(ax3, "Indo-Pacific Peer Spending Comparison (2005–2025, USD Bn)")
    pmap = {"CHN": RED, "IND": CYAN, "JPN": BLUE, "KOR": EMERALD, "PAK": AMBER}
    for iso, col in pmap.items():
        s = peers[peers["country_iso3"] == iso].sort_values("year")
        ax3.plot(s["year"], s["milex_current_usd_bn"], label=iso, color=col, lw=2.4 if iso == "IND" else 1.8)
    ax3.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.5, ncol=3)
    ax3.set_ylabel("USD Billions", color=MUTED, fontsize=9)

    tiv_ind = con.execute("SELECT year, arms_imports_tiv_m, arms_exports_tiv_m FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND country_iso3='IND' AND year BETWEEN 2005 AND 2025 ORDER BY year").fetchdf()
    ax4 = fig.add_subplot(gs[1, 1])
    _style_ax(ax4, "India Arms Transfers Volume (SIPRI TIV, Constant 1990 USD M)")
    ax4.bar(tiv_ind["year"] - 0.2, tiv_ind["arms_imports_tiv_m"], width=0.4, color=RED, alpha=0.85, label="Imports TIV")
    ax4.bar(tiv_ind["year"] + 0.2, tiv_ind["arms_exports_tiv_m"], width=0.4, color=EMERALD, alpha=0.9, label="Exports TIV")
    ax4.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.5)
    ax4.set_ylabel("TIV (M USD, 1990 prices)", color=MUTED, fontsize=9)

    fig.savefig(SCREENSHOTS_DIR / "02_india_defence_intelligence.png", dpi=110)
    plt.close(fig)

    # 3. Geopolitical Risk, Industry & Trade
    fig = plt.figure(figsize=(16, 9), dpi=100)
    _brand_fig(fig, "03 Geopolitical Risk, Industry & Arms Trade", "Caldara-Iacoviello GPR index, SIPRI Top 100 aggregate revenues & TIV trade concentration")
    gs = fig.add_gridspec(2, 2, left=0.055, right=0.97, top=0.86, bottom=0.08, hspace=0.35, wspace=0.24)

    gpr = con.execute("SELECT year, gpr_index_mean, gpr_threats_mean, gpr_acts_mean FROM fact_geopolitical_risk WHERE country_iso3='WLD' ORDER BY year").fetchdf()
    ax1 = fig.add_subplot(gs[0, 0])
    _style_ax(ax1, "Global Geopolitical Risk Index (1990–Present)")
    ax1.plot(gpr["year"], gpr["gpr_index_mean"], color=RED, lw=2.3, label="GPR Headline")
    ax1.plot(gpr["year"], gpr["gpr_threats_mean"], color=AMBER, lw=1.6, ls="--", label="Threats (GPRT)")
    ax1.plot(gpr["year"], gpr["gpr_acts_mean"], color=CYAN, lw=1.6, ls=":", label="Acts (GPRA)")
    ax1.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.2)

    ind_agg = con.execute("SELECT year, arms_revenue_usd_bn, real_yoy_growth_pct FROM fact_industry_revenue WHERE is_aggregate=TRUE ORDER BY year").fetchdf()
    ax2 = fig.add_subplot(gs[0, 1])
    _style_ax(ax2, "SIPRI Top 100 Aggregate Arms Revenues (USD Bn)")
    bs = ax2.bar(ind_agg["year"].astype(str), ind_agg["arms_revenue_usd_bn"], color=BLUE, alpha=0.9)
    for b, gval in zip(bs, ind_agg["real_yoy_growth_pct"]):
        lbl = f"${b.get_height():.0f}B" + (f"\n({gval:+.1f}%)" if pd.notna(gval) else "")
        ax2.text(b.get_x() + b.get_width()/2, b.get_height() + 12, lbl, ha="center", va="bottom", color=TXT, fontsize=8)
    ax2.set_ylim(0, ind_agg["arms_revenue_usd_bn"].max() * 1.22)

    ex = con.execute("SELECT country_name, SUM(arms_exports_tiv_m) AS tiv FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2015 AND 2025 GROUP BY 1 ORDER BY tiv DESC LIMIT 8").fetchdf().iloc[::-1]
    ax3 = fig.add_subplot(gs[1, 0])
    _style_ax(ax3, "Top 8 Arms Exporters (Cumulative 2015–2025, SIPRI TIV M)")
    ax3.barh(ex["country_name"], ex["tiv"], color=EMERALD, alpha=0.9)

    im = con.execute("SELECT country_name, SUM(arms_imports_tiv_m) AS tiv FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2015 AND 2025 GROUP BY 1 ORDER BY tiv DESC LIMIT 8").fetchdf().iloc[::-1]
    ax4 = fig.add_subplot(gs[1, 1])
    _style_ax(ax4, "Top 8 Arms Importers (Cumulative 2015–2025, SIPRI TIV M)")
    ax4.barh(im["country_name"], im["tiv"], color=AMBER, alpha=0.9)

    fig.savefig(SCREENSHOTS_DIR / "03_gpr_industry_trade.png", dpi=110)
    plt.close(fig)

    # 4. Strategic Critical Minerals (USGS MCS 2026)
    fig = plt.figure(figsize=(16, 9), dpi=100)
    _brand_fig(fig, "04 Strategic Resource & Critical Minerals Intelligence", "USGS Mineral Commodity Summaries 2026: U.S. net import reliance & supplier concentration")
    gs = fig.add_gridspec(1, 2, left=0.14, right=0.96, top=0.86, bottom=0.09, wspace=0.35)

    nir = con.execute("SELECT commodity, net_import_reliance_pct FROM vw_critical_minerals_summary WHERE record_type='us_net_import_reliance_pct' AND is_strategic_mineral=TRUE AND net_import_reliance_pct IS NOT NULL ORDER BY net_import_reliance_pct DESC LIMIT 18").fetchdf().iloc[::-1]
    ax1 = fig.add_subplot(gs[0, 0])
    _style_ax(ax1, "Top Strategic Minerals by U.S. Net Import Reliance (%)")
    colors_n = [RED if v >= 90 else (AMBER if v >= 50 else CYAN) for v in nir["net_import_reliance_pct"]]
    ax1.barh(nir["commodity"], nir["net_import_reliance_pct"], color=colors_n, alpha=0.92)
    ax1.set_xlim(0, 110)
    ax1.set_xlabel("Net Import Reliance (%)", color=MUTED, fontsize=9)

    sup = con.execute("SELECT country_name, COUNT(DISTINCT commodity) AS n_min, AVG(value_numeric) AS avg_shr FROM vw_critical_minerals_summary WHERE record_type='us_import_source_share_pct' AND is_strategic_mineral=TRUE GROUP BY country_name ORDER BY n_min DESC, avg_shr DESC LIMIT 12").fetchdf().iloc[::-1]
    ax2 = fig.add_subplot(gs[0, 1])
    _style_ax(ax2, "Leading Foreign Suppliers Across Strategic Minerals (USGS 2021–24)")
    bs = ax2.barh(sup["country_name"], sup["n_min"], color=BLUE, alpha=0.9)
    for b, avg_s in zip(bs, sup["avg_shr"]):
        ax2.text(b.get_width() + 0.2, b.get_y() + b.get_height()/2, f"{int(b.get_width())} minerals (avg {avg_s:.0f}%)", va="center", color=TXT, fontsize=8.3)
    ax2.set_xlim(0, sup["n_min"].max() * 1.4)
    ax2.set_xlabel("Count of Critical Minerals Supplied", color=MUTED, fontsize=9)

    fig.savefig(SCREENSHOTS_DIR / "04_critical_minerals_usgs2026.png", dpi=110)
    plt.close(fig)

    # 5. Predictive Forecasting & Clustering
    fig = plt.figure(figsize=(16, 9), dpi=100)
    _brand_fig(fig, "05 Forecasting (2026–2030) & Economic Profile Clustering", "Chronological backtest confidence bands (constant 2015 USD Bn) & K-Means (K=5, ARI=0.83)")
    gs = fig.add_gridspec(1, 2, left=0.06, right=0.97, top=0.86, bottom=0.09, wspace=0.22)

    wf = con.execute("SELECT * FROM vw_forecast_timeline WHERE entity_id='WLD' AND is_selected_model=TRUE ORDER BY year").fetchdf()
    obs = wf[wf["series_type"] == "Observed"]
    fc = wf[wf["series_type"] == "Forecast"]
    ax1 = fig.add_subplot(gs[0, 0])
    _style_ax(ax1, "Global Real Defence Spending Forecast (80% & 95% PI)")
    ax1.plot(obs["year"], obs["value_bn"], color=CYAN, lw=2.5, label="Observed (1990–2025)")
    ax1.plot(fc["year"], fc["value_bn"], color=AMBER, lw=2.5, ls="--", marker="o", label=f"Selected: {fc['model_name'].iloc[0]}")
    ax1.fill_between(fc["year"], fc["lower_95"], fc["upper_95"], color=AMBER, alpha=0.16, label="95% Interval")
    ax1.fill_between(fc["year"], fc["lower_80"], fc["upper_80"], color=AMBER, alpha=0.28, label="80% Interval")
    ax1.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8.3, loc="upper left")
    ax1.set_ylabel("Constant 2015 USD Billions", color=MUTED, fontsize=9)

    cl = pd.read_csv(MODEL_OUTPUTS_DIR / "model3_country_clusters.csv")
    ax2 = fig.add_subplot(gs[0, 1])
    _style_ax(ax2, "Country Economic Profile Clusters (2021–2025 Avg)")
    cpal = [CYAN, EMERALD, AMBER, RED, PURPLE]
    for idx, (lbl, grp) in enumerate(cl.groupby("cluster_label")):
        ax2.scatter(grp["gdp_per_capita_usd"], grp["milex_pct_gdp"], s=55, alpha=0.82, color=cpal[idx % len(cpal)], label=lbl[:28])
    ax2.set_xscale("log")
    ax2.set_xlabel("GDP Per Capita (USD, log scale)", color=MUTED, fontsize=9)
    ax2.set_ylabel("Defence Share of GDP (%)", color=MUTED, fontsize=9)
    ax2.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=7.6, loc="upper right")

    fig.savefig(SCREENSHOTS_DIR / "05_forecasting_and_clustering.png", dpi=110)
    plt.close(fig)

    # 6. Economic Stress Testing & Composite Risk
    fig = plt.figure(figsize=(16, 9), dpi=100)
    _brand_fig(fig, "06 Risk Framework & Economic Stress-Testing Simulator", "Composite economic/geopolitical risk (top 15) & hypothetical India 2030 scenario impacts")
    gs = fig.add_gridspec(1, 2, left=0.14, right=0.97, top=0.86, bottom=0.10, wspace=0.40)

    rk = pd.read_csv(MODEL_OUTPUTS_DIR / "risk_composite_scores.csv").dropna(subset=["risk_balanced"]).head(15).iloc[::-1]
    ax1 = fig.add_subplot(gs[0, 0])
    _style_ax(ax1, "Top 15 Elevated Risk Scores (Research Indicator, 0–100)")
    rcol = [RED if v >= 70 else AMBER for v in rk["risk_balanced"]]
    ax1.barh(rk["country_name"], rk["risk_balanced"], color=rcol, alpha=0.88, label="Balanced Score")
    ax1.errorbar(rk["risk_balanced"], rk["country_name"],
                 xerr=[rk["risk_balanced"] - rk["risk_score_min_scheme"], rk["risk_score_max_scheme"] - rk["risk_balanced"]],
                 fmt="none", ecolor=TXT, elinewidth=1.2, capsize=3, label="Scheme Uncertainty Range")
    ax1.set_xlim(0, 100)
    ax1.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8)

    sc_ind = con.execute("SELECT scenario_label, affordability_index, real_milex_growth_pct, est_import_cost_impact_usd/1e9 AS imp_bn FROM fact_scenarios WHERE country_iso3='IND' AND projection_step=5 ORDER BY affordability_index ASC").fetchdf()
    ax2 = fig.add_subplot(gs[0, 1])
    _style_ax(ax2, "India 2030 Hypothetical Stress Scenarios (Affordability Index)")
    scol = [RED if v < 50 else (AMBER if v < 65 else EMERALD) for v in sc_ind["affordability_index"]]
    bs = ax2.barh(sc_ind["scenario_label"], sc_ind["affordability_index"], color=scol, alpha=0.9)
    for b, rg, imv in zip(bs, sc_ind["real_milex_growth_pct"], sc_ind["imp_bn"]):
        ax2.text(b.get_width() + 1.5, b.get_y() + b.get_height()/2, f"{b.get_width():.1f} | Real {rg:+.1f}% | Imp ${imv:.1f}B", va="center", color=TXT, fontsize=8)
    ax2.axvline(65, color=CYAN, ls="--", lw=1.2, label="Baseline Ref (65)")
    ax2.set_xlim(0, 128)
    ax2.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=TXT, fontsize=8)

    fig.savefig(SCREENSHOTS_DIR / "06_risk_and_stress_testing.png", dpi=110)
    plt.close(fig)

    con.close()
    print("Generated 6 high-res analytical preview screenshots in screenshots/.")


if __name__ == "__main__":
    build_all_visuals()
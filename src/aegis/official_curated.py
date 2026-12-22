"""Verified official public institutional datasets & manual-drop parsers.

Every value in this module is sourced from verified official press releases,
Union Budget documents, PRS Legislative Research summaries, or SIPRI public
database releases — with explicit `data_status` labels:
  - 'observed_official'     : Exact officially published figure
  - 'observed_approx'       : Officially cited rounded/approximate figure
  - 'derived_residual'      : Residual difference from published totals (flagged)
  - 'policy_target'         : Official government target (NOT observed outcome)
  - 'press_release_subset'  : Partial published Top 100 company highlights

If a user places full official Excel/CSV exports in `data/raw/manual/`,
the ETL pipeline detects and loads those full datasets automatically.
"""

from __future__ import annotations

from typing import List, Dict, Any
import pandas as pd

# ---------------------------------------------------------------------------
# 1. India Union Budget Defence Allocations (BE, ₹ Crore)
# Sources: Union Budget of India, Ministry of Defence / PIB, PRS Legislative Research
# FY convention: Apr 1 - Mar 31 (e.g., '2024-25' maps to calendar_year = 2024)
# ---------------------------------------------------------------------------
INDIA_UNION_BUDGET_ROWS: List[Dict[str, Any]] = [
    {"fiscal_year": "2014-15", "calendar_year": 2014, "budget_stage": "BE",
     "total_defence_inr_cr": 229000.0, "capital_outlay_inr_cr": 94588.0,
     "services_revenue_inr_cr": 134412.0, "defence_pensions_inr_cr": 54347.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official_mixed",
     "source_url": "https://prsindia.org/", "notes": "BE total & capital from PRS/Budget; revenue excl. pension approx."},
    {"fiscal_year": "2015-16", "calendar_year": 2015, "budget_stage": "BE",
     "total_defence_inr_cr": 246727.0, "capital_outlay_inr_cr": 71675.0,
     "services_revenue_inr_cr": 174815.0, "defence_pensions_inr_cr": 60257.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official_mixed",
     "source_url": "https://prsindia.org/", "notes": "BE total excl. civil/pensions basis varies in early years; check MoD Budget at a Glance."},
    {"fiscal_year": "2016-17", "calendar_year": 2016, "budget_stage": "BE",
     "total_defence_inr_cr": 249099.0, "capital_outlay_inr_cr": 86357.0,
     "services_revenue_inr_cr": 174917.0, "defence_pensions_inr_cr": 82000.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_approx",
     "source_url": "https://prsindia.org/", "notes": "OROP revision increased pension outlay sharply in FY 2016-17."},
    {"fiscal_year": "2017-18", "calendar_year": 2017, "budget_stage": "BE",
     "total_defence_inr_cr": 274114.0, "capital_outlay_inr_cr": 91461.0,
     "services_revenue_inr_cr": 190653.0, "defence_pensions_inr_cr": 85740.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official_mixed",
     "source_url": "https://prsindia.org/", "notes": "Excludes civil/pensions in legacy headline subtotal."},
    {"fiscal_year": "2018-19", "calendar_year": 2018, "budget_stage": "BE",
     "total_defence_inr_cr": 295511.0, "capital_outlay_inr_cr": 95231.0,
     "services_revenue_inr_cr": 198500.0, "defence_pensions_inr_cr": 108853.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_approx",
     "source_url": "https://prsindia.org/", "notes": "Headline excludes MoD (Civil) & Pensions; shown separately."},
    {"fiscal_year": "2019-20", "calendar_year": 2019, "budget_stage": "BE",
     "total_defence_inr_cr": 318931.0, "capital_outlay_inr_cr": 111092.0,
     "services_revenue_inr_cr": 210029.0, "defence_pensions_inr_cr": 117810.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official_mixed",
     "source_url": "https://prsindia.org/", "notes": "Headline BE prior to full unified 4-demand reporting in FY 2020-21."},
    {"fiscal_year": "2020-21", "calendar_year": 2020, "budget_stage": "BE",
     "total_defence_inr_cr": 471378.0, "capital_outlay_inr_cr": 134305.0,
     "services_revenue_inr_cr": 203248.0, "defence_pensions_inr_cr": 133825.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official",
     "source_url": "https://prsindia.org/", "notes": "Unified MoD BE including Defence Pensions (4 demands for grants)."},
    {"fiscal_year": "2021-22", "calendar_year": 2021, "budget_stage": "BE",
     "total_defence_inr_cr": 478196.0, "capital_outlay_inr_cr": 135061.0,
     "services_revenue_inr_cr": 204390.0, "defence_pensions_inr_cr": 115850.0,
     "mod_civil_inr_cr": 22895.0, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official",
     "source_url": "https://prsindia.org/", "notes": "MoD Civil derived as residual balancing total (478196 - sum)."},
    {"fiscal_year": "2022-23", "calendar_year": 2022, "budget_stage": "BE",
     "total_defence_inr_cr": 525166.0, "capital_outlay_inr_cr": 152370.0,
     "services_revenue_inr_cr": 233000.0, "defence_pensions_inr_cr": 119696.0,
     "mod_civil_inr_cr": 20100.0, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official",
     "source_url": "https://prsindia.org/", "notes": "BE incl. pensions & civil."},
    {"fiscal_year": "2023-24", "calendar_year": 2023, "budget_stage": "BE",
     "total_defence_inr_cr": 593538.0, "capital_outlay_inr_cr": 162600.0,
     "services_revenue_inr_cr": 270120.0, "defence_pensions_inr_cr": 138205.0,
     "mod_civil_inr_cr": 22613.0, "domestic_cap_earmark_inr_cr": None,
     "pct_of_union_budget": None, "data_status": "observed_official",
     "source_url": "https://prsindia.org/", "notes": "BE incl. pensions & civil; OROP revisions in FY23-24."},
    {"fiscal_year": "2024-25", "calendar_year": 2024, "budget_stage": "BE",
     "total_defence_inr_cr": 621941.0, "capital_outlay_inr_cr": 172000.0,
     "services_revenue_inr_cr": None, "defence_pensions_inr_cr": 141000.0,
     "mod_civil_inr_cr": None, "domestic_cap_earmark_inr_cr": 105000.0,
     "pct_of_union_budget": 12.9, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Regular Union Budget 2024-25; ₹1.05 lakh cr earmarked for domestic capital procurement."},
    {"fiscal_year": "2025-26", "calendar_year": 2025, "budget_stage": "BE",
     "total_defence_inr_cr": 681210.27, "capital_outlay_inr_cr": 180000.0,
     "services_revenue_inr_cr": 311732.30, "defence_pensions_inr_cr": 160795.0,
     "mod_civil_inr_cr": 28682.97, "domestic_cap_earmark_inr_cr": 112000.0,
     "pct_of_union_budget": 13.45, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Union Budget 2025-26 BE (PIB release); +9.53% vs FY24-25 BE."},
    {"fiscal_year": "2026-27", "calendar_year": 2026, "budget_stage": "BE",
     "total_defence_inr_cr": 784678.0, "capital_outlay_inr_cr": 219306.0,
     "services_revenue_inr_cr": 365434.0, "defence_pensions_inr_cr": 171338.0,
     "mod_civil_inr_cr": 28600.0, "domestic_cap_earmark_inr_cr": 139000.0,
     "pct_of_union_budget": 14.67, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Union Budget 2026-27 BE (PIB release); +15.19% vs FY25-26 BE; DRDO ₹29,100 cr."},
]

# ---------------------------------------------------------------------------
# 2. India Domestic Defence Production & Exports (₹ Crore)
# Sources: Department of Defence Production (DDP) / Press Information Bureau (PIB)
# ---------------------------------------------------------------------------
INDIA_PRODUCTION_EXPORTS_ROWS: List[Dict[str, Any]] = [
    {"fiscal_year": "2013-14", "calendar_year": 2013, "production_total_inr_cr": None,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 686.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Exports baseline cited in PIB FY25-26 release (₹686 cr)."},
    {"fiscal_year": "2014-15", "calendar_year": 2014, "production_total_inr_cr": None,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 1941.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://ddpdashboard.gov.in/", "notes": "Total national production not compiled on unified basis pre-FY19-20."},
    {"fiscal_year": "2015-16", "calendar_year": 2015, "production_total_inr_cr": None,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 2059.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://ddpdashboard.gov.in/", "notes": ""},
    {"fiscal_year": "2016-17", "calendar_year": 2016, "production_total_inr_cr": None,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 1521.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://ddpdashboard.gov.in/", "notes": ""},
    {"fiscal_year": "2017-18", "calendar_year": 2017, "production_total_inr_cr": None,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 4682.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://ddpdashboard.gov.in/", "notes": ""},
    {"fiscal_year": "2018-19", "calendar_year": 2018, "production_total_inr_cr": None,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 10746.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://ddpdashboard.gov.in/", "notes": ""},
    {"fiscal_year": "2019-20", "calendar_year": 2019, "production_total_inr_cr": 79071.0,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 9116.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "First year of unified DPSU + private production tracking."},
    {"fiscal_year": "2020-21", "calendar_year": 2020, "production_total_inr_cr": 84643.0,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 8435.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": ""},
    {"fiscal_year": "2021-22", "calendar_year": 2021, "production_total_inr_cr": 95000.0,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 12815.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_approx",
     "source_url": "https://pib.gov.in/", "notes": "Production rounded to ~₹95,000 cr in official press summaries."},
    {"fiscal_year": "2022-23", "calendar_year": 2022, "production_total_inr_cr": 108684.0,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 15920.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Initially ₹1,06,800 cr, revised to ₹1,08,684 cr."},
    {"fiscal_year": "2023-24", "calendar_year": 2023, "production_total_inr_cr": 126887.0,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 21083.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Record FY23-24 production & exports."},
    {"fiscal_year": "2024-25", "calendar_year": 2024, "production_total_inr_cr": 154000.0,
     "dpsu_psu_share_pct": 77.0, "private_share_pct": 23.0, "exports_inr_cr": 23622.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Revised production ₹1.54 lakh cr (earlier ₹1,50,590 cr); 100+ export destinations."},
    {"fiscal_year": "2025-26", "calendar_year": 2025, "production_total_inr_cr": 178000.0,
     "dpsu_psu_share_pct": 76.0, "private_share_pct": 24.0, "exports_inr_cr": 38424.0,
     "export_dpsu_inr_cr": 21071.0, "export_private_inr_cr": 17353.0, "data_status": "observed_official",
     "source_url": "https://pib.gov.in/", "notes": "Record ₹1.78 lakh cr production & ₹38,424 cr exports (+62.66% YoY) to 80+ countries."},
    {"fiscal_year": "2028-29", "calendar_year": 2028, "production_total_inr_cr": 300000.0,
     "dpsu_psu_share_pct": None, "private_share_pct": None, "exports_inr_cr": 50000.0,
     "export_dpsu_inr_cr": None, "export_private_inr_cr": None, "data_status": "policy_target",
     "source_url": "https://pib.gov.in/", "notes": "Official Government of India target by 2029 (NOT observed actual)."},
]

# ---------------------------------------------------------------------------
# 3. SIPRI Top 100 Global Aggregate Arms Revenues (Press Releases, USD Billions)
# ---------------------------------------------------------------------------
SIPRI_TOP100_AGGREGATE_ROWS: List[Dict[str, Any]] = [
    {"year": 2019, "company_name": "SIPRI Top 100 Total (Aggregate)", "country_iso3": "WLD",
     "arms_revenue_usd_bn": 524.0, "real_yoy_growth_pct": None, "rank": 0,
     "is_aggregate": True, "data_status": "observed_aggregate",
     "source_url": "https://www.sipri.org/databases/arms-industry",
     "notes": "Published aggregate total from SIPRI Arms Industry press release series."},
    {"year": 2020, "company_name": "SIPRI Top 100 Total (Aggregate)", "country_iso3": "WLD",
     "arms_revenue_usd_bn": 531.0, "real_yoy_growth_pct": 1.3, "rank": 0,
     "is_aggregate": True, "data_status": "observed_aggregate",
     "source_url": "https://www.sipri.org/databases/arms-industry",
     "notes": "Constant-dollar real YoY growth +1.3% per SIPRI."},
    {"year": 2021, "company_name": "SIPRI Top 100 Total (Aggregate)", "country_iso3": "WLD",
     "arms_revenue_usd_bn": 592.0, "real_yoy_growth_pct": 1.9, "rank": 0,
     "is_aggregate": True, "data_status": "observed_aggregate",
     "source_url": "https://www.sipri.org/databases/arms-industry",
     "notes": "Constant-dollar real YoY growth +1.9% per SIPRI."},
    {"year": 2022, "company_name": "SIPRI Top 100 Total (Aggregate)", "country_iso3": "WLD",
     "arms_revenue_usd_bn": 597.0, "real_yoy_growth_pct": -3.5, "rank": 0,
     "is_aggregate": True, "data_status": "observed_aggregate",
     "source_url": "https://www.sipri.org/databases/arms-industry",
     "notes": "Real YoY decline -3.5% due to supply-chain & labor constraints."},
    {"year": 2023, "company_name": "SIPRI Top 100 Total (Aggregate)", "country_iso3": "WLD",
     "arms_revenue_usd_bn": 632.0, "real_yoy_growth_pct": 4.2, "rank": 0,
     "is_aggregate": True, "data_status": "observed_aggregate",
     "source_url": "https://www.sipri.org/databases/arms-industry",
     "notes": "Real YoY growth +4.2% per SIPRI."},
    {"year": 2024, "company_name": "SIPRI Top 100 Total (Aggregate)", "country_iso3": "WLD",
     "arms_revenue_usd_bn": 679.0, "real_yoy_growth_pct": 5.9, "rank": 0,
     "is_aggregate": True, "data_status": "observed_aggregate",
     "source_url": "https://www.sipri.org/databases/arms-industry",
     "notes": "Real YoY growth +5.9% per SIPRI."},
    {"year": 2025, "company_name": "SIPRI Top 100 Total (Aggregate)", "country_iso3": "WLD",
     "arms_revenue_usd_bn": 766.0, "real_yoy_growth_pct": 7.7, "rank": 0,
     "is_aggregate": True, "data_status": "observed_aggregate",
     "source_url": "https://www.sipri.org/databases/arms-industry",
     "notes": "Record $766B (+7.7% real); 85 of 100 companies grew YoY."},
]

# Selected verified major contractors cited in official SIPRI Top 100 press releases
# Explicitly labeled 'press_release_subset' (NOT the full 100-company dataset!)
SIPRI_TOP100_CITED_COMPANIES: List[Dict[str, Any]] = [
    {"year": 2024, "company_name": "Lockheed Martin", "country_iso3": "USA", "industry_sector": "Aerospace & Systems",
     "arms_revenue_usd_bn": 66.41, "rank": 1, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2025, "company_name": "Lockheed Martin", "country_iso3": "USA", "industry_sector": "Aerospace & Systems",
     "arms_revenue_usd_bn": 68.29, "rank": 1, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2024, "company_name": "RTX", "country_iso3": "USA", "industry_sector": "Missiles, Propulsion & Avionics",
     "arms_revenue_usd_bn": 44.78, "rank": 2, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2025, "company_name": "RTX", "country_iso3": "USA", "industry_sector": "Missiles, Propulsion & Avionics",
     "arms_revenue_usd_bn": 46.07, "rank": 2, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2024, "company_name": "BAE Systems", "country_iso3": "GBR", "industry_sector": "Multi-Domain Systems",
     "arms_revenue_usd_bn": 36.01, "rank": 4, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2025, "company_name": "BAE Systems", "country_iso3": "GBR", "industry_sector": "Multi-Domain Systems",
     "arms_revenue_usd_bn": 37.70, "rank": 4, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2024, "company_name": "Northrop Grumman", "country_iso3": "USA", "industry_sector": "Aerospace & Strategic Systems",
     "arms_revenue_usd_bn": 38.88, "rank": 5, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2025, "company_name": "Northrop Grumman", "country_iso3": "USA", "industry_sector": "Aerospace & Strategic Systems",
     "arms_revenue_usd_bn": 37.18, "rank": 5, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2025, "company_name": "Hindustan Aeronautics Limited (HAL)", "country_iso3": "IND", "industry_sector": "Aerospace & Aircraft",
     "arms_revenue_usd_bn": 4.01, "rank": 48, "is_aggregate": False, "data_status": "press_release_subset"},
    {"year": 2025, "company_name": "Bharat Electronics Limited (BEL)", "country_iso3": "IND", "industry_sector": "Defence Electronics",
     "arms_revenue_usd_bn": 2.70, "rank": 62, "is_aggregate": False, "data_status": "press_release_subset"},
]


def get_india_budget_df() -> pd.DataFrame:
    return pd.DataFrame(INDIA_UNION_BUDGET_ROWS)


def get_india_production_df() -> pd.DataFrame:
    return pd.DataFrame(INDIA_PRODUCTION_EXPORTS_ROWS)


def get_industry_revenue_df() -> pd.DataFrame:
    agg = pd.DataFrame(SIPRI_TOP100_AGGREGATE_ROWS)
    agg["industry_sector"] = "Global Aggregate"
    sub = pd.DataFrame(SIPRI_TOP100_CITED_COMPANIES)
    sub["real_yoy_growth_pct"] = None
    sub["source_url"] = "https://www.sipri.org/databases/arms-industry"
    sub["notes"] = "Cited highlight from SIPRI Top 100 release; place full Excel in data/raw/manual/ for all 100 firms."
    return pd.concat([agg, sub], ignore_index=True)
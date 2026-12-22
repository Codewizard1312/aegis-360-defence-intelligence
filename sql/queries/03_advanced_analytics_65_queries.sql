-- =============================================================================
-- AEGIS 360 — 65 Advanced Analytical SQL Queries (DuckDB Dialect)
-- Every query documents: Business Question, Technique, and Key Columns.
-- =============================================================================

-- Q01: Global nominal & real (US-CPI deflated 2015 USD) military expenditure trend (1990-2025)
SELECT year, reporting_countries, ROUND(global_milex_current_bn, 2) AS nominal_bn, ROUND(global_milex_const2015_bn, 2) AS real_2015_bn, ROUND(global_milex_pct_gdp, 3) AS global_pct_gdp FROM vw_global_annual_summary ORDER BY year;

-- Q02: Top 20 countries by military expenditure (current USD, latest year 2025)
SELECT country_iso3, country_name, region_name, ROUND(milex_current_usd_bn, 2) AS spend_bn, ROUND(global_share_pct, 2) AS global_share_pct, annual_spend_rank FROM vw_country_year_master WHERE year = 2025 AND milex_current_usd IS NOT NULL ORDER BY annual_spend_rank LIMIT 20;

-- Q03: Top 15 economies by defence share of GDP (2025)
SELECT country_iso3, country_name, region_name, ROUND(milex_pct_gdp, 2) AS pct_gdp, ROUND(milex_current_usd_bn, 2) AS spend_bn FROM vw_country_year_master WHERE year = 2025 AND milex_pct_gdp IS NOT NULL ORDER BY milex_pct_gdp DESC LIMIT 15;

-- Q04: Top 15 economies by defence share of general government expenditure (2025)
SELECT country_iso3, country_name, ROUND(milex_pct_gov_exp, 2) AS pct_gov_exp, ROUND(milex_pct_gdp, 2) AS pct_gdp FROM vw_country_year_master WHERE year = 2025 AND milex_pct_gov_exp IS NOT NULL ORDER BY milex_pct_gov_exp DESC LIMIT 15;

-- Q05: Top 15 economies by military expenditure per capita (USD, 2025)
SELECT country_iso3, country_name, ROUND(milex_per_capita_usd, 1) AS per_capita_usd, ROUND(gdp_per_capita_usd, 0) AS gdp_pc_usd FROM vw_country_year_master WHERE year = 2025 AND milex_per_capita_usd IS NOT NULL ORDER BY milex_per_capita_usd DESC LIMIT 15;

-- Q06: Regional expenditure totals and global share (2025)
SELECT region_name, country_count, ROUND(regional_milex_current_bn, 2) AS spend_bn, ROUND(regional_global_share_pct, 2) AS share_pct, ROUND(weighted_milex_pct_gdp, 2) AS wtd_pct_gdp FROM vw_regional_annual_summary WHERE year = 2025 ORDER BY spend_bn DESC;

-- Q07: Regional real expenditure shift 2000 vs 2015 vs 2025 (conditional aggregation)
SELECT region_name, ROUND(SUM(CASE WHEN year=2000 THEN regional_milex_const2015_bn END), 1) AS yr_2000_bn, ROUND(SUM(CASE WHEN year=2015 THEN regional_milex_const2015_bn END), 1) AS yr_2015_bn, ROUND(SUM(CASE WHEN year=2025 THEN regional_milex_const2015_bn END), 1) AS yr_2025_bn FROM vw_regional_annual_summary GROUP BY region_name ORDER BY yr_2025_bn DESC;

-- Q08: 30-year global expenditure CAGR (1995-2025) using FIRST_VALUE/LAST_VALUE
WITH s AS (SELECT year, global_milex_current_bn AS nom, global_milex_const2015_bn AS rl FROM vw_global_annual_summary WHERE year IN (1995, 2025))
SELECT ROUND(POWER(MAX(CASE WHEN year=2025 THEN nom END)/MAX(CASE WHEN year=1995 THEN nom END), 1.0/30.0)-1, 4)*100 AS nominal_cagr_pct, ROUND(POWER(MAX(CASE WHEN year=2025 THEN rl END)/MAX(CASE WHEN year=1995 THEN rl END), 1.0/30.0)-1, 4)*100 AS real_cagr_pct FROM s;

-- Q09: Country 10-year real defence spending CAGR (2015-2025)
WITH p AS (SELECT country_iso3, MAX(CASE WHEN year=2015 THEN milex_constant_2015_usd END) AS y15, MAX(CASE WHEN year=2025 THEN milex_constant_2015_usd END) AS y25 FROM fact_defence_expenditure GROUP BY country_iso3)
SELECT c.country_iso3, c.country_name, ROUND(y15/1e9, 2) AS spend_2015_bn, ROUND(y25/1e9, 2) AS spend_2025_bn, ROUND((POWER(y25/NULLIF(y15,0), 0.1)-1)*100, 2) AS cagr_10y_real_pct FROM p JOIN dim_country c ON p.country_iso3=c.country_iso3 WHERE y15 > 1e9 AND y25 > 1e9 ORDER BY cagr_10y_real_pct DESC LIMIT 20;

-- Q10: YoY global spending growth using LAG
SELECT year, ROUND(global_milex_const2015_bn, 1) AS real_bn, ROUND(LAG(global_milex_const2015_bn) OVER (ORDER BY year), 1) AS prev_bn, ROUND((global_milex_const2015_bn / NULLIF(LAG(global_milex_const2015_bn) OVER (ORDER BY year), 0) - 1)*100, 2) AS yoy_real_pct FROM vw_global_annual_summary ORDER BY year;

-- Q11: 3-year and 5-year rolling average of India real defence expenditure
SELECT year, ROUND(milex_constant_2015_usd_bn, 2) AS real_bn, ROUND(AVG(milex_constant_2015_usd_bn) OVER (ORDER BY year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS ma3_bn, ROUND(AVG(milex_constant_2015_usd_bn) OVER (ORDER BY year ROWS BETWEEN 4 PRECEDING AND CURRENT ROW), 2) AS ma5_bn FROM vw_country_year_master WHERE country_iso3='IND' ORDER BY year;

-- Q12: Pareto cumulative share of global defence spending (2025)
WITH r AS (SELECT country_iso3, country_name, milex_current_usd_bn, global_share_pct FROM vw_country_year_master WHERE year=2025 AND milex_current_usd IS NOT NULL ORDER BY milex_current_usd_bn DESC)
SELECT country_iso3, country_name, ROUND(milex_current_usd_bn, 2) AS spend_bn, ROUND(global_share_pct, 2) AS share_pct, ROUND(SUM(global_share_pct) OVER (ORDER BY milex_current_usd_bn DESC ROWS UNBOUNDED PRECEDING), 2) AS cum_share_pct FROM r LIMIT 25;

-- Q13: Global Defence Spending Herfindahl-Hirschman Index (HHI) by year
SELECT year, ROUND(SUM(POWER(global_share_pct, 2)), 1) AS spending_hhi, ROUND(SUM(CASE WHEN rnk <= 5 THEN global_share_pct ELSE 0 END), 2) AS top5_cr5_pct, ROUND(SUM(CASE WHEN rnk <= 10 THEN global_share_pct ELSE 0 END), 2) AS top10_cr10_pct FROM (SELECT year, global_share_pct, ROW_NUMBER() OVER (PARTITION BY year ORDER BY milex_current_usd DESC) AS rnk FROM fact_defence_expenditure WHERE milex_current_usd IS NOT NULL) t GROUP BY year ORDER BY year;

-- Q14: NATO vs BRICS+ vs G7 defence expenditure share over time
SELECT year, ROUND(nato_milex_bn, 1) AS nato_bn, ROUND(brics_milex_bn, 1) AS brics_bn, ROUND(g7_milex_bn, 1) AS g7_bn, ROUND(nato_milex_bn/NULLIF(global_milex_current_bn,0)*100, 2) AS nato_share_pct, ROUND(brics_milex_bn/NULLIF(global_milex_current_bn,0)*100, 2) AS brics_share_pct FROM vw_global_annual_summary ORDER BY year;

-- Q15: NATO members meeting vs below 2% of GDP guideline (2025)
SELECT CASE WHEN milex_pct_gdp >= 2.0 THEN 'At/Above 2% GDP' ELSE 'Below 2% GDP' END AS nato_status, COUNT(*) AS member_count, ROUND(AVG(milex_pct_gdp), 2) AS avg_pct_gdp FROM vw_country_year_master WHERE year=2025 AND is_nato_member=TRUE AND milex_pct_gdp IS NOT NULL GROUP BY 1;

-- Q16: Countries with largest rank jump between 2015 and 2025
WITH r15 AS (SELECT country_iso3, annual_spend_rank AS rk15 FROM vw_country_year_master WHERE year=2015 AND milex_current_usd IS NOT NULL),
     r25 AS (SELECT country_iso3, country_name, annual_spend_rank AS rk25, milex_current_usd_bn FROM vw_country_year_master WHERE year=2025 AND milex_current_usd IS NOT NULL)
SELECT r25.country_iso3, r25.country_name, r15.rk15, r25.rk25, (r15.rk15 - r25.rk25) AS rank_gain, ROUND(r25.milex_current_usd_bn, 2) AS spend_2025_bn FROM r25 JOIN r15 ON r25.country_iso3=r15.country_iso3 WHERE r25.rk25 <= 40 ORDER BY rank_gain DESC LIMIT 15;

-- Q17: Era-by-era average annual global real defence spending
SELECT dt.era_label, COUNT(DISTINCT g.year) AS years_in_era, ROUND(AVG(g.global_milex_const2015_bn), 1) AS avg_real_bn, ROUND(AVG(g.global_milex_pct_gdp), 2) AS avg_pct_gdp FROM vw_global_annual_summary g JOIN dim_date dt ON g.year=dt.year GROUP BY dt.era_label ORDER BY MIN(g.year);

-- Q18: Peak defence spending year for top 15 countries
SELECT country_iso3, country_name, year AS peak_year, ROUND(milex_constant_2015_usd_bn, 2) AS peak_real_bn FROM (SELECT country_iso3, country_name, year, milex_constant_2015_usd_bn, ROW_NUMBER() OVER (PARTITION BY country_iso3 ORDER BY milex_constant_2015_usd_bn DESC) AS rn FROM vw_country_year_master WHERE is_focus_country=TRUE AND milex_constant_2015_usd_bn IS NOT NULL) WHERE rn=1 ORDER BY peak_real_bn DESC LIMIT 15;

-- Q19: Nominal vs real growth gap (inflation erosion) for major economies (2020-2025 avg)
SELECT country_iso3, country_name, ROUND(AVG(milex_yoy_nominal_pct), 2) AS avg_nom_yoy_pct, ROUND(AVG(milex_yoy_real_pct), 2) AS avg_real_yoy_pct, ROUND(AVG(milex_yoy_nominal_pct - milex_yoy_real_pct), 2) AS inflation_gap_pp FROM vw_country_year_master WHERE year BETWEEN 2020 AND 2025 AND country_iso3 IN ('USA','CHN','IND','RUS','DEU','GBR','FRA','JPN','KOR','TUR','POL','SAU') GROUP BY country_iso3, country_name ORDER BY inflation_gap_pp DESC;

-- Q20: FX depreciation vs USD military expenditure impact for India, Japan, Turkey, Brazil
WITH fx AS (SELECT country_iso3, year, fx_lcu_per_usd, LAG(fx_lcu_per_usd) OVER (PARTITION BY country_iso3 ORDER BY year) AS prev_fx FROM fact_macroeconomics)
SELECT d.country_iso3, d.year, ROUND(fx.fx_lcu_per_usd, 2) AS fx, ROUND((fx.fx_lcu_per_usd/NULLIF(fx.prev_fx,0)-1)*100, 2) AS fx_depr_pct, ROUND(d.milex_yoy_nominal_pct, 2) AS usd_yoy_pct FROM fact_defence_expenditure d JOIN fx ON d.country_iso3=fx.country_iso3 AND d.year=fx.year WHERE d.country_iso3 IN ('IND','JPN','TUR','BRA') AND d.year BETWEEN 2020 AND 2025 ORDER BY d.country_iso3, d.year;

-- Q21: Defence burden vs fiscal deficit quadrant (2024-2025 avg)
SELECT country_iso3, country_name, ROUND(AVG(milex_pct_gdp), 2) AS avg_def_gdp, ROUND(AVG(fiscal_balance_pct_gdp), 2) AS avg_fiscal_bal, ROUND(AVG(public_debt_pct_gdp), 1) AS avg_debt_gdp FROM vw_country_year_master WHERE year BETWEEN 2024 AND 2025 AND milex_pct_gdp IS NOT NULL AND fiscal_balance_pct_gdp IS NOT NULL GROUP BY country_iso3, country_name ORDER BY avg_def_gdp DESC LIMIT 20;

-- Q22: Economies with simultaneous high debt (>80% GDP) & high defence share (>2.5% GDP)
SELECT country_iso3, country_name, year, ROUND(public_debt_pct_gdp, 1) AS debt_gdp, ROUND(milex_pct_gdp, 2) AS def_gdp, ROUND(interest_pct_revenue, 1) AS interest_rev_pct FROM vw_country_year_master WHERE year=2024 AND public_debt_pct_gdp > 80 AND milex_pct_gdp > 2.5 ORDER BY def_gdp DESC;

-- Q23: Quartile buckets of defence expenditure (% GDP) using NTILE(4)
SELECT ntile_grp, COUNT(*) AS countries, ROUND(MIN(milex_pct_gdp), 2) AS min_pct, ROUND(MAX(milex_pct_gdp), 2) AS max_pct, ROUND(AVG(milex_pct_gdp), 2) AS avg_pct FROM (SELECT country_iso3, milex_pct_gdp, NTILE(4) OVER (ORDER BY milex_pct_gdp) AS ntile_grp FROM vw_country_year_master WHERE year=2025 AND milex_pct_gdp IS NOT NULL) GROUP BY ntile_grp ORDER BY ntile_grp;

-- Q24: Countries whose defence share of GDP expanded most from 2021 to 2025
WITH c AS (SELECT country_iso3, country_name, MAX(CASE WHEN year=2021 THEN milex_pct_gdp END) AS p21, MAX(CASE WHEN year=2025 THEN milex_pct_gdp END) AS p25 FROM vw_country_year_master GROUP BY country_iso3, country_name)
SELECT country_iso3, country_name, ROUND(p21, 2) AS pct_2021, ROUND(p25, 2) AS pct_2025, ROUND(p25 - p21, 2) AS pp_change FROM c WHERE p21 IS NOT NULL AND p25 IS NOT NULL ORDER BY pp_change DESC LIMIT 15;

-- Q25: Global Top 10 share stability across decades
SELECT decade_label, ROUND(AVG(top10_share), 2) AS avg_top10_share_pct FROM (SELECT dt.decade_label, d.year, SUM(CASE WHEN d.annual_spend_rank <= 10 THEN d.global_share_pct ELSE 0 END) AS top10_share FROM vw_country_year_master d JOIN dim_date dt ON d.year=dt.year GROUP BY dt.decade_label, d.year) GROUP BY decade_label ORDER BY decade_label;

-- Q26: India Union Budget historical trend (BE ₹ crore)
SELECT fiscal_year, total_defence_inr_cr, capital_outlay_inr_cr, defence_pensions_inr_cr, ROUND(capital_share_pct, 2) AS cap_share_pct, ROUND(pension_share_pct, 2) AS pen_share_pct, ROUND(yoy_total_growth_pct, 2) AS yoy_pct, data_status FROM fact_india_budget ORDER BY calendar_year;

-- Q27: India domestic capital procurement earmark share (FY24-25 to FY26-27)
SELECT fiscal_year, capital_outlay_inr_cr, domestic_cap_earmark_inr_cr, ROUND(domestic_cap_earmark_inr_cr/NULLIF(capital_outlay_inr_cr,0)*100, 1) AS domestic_share_pct, pct_of_union_budget FROM fact_india_budget WHERE domestic_cap_earmark_inr_cr IS NOT NULL ORDER BY calendar_year;

-- Q28: India defence production & export trajectory (excl. policy target)
SELECT fiscal_year, production_total_inr_cr, exports_inr_cr, ROUND(export_to_prod_ratio_pct, 2) AS exp_prod_ratio_pct, ROUND(production_yoy_pct, 2) AS prod_yoy_pct, ROUND(exports_yoy_pct, 2) AS exp_yoy_pct FROM fact_india_production WHERE data_status != 'policy_target' ORDER BY calendar_year;

-- Q29: India defence exports CAGR (FY2013-14 to FY2025-26)
WITH e AS (SELECT MAX(CASE WHEN fiscal_year='2013-14' THEN exports_inr_cr END) AS e13, MAX(CASE WHEN fiscal_year='2025-26' THEN exports_inr_cr END) AS e25 FROM fact_india_production)
SELECT e13 AS fy13_14_cr, e25 AS fy25_26_cr, ROUND(e25/e13, 1) AS multiple_growth, ROUND((POWER(e25/e13, 1.0/12.0)-1)*100, 2) AS cagr_pct FROM e;

-- Q30: India gap to official FY2028-29 production & export targets
SELECT fiscal_year, data_status, production_total_inr_cr, exports_inr_cr FROM fact_india_production WHERE fiscal_year IN ('2025-26','2028-29') ORDER BY calendar_year;

-- Q31: India DPSU vs private sector production & export split
SELECT fiscal_year, dpsu_psu_share_pct, private_share_pct, export_dpsu_inr_cr, export_private_inr_cr, ROUND(export_private_inr_cr/NULLIF(exports_inr_cr,0)*100, 2) AS pvt_export_share_pct FROM fact_india_production WHERE dpsu_psu_share_pct IS NOT NULL ORDER BY calendar_year;

-- Q32: India vs China vs Pakistan defence spending comparison (2015-2025)
SELECT year, ROUND(MAX(CASE WHEN country_iso3='IND' THEN milex_current_usd_bn END), 2) AS ind_bn, ROUND(MAX(CASE WHEN country_iso3='CHN' THEN milex_current_usd_bn END), 2) AS chn_bn, ROUND(MAX(CASE WHEN country_iso3='PAK' THEN milex_current_usd_bn END), 2) AS pak_bn, ROUND(MAX(CASE WHEN country_iso3='CHN' THEN milex_current_usd_bn END)/NULLIF(MAX(CASE WHEN country_iso3='IND' THEN milex_current_usd_bn END),0), 2) AS chn_ind_ratio FROM vw_country_year_master WHERE year BETWEEN 2015 AND 2025 GROUP BY year ORDER BY year;

-- Q33: South Asia regional defence spending breakdown (2025)
SELECT country_iso3, country_name, ROUND(milex_current_usd_bn, 2) AS spend_bn, ROUND(milex_pct_gdp, 2) AS pct_gdp, ROUND(milex_pct_gov_exp, 2) AS pct_gov_exp FROM vw_country_year_master WHERE region_code='SAS' AND year=2025 AND milex_current_usd IS NOT NULL ORDER BY spend_bn DESC;
-- Q34: SIPRI Top 100 global aggregate arms revenues & real growth (2019-2025)
SELECT year, arms_revenue_usd_bn, real_yoy_growth_pct, notes FROM fact_industry_revenue WHERE is_aggregate=TRUE ORDER BY year;

-- Q35: Cited SIPRI Top 100 defence contractors (2024 vs 2025 press release subset)
SELECT company_name, country_iso3, year, sipri_rank, arms_revenue_usd_bn, data_status FROM fact_industry_revenue WHERE is_aggregate=FALSE ORDER BY year DESC, sipri_rank ASC;

-- Q36: Indian DPSUs vs top global primes revenue ratio (2025 subset)
WITH t AS (SELECT MAX(CASE WHEN company_name='Lockheed Martin' THEN arms_revenue_usd_bn END) AS lmt, SUM(CASE WHEN country_iso3='IND' THEN arms_revenue_usd_bn ELSE 0 END) AS ind_sub FROM fact_industry_revenue WHERE year=2025 AND is_aggregate=FALSE)
SELECT lmt, ind_sub, ROUND(ind_sub/NULLIF(lmt,0)*100, 1) AS ind_subset_pct_of_lmt FROM t;

-- Q37: SIPRI Top 100 aggregate revenue as % of global military expenditure (2019-2025)
SELECT i.year, i.arms_revenue_usd_bn AS top100_bn, ROUND(g.global_milex_current_bn, 1) AS global_milex_bn, ROUND(i.arms_revenue_usd_bn/NULLIF(g.global_milex_current_bn,0)*100, 2) AS top100_to_milex_pct FROM fact_industry_revenue i JOIN vw_global_annual_summary g ON i.year=g.year WHERE i.is_aggregate=TRUE ORDER BY i.year;

-- Q38: Top 15 arms importing countries (SIPRI TIV, cumulative 2015-2025)
SELECT country_iso3, country_name, ROUND(SUM(arms_imports_tiv_m), 0) AS cum_tiv_imports_m, ROUND(AVG(arms_imports_tiv_m), 0) AS avg_annual_tiv_m FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2015 AND 2025 GROUP BY country_iso3, country_name ORDER BY cum_tiv_imports_m DESC LIMIT 15;

-- Q39: Top 15 arms exporting countries (SIPRI TIV, cumulative 2015-2025)
SELECT country_iso3, country_name, ROUND(SUM(arms_exports_tiv_m), 0) AS cum_tiv_exports_m, ROUND(SUM(arms_exports_tiv_m)*100.0/NULLIF(SUM(SUM(arms_exports_tiv_m)) OVER (),0), 2) AS export_share_pct FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2015 AND 2025 AND arms_exports_tiv_m > 0 GROUP BY country_iso3, country_name ORDER BY cum_tiv_exports_m DESC LIMIT 15;

-- Q40: Arms import dependency ratio (SIPRI TIV imports / milex USD * 100, 2021-2025 avg)
SELECT country_iso3, country_name, ROUND(AVG(arms_import_per_milex), 2) AS avg_tiv_per_milex_pct, ROUND(SUM(arms_imports_tiv_m), 0) AS tiv_5y_m FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2021 AND 2025 AND arms_import_per_milex IS NOT NULL GROUP BY country_iso3, country_name HAVING SUM(arms_imports_tiv_m) > 200 ORDER BY avg_tiv_per_milex_pct DESC LIMIT 20;

-- Q41: India arms imports vs exports TIV trend (2000-2025)
SELECT year, ROUND(arms_imports_tiv_m, 0) AS imports_tiv_m, ROUND(arms_exports_tiv_m, 0) AS exports_tiv_m, ROUND(net_arms_tiv_m, 0) AS net_tiv_m FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND country_iso3='IND' AND year >= 2000 ORDER BY year;

-- Q42: Global arms export concentration (Top 5 share & HHI, 2015-2025)
WITH e AS (SELECT year, country_iso3, arms_exports_tiv_m, arms_exports_tiv_m*100.0/NULLIF(SUM(arms_exports_tiv_m) OVER (PARTITION BY year),0) AS shr, ROW_NUMBER() OVER (PARTITION BY year ORDER BY COALESCE(arms_exports_tiv_m,0) DESC) AS rn FROM vw_arms_trade_comparison WHERE source_system='SIPRI_TIV' AND year BETWEEN 2015 AND 2025 AND arms_exports_tiv_m > 0)
SELECT year, ROUND(SUM(POWER(shr,2)), 0) AS export_hhi, ROUND(SUM(CASE WHEN rn<=5 THEN shr ELSE 0 END), 2) AS top5_share_pct FROM e GROUP BY year ORDER BY year;

-- Q43: UN Comtrade HS-93 customs value preview (strictly separate from SIPRI TIV)
SELECT country_iso3, country_name, year, ROUND(hs93_imports_m_usd, 1) AS hs93_imp_m_usd, ROUND(hs93_exports_m_usd, 1) AS hs93_exp_m_usd, hs93_partner_count, ROUND(hs93_top_partner_share, 1) AS top_partner_pct FROM vw_arms_trade_comparison WHERE source_system='UN_COMTRADE_HS93' ORDER BY country_iso3, year;

-- Q44: Global Geopolitical Risk (GPR) historical peaks & threats vs acts split
SELECT year, ROUND(gpr_index_mean, 2) AS gpr_mean, ROUND(gpr_index_max, 2) AS gpr_max, ROUND(gpr_threats_mean, 2) AS threats, ROUND(gpr_acts_mean, 2) AS acts, ROUND(gpr_yoy_pct, 1) AS yoy_pct FROM fact_geopolitical_risk WHERE country_iso3='WLD' ORDER BY gpr_index_mean DESC LIMIT 15;

-- Q45: Top 15 countries by 2022-2025 average GPR index
SELECT g.country_iso3, c.country_name, ROUND(AVG(g.gpr_index_mean), 3) AS avg_gpr_22_25, ROUND(AVG(g.gpr_trend_3y_pct), 1) AS avg_3y_trend_pct FROM fact_geopolitical_risk g JOIN dim_country c ON g.country_iso3=c.country_iso3 WHERE g.year BETWEEN 2022 AND 2025 GROUP BY g.country_iso3, c.country_name ORDER BY avg_gpr_22_25 DESC LIMIT 15;

-- Q46: Correlation between Global GPR and Global Real Military Expenditure Growth
SELECT ROUND(CORR(gpr_curr, yoy_real), 4) AS corr_same_yr, ROUND(CORR(gpr_lag1, yoy_real), 4) AS corr_lag1_yr FROM (SELECT year, global_gpr_index AS gpr_curr, LAG(global_gpr_index) OVER (ORDER BY year) AS gpr_lag1, (global_milex_const2015_bn/NULLIF(LAG(global_milex_const2015_bn) OVER (ORDER BY year),0)-1)*100 AS yoy_real FROM vw_global_annual_summary) t WHERE yoy_real IS NOT NULL AND gpr_lag1 IS NOT NULL;

-- Q47: Country-level correlation between Political Stability (WGI) and Defence % GDP (2024)
SELECT ROUND(CORR(political_stability_est, milex_pct_gdp), 4) AS corr_pv_def_gdp, COUNT(*) AS n_countries FROM vw_country_year_master WHERE year=2024 AND political_stability_est IS NOT NULL AND milex_pct_gdp IS NOT NULL;

-- Q48: Governance profile (WGI all 6 dimensions) for G7 & BRICS+ (2024)
SELECT country_iso3, country_name, ROUND(political_stability_est, 2) AS pv, ROUND(govt_effectiveness_est, 2) AS ge, ROUND(rule_of_law_est, 2) AS rl, ROUND(control_corruption_est, 2) AS cc, ROUND(regulatory_quality_est, 2) AS rq, ROUND(voice_accountability_est, 2) AS va, ROUND(wgi_composite_est, 2) AS composite FROM vw_country_year_master WHERE year=2024 AND (is_g7_member OR is_brics_member) ORDER BY composite DESC;

-- Q49: Top 15 countries with sharpest 5-year drop in WGI Political Stability (2019 vs 2024)
WITH w AS (SELECT country_iso3, MAX(CASE WHEN year=2019 THEN political_stability_est END) AS pv19, MAX(CASE WHEN year=2024 THEN political_stability_est END) AS pv24 FROM fact_governance GROUP BY country_iso3)
SELECT w.country_iso3, c.country_name, ROUND(w.pv19, 2) AS pv_2019, ROUND(w.pv24, 2) AS pv_2024, ROUND(w.pv24 - w.pv19, 2) AS delta_pv FROM w JOIN dim_country c ON w.country_iso3=c.country_iso3 WHERE pv19 IS NOT NULL AND pv24 IS NOT NULL ORDER BY delta_pv ASC LIMIT 15;

-- Q50: Energy import dependency vs defence % GDP (2023-2024 avg, focus economies)
SELECT country_iso3, country_name, ROUND(AVG(energy_imports_net_pct), 1) AS net_energy_imp_pct, ROUND(AVG(milex_pct_gdp), 2) AS def_pct_gdp, ROUND(AVG(fx_reserves_usd_bn), 1) AS reserves_bn FROM vw_country_year_master WHERE is_focus_country=TRUE AND year IN (2023,2024) AND energy_imports_net_pct IS NOT NULL GROUP BY country_iso3, country_name ORDER BY net_energy_imp_pct DESC LIMIT 20;

-- Q51: Strategic critical minerals with 100% US Net Import Reliance (USGS MCS 2026)
SELECT commodity, net_import_reliance_pct, end_use_note FROM vw_critical_minerals_summary WHERE record_type='us_net_import_reliance_pct' AND net_import_reliance_pct >= 90 ORDER BY net_import_reliance_pct DESC, commodity;

-- Q52: Top foreign supplier countries across critical minerals (USGS Fig 3)
SELECT country_name, COUNT(DISTINCT commodity) AS minerals_supplied, ROUND(AVG(value_numeric), 1) AS avg_import_share_pct FROM vw_critical_minerals_summary WHERE record_type='us_import_source_share_pct' AND is_strategic_mineral=TRUE GROUP BY country_name ORDER BY minerals_supplied DESC, avg_import_share_pct DESC LIMIT 15;

-- Q53: Single-supplier concentration alerts (>=50% share of US critical mineral imports)
SELECT commodity, country_name AS dominant_supplier, value_numeric AS supplier_share_pct, net_import_reliance_pct FROM vw_critical_minerals_summary WHERE record_type='us_import_source_share_pct' AND is_strategic_mineral=TRUE AND value_numeric >= 50 ORDER BY value_numeric DESC, net_import_reliance_pct DESC;

-- Q54: Global mine production count by mineral (strategic critical minerals)
SELECT commodity, COUNT(DISTINCT country_name) AS producing_entities, MAX(year) AS latest_year FROM fact_resource_economics WHERE is_strategic_mineral=TRUE AND record_type IN ('production','mine_production') GROUP BY commodity ORDER BY producing_entities DESC LIMIT 20;

-- Q55: 2026-2030 Forecast comparison across models (selected best model per country)
SELECT entity_id, entity_name, model_name, ROUND(backtest_mape_pct, 2) AS mape_pct, ROUND(MAX(CASE WHEN year=2026 THEN point_forecast END), 1) AS fc_2026_bn, ROUND(MAX(CASE WHEN year=2030 THEN point_forecast END), 1) AS fc_2030_bn, ROUND(MAX(CASE WHEN year=2030 THEN upper_95 - lower_95 END), 1) AS width_95_bn FROM fact_forecasts WHERE metric_name='milex_constant_2015_usd_bn' AND is_selected_model=TRUE GROUP BY entity_id, entity_name, model_name, backtest_mape_pct ORDER BY fc_2030_bn DESC;

-- Q56: Forecast model win counts (which algorithm won chronological backtest most often?)
SELECT model_name, COUNT(*) AS entities_won, ROUND(AVG(backtest_mape_pct), 2) AS avg_mape_pct FROM (SELECT DISTINCT entity_id, model_name, backtest_mape_pct FROM fact_forecasts WHERE metric_name='milex_constant_2015_usd_bn' AND is_selected_model=TRUE) GROUP BY model_name ORDER BY entities_won DESC;

-- Q57: India defence industrial scenario trajectory vs official FY2028-29 targets
SELECT metric_name, year, ROUND(point_forecast, 0) AS base_cr, ROUND(lower_80, 0) AS cons_cr, ROUND(upper_80, 0) AS opt_cr FROM fact_forecasts WHERE entity_id='IND' AND metric_name LIKE 'india_%' ORDER BY metric_name, year;

-- Q58: Stress-test scenario comparison for India in Year 5 (2030)
SELECT scenario_label, ROUND(projected_nominal_gdp_usd/1e12, 2) AS gdp_tn, ROUND(projected_milex_nominal_usd/1e9, 1) AS milex_nom_bn, ROUND(projected_milex_real_usd/1e9, 1) AS milex_real_bn, ROUND(real_milex_growth_pct, 2) AS real_growth_pct, ROUND(defence_share_of_gdp_pct, 2) AS def_gdp_pct, ROUND(est_import_cost_impact_usd/1e9, 2) AS imp_impact_bn, affordability_index FROM fact_scenarios WHERE country_iso3='IND' AND projection_step=5 ORDER BY affordability_index DESC;

-- Q59: Top 10 economies most sensitive to Recession vs Baseline affordability (Year 5)
WITH b AS (SELECT country_iso3, country_name, affordability_index AS aff_base FROM fact_scenarios WHERE scenario_id='baseline' AND projection_step=5),
     r AS (SELECT country_iso3, affordability_index AS aff_rec, defence_share_of_gdp_pct AS def_gdp_rec FROM fact_scenarios WHERE scenario_id='recession' AND projection_step=5)
SELECT b.country_iso3, b.country_name, ROUND(b.aff_base, 1) AS base_idx, ROUND(r.aff_rec, 1) AS rec_idx, ROUND(r.aff_rec - b.aff_base, 1) AS drop_pts, ROUND(r.def_gdp_rec, 2) AS def_gdp_rec FROM b JOIN r ON b.country_iso3=r.country_iso3 ORDER BY drop_pts ASC LIMIT 10;

-- Q60: Currency depreciation import-cost impact across top 15 spenders (Year 5)
SELECT country_iso3, country_name, ROUND(est_import_cost_impact_usd/1e9, 2) AS fx_import_impact_bn, ROUND(real_milex_growth_pct, 2) AS real_growth_pct, affordability_index FROM fact_scenarios WHERE scenario_id='currency_depreciation' AND projection_step=5 ORDER BY fx_import_impact_bn DESC LIMIT 15;

-- Q61: Data coverage summary by year (1990-2025)
SELECT year, COUNT(DISTINCT country_iso3) AS milex_countries, SUM(CASE WHEN milex_pct_gdp IS NOT NULL THEN 1 ELSE 0 END) AS pct_gdp_count, SUM(CASE WHEN milex_pct_gov_exp IS NOT NULL THEN 1 ELSE 0 END) AS pct_gov_count, SUM(CASE WHEN public_debt_pct_gdp IS NOT NULL THEN 1 ELSE 0 END) AS debt_count FROM vw_country_year_master GROUP BY year ORDER BY year;

-- Q62: Missing data audit for key fiscal & governance indicators among Top 25 spenders (2025)
SELECT country_iso3, country_name, ROUND(milex_current_usd_bn, 1) AS spend_bn, CASE WHEN public_debt_pct_gdp IS NULL THEN 'MISSING' ELSE 'OK' END AS debt_status, CASE WHEN fiscal_balance_pct_gdp IS NULL THEN 'MISSING' ELSE 'OK' END AS fiscal_status, CASE WHEN gpr_index_mean IS NULL THEN 'MISSING' ELSE 'OK' END AS gpr_status, CASE WHEN political_stability_est IS NULL THEN 'MISSING' ELSE 'OK' END AS wgi_status FROM vw_country_year_master WHERE year=2025 AND annual_spend_rank <= 25 ORDER BY annual_spend_rank;

-- Q63: Regional missing-observation rate for military expenditure (% of country-years)
SELECT c.region_name, COUNT(*) AS total_country_years, SUM(CASE WHEN d.milex_current_usd IS NULL THEN 1 ELSE 0 END) AS missing_milex, ROUND(100.0*SUM(CASE WHEN d.milex_current_usd IS NULL THEN 1 ELSE 0 END)/COUNT(*), 1) AS missing_pct FROM fact_macroeconomics m JOIN dim_country c ON m.country_iso3=c.country_iso3 LEFT JOIN fact_defence_expenditure d ON m.country_iso3=d.country_iso3 AND m.year=d.year WHERE m.year BETWEEN 2000 AND 2025 GROUP BY c.region_name ORDER BY missing_pct DESC;

-- Q64: Automated data quality check log summary
SELECT status, COUNT(*) AS check_count FROM fact_data_quality GROUP BY status ORDER BY status;

-- Q65: Independent scenario reconciliation — verify Fisher real growth equation vs stored column
SELECT scenario_id, year, ROUND(projected_milex_nominal_usd/1e9, 3) AS nom_bn, ROUND(projected_milex_real_usd/1e9, 3) AS real_bn, ROUND(real_milex_growth_pct, 3) AS stored_real_g, ROUND((POWER(projected_milex_real_usd / LAG(projected_milex_real_usd) OVER (PARTITION BY scenario_id ORDER BY projection_step), 1) - 1)*100, 3) AS recomputed_yoy_real_g FROM fact_scenarios WHERE country_iso3='USA' ORDER BY scenario_id, projection_step;
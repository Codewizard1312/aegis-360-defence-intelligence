-- =============================================================================
-- AEGIS 360 — Reusable Grain-Safe Analytical Views & Tableau Data Marts
-- =============================================================================

-- 1. Core Country-Year Strategic Mart (Grain: 1 row per country_iso3, year)
--    Safely left-joins 1:1 grain tables ONLY (NO fan-out!).
CREATE OR REPLACE VIEW vw_country_year_master AS
SELECT
    d.country_iso3,
    c.country_name,
    c.region_code,
    c.region_name,
    c.income_level_name,
    c.latitude,
    c.longitude,
    c.is_focus_country,
    c.is_nato_member,
    c.is_brics_member,
    c.is_g7_member,
    c.is_g20_member,
    d.year,
    dt.decade_label,
    dt.era_label,
    -- Defence spending
    d.milex_current_usd,
    d.milex_current_usd / 1e9 AS milex_current_usd_bn,
    d.milex_constant_2015_usd,
    d.milex_constant_2015_usd / 1e9 AS milex_constant_2015_usd_bn,
    d.milex_current_lcu,
    d.milex_pct_gdp,
    d.milex_pct_gov_exp,
    d.milex_per_capita_usd,
    d.armed_forces_total,
    d.armed_forces_pct_labor,
    d.milex_yoy_nominal_pct,
    d.milex_yoy_real_pct,
    d.global_share_pct,
    -- Macro & fiscal (1:1 grain)
    m.gdp_current_usd,
    m.gdp_current_usd / 1e9 AS gdp_current_usd_bn,
    m.gdp_constant_2015_usd / 1e9 AS gdp_constant_2015_usd_bn,
    m.gdp_growth_pct,
    m.cpi_inflation_pct,
    m.population,
    m.gdp_per_capita_usd,
    m.fx_lcu_per_usd,
    m.public_debt_pct_gdp,
    m.fiscal_balance_pct_gdp,
    m.gov_expense_pct_gdp,
    m.interest_pct_revenue,
    m.gov_revenue_pct_gdp,
    m.trade_pct_gdp,
    m.current_account_pct_gdp,
    m.fx_reserves_usd / 1e9 AS fx_reserves_usd_bn,
    m.energy_imports_net_pct,
    m.energy_use_pcap_kgoe,
    -- SIPRI TIV trade ONLY (filtered to 1:1 grain so never mixed with HS-93)
    t.arms_imports_tiv_usd / 1e6 AS arms_imports_tiv_m,
    t.arms_exports_tiv_usd / 1e6 AS arms_exports_tiv_m,
    t.net_arms_tiv_usd / 1e6 AS net_arms_tiv_m,
    t.arms_import_per_milex,
    -- GPR (1:1 grain)
    g.gpr_index_mean,
    g.gpr_index_max,
    g.gpr_yoy_pct,
    g.gpr_trend_3y_pct,
    -- Governance (1:1 grain)
    v.political_stability_est,
    v.political_stability_sc,
    v.govt_effectiveness_est,
    v.rule_of_law_est,
    v.control_corruption_est,
    v.regulatory_quality_est,
    v.voice_accountability_est,
    v.wgi_composite_est,
    -- Derived rolling & ranking indicators
    AVG(d.milex_constant_2015_usd / 1e9) OVER (
        PARTITION BY d.country_iso3 ORDER BY d.year ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
    ) AS milex_const_bn_ma5,
    DENSE_RANK() OVER (
        PARTITION BY d.year ORDER BY COALESCE(d.milex_current_usd, -1) DESC
    ) AS annual_spend_rank,
    d.data_status
FROM fact_defence_expenditure d
JOIN dim_country c ON d.country_iso3 = c.country_iso3
JOIN dim_date dt ON d.year = dt.year
LEFT JOIN fact_macroeconomics m ON d.country_iso3 = m.country_iso3 AND d.year = m.year
LEFT JOIN fact_defence_trade t ON d.country_iso3 = t.country_iso3 AND d.year = t.year AND t.source_system = 'SIPRI_TIV'
LEFT JOIN fact_geopolitical_risk g ON d.country_iso3 = g.country_iso3 AND d.year = g.year
LEFT JOIN fact_governance v ON d.country_iso3 = v.country_iso3 AND d.year = v.year;

-- 2. Global Annual Summary (Grain: 1 row per year)
CREATE OR REPLACE VIEW vw_global_annual_summary AS
SELECT
    d.year,
    COUNT(DISTINCT CASE WHEN d.milex_current_usd IS NOT NULL THEN d.country_iso3 END) AS reporting_countries,
    COUNT(DISTINCT d.country_iso3) AS total_panel_countries,
    SUM(d.milex_current_usd) / 1e9 AS global_milex_current_bn,
    SUM(d.milex_constant_2015_usd) / 1e9 AS global_milex_const2015_bn,
    SUM(CASE WHEN m.gdp_current_usd IS NOT NULL THEN d.milex_current_usd END) / NULLIF(SUM(CASE WHEN d.milex_current_usd IS NOT NULL THEN m.gdp_current_usd END), 0) * 100.0 AS global_milex_pct_gdp,
    SUM(CASE WHEN c.is_nato_member THEN d.milex_current_usd ELSE 0 END) / 1e9 AS nato_milex_bn,
    SUM(CASE WHEN c.is_brics_member THEN d.milex_current_usd ELSE 0 END) / 1e9 AS brics_milex_bn,
    SUM(CASE WHEN c.is_g7_member THEN d.milex_current_usd ELSE 0 END) / 1e9 AS g7_milex_bn,
    g.gpr_index_mean AS global_gpr_index,
    g.gpr_threats_mean AS global_gpr_threats,
    g.gpr_acts_mean AS global_gpr_acts
FROM fact_defence_expenditure d
JOIN dim_country c ON d.country_iso3 = c.country_iso3
LEFT JOIN fact_macroeconomics m ON d.country_iso3 = m.country_iso3 AND d.year = m.year
LEFT JOIN fact_geopolitical_risk g ON g.country_iso3 = 'WLD' AND g.year = d.year
GROUP BY d.year, g.gpr_index_mean, g.gpr_threats_mean, g.gpr_acts_mean
ORDER BY d.year;

-- 3. Regional Annual Summary (Grain: 1 row per region_code, year)
CREATE OR REPLACE VIEW vw_regional_annual_summary AS
SELECT
    c.region_code,
    c.region_name,
    d.year,
    COUNT(DISTINCT d.country_iso3) AS country_count,
    SUM(d.milex_current_usd) / 1e9 AS regional_milex_current_bn,
    SUM(d.milex_constant_2015_usd) / 1e9 AS regional_milex_const2015_bn,
    AVG(d.milex_pct_gdp) AS avg_milex_pct_gdp,
    SUM(d.milex_current_usd) / NULLIF(SUM(m.gdp_current_usd), 0) * 100.0 AS weighted_milex_pct_gdp,
    SUM(d.global_share_pct) AS regional_global_share_pct
FROM fact_defence_expenditure d
JOIN dim_country c ON d.country_iso3 = c.country_iso3
LEFT JOIN fact_macroeconomics m ON d.country_iso3 = m.country_iso3 AND d.year = m.year
GROUP BY c.region_code, c.region_name, d.year;

-- 4. Defence Trade Comparison (keeps SIPRI_TIV vs UN_COMTRADE_HS93 strictly separated)
CREATE OR REPLACE VIEW vw_arms_trade_comparison AS
SELECT
    t.country_iso3,
    c.country_name,
    c.region_name,
    t.year,
    t.source_system,
    t.arms_imports_tiv_usd / 1e6 AS arms_imports_tiv_m,
    t.arms_exports_tiv_usd / 1e6 AS arms_exports_tiv_m,
    t.net_arms_tiv_usd / 1e6 AS net_arms_tiv_m,
    t.hs93_imports_usd / 1e6 AS hs93_imports_m_usd,
    t.hs93_exports_usd / 1e6 AS hs93_exports_m_usd,
    t.hs93_partner_count,
    t.hs93_top_partner_share,
    t.arms_import_per_milex,
    t.data_status
FROM fact_defence_trade t
LEFT JOIN dim_country c ON t.country_iso3 = c.country_iso3;

-- 5. India Strategic Intelligence Combined View (annual FY aligned)
CREATE OR REPLACE VIEW vw_india_strategic_view AS
SELECT
    b.fiscal_year,
    b.calendar_year,
    b.total_defence_inr_cr,
    b.capital_outlay_inr_cr,
    b.services_revenue_inr_cr,
    b.defence_pensions_inr_cr,
    b.mod_civil_inr_cr,
    b.domestic_cap_earmark_inr_cr,
    b.pct_of_union_budget,
    b.capital_share_pct,
    b.pension_share_pct,
    b.yoy_total_growth_pct AS budget_yoy_pct,
    p.production_total_inr_cr,
    p.dpsu_psu_share_pct,
    p.private_share_pct,
    p.exports_inr_cr,
    p.export_to_prod_ratio_pct,
    p.production_yoy_pct,
    p.exports_yoy_pct,
    d.milex_current_usd / 1e9 AS sipri_milex_usd_bn,
    d.milex_pct_gdp AS sipri_milex_pct_gdp,
    b.data_status AS budget_status,
    p.data_status AS production_status
FROM fact_india_budget b
LEFT JOIN fact_india_production p
    ON b.fiscal_year = p.fiscal_year AND p.data_status != 'policy_target'
LEFT JOIN fact_defence_expenditure d
    ON d.country_iso3 = 'IND' AND d.year = b.calendar_year;

-- 6. Strategic Resource Import Reliance & Supplier Risk View
CREATE OR REPLACE VIEW vw_critical_minerals_summary AS
SELECT
    commodity,
    country_name,
    country_iso3,
    year,
    record_type,
    value_numeric,
    unit,
    is_strategic_mineral,
    net_import_reliance_pct,
    end_use_note,
    data_status
FROM fact_resource_economics
WHERE is_strategic_mineral = TRUE OR record_type IN ('us_net_import_reliance_pct', 'us_import_source_share_pct');

-- 7. Actual vs Forecast Combined Timeline (for Tableau confidence-band chart)
CREATE OR REPLACE VIEW vw_forecast_timeline AS
SELECT
    d.country_iso3 AS entity_id,
    c.country_name AS entity_name,
    d.year,
    'Observed' AS series_type,
    'Observed_US_CPI_Deflated' AS model_name,
    d.milex_constant_2015_usd / 1e9 AS value_bn,
    NULL::DOUBLE AS lower_80,
    NULL::DOUBLE AS upper_80,
    NULL::DOUBLE AS lower_95,
    NULL::DOUBLE AS upper_95,
    NULL::DOUBLE AS backtest_mape_pct,
    TRUE AS is_selected_model
FROM fact_defence_expenditure d
JOIN dim_country c ON d.country_iso3 = c.country_iso3
WHERE d.milex_constant_2015_usd IS NOT NULL
  AND d.country_iso3 IN (SELECT DISTINCT entity_id FROM fact_forecasts WHERE metric_name = 'milex_constant_2015_usd_bn')
UNION ALL
SELECT
    'WLD' AS entity_id,
    'Global Aggregate' AS entity_name,
    year,
    'Observed' AS series_type,
    'Observed_US_CPI_Deflated' AS model_name,
    SUM(milex_constant_2015_usd) / 1e9 AS value_bn,
    NULL::DOUBLE, NULL::DOUBLE, NULL::DOUBLE, NULL::DOUBLE, NULL::DOUBLE,
    TRUE
FROM fact_defence_expenditure
WHERE milex_constant_2015_usd IS NOT NULL AND year BETWEEN 1990 AND 2025
GROUP BY year
UNION ALL
SELECT
    entity_id,
    entity_name,
    year,
    'Forecast' AS series_type,
    model_name,
    point_forecast AS value_bn,
    lower_80, upper_80, lower_95, upper_95,
    backtest_mape_pct,
    is_selected_model
FROM fact_forecasts
WHERE metric_name = 'milex_constant_2015_usd_bn';
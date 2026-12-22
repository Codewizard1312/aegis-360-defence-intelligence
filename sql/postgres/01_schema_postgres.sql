-- Optional PostgreSQL-compatible schema for AEGIS 360
-- =============================================================================
-- AEGIS 360 — DuckDB Dimensional Data Warehouse Schema
-- Database : data/warehouse/aegis360.duckdb
-- Grain documented on every table to prevent fan-out / duplicate aggregations.
-- =============================================================================

-- --------------------------- DIMENSIONS --------------------------------------

-- Grain: 1 row per world region
CREATE TABLE IF NOT EXISTS dim_region (
    region_code        TEXT PRIMARY KEY,
    region_name        TEXT NOT NULL,
    macro_region       TEXT NOT NULL
);

-- Grain: 1 row per ISO-3 country/economy (excludes WB regional aggregates)
CREATE TABLE IF NOT EXISTS dim_country (
    country_iso3       TEXT PRIMARY KEY,
    country_iso2       TEXT,
    country_name       TEXT NOT NULL,
    region_code        TEXT REFERENCES dim_region(region_code),
    region_name        TEXT,
    income_level_code  TEXT,
    income_level_name  TEXT,
    capital_city       TEXT,
    longitude          DOUBLE PRECISION,
    latitude           DOUBLE PRECISION,
    is_focus_country   BOOLEAN DEFAULT FALSE,
    is_nato_member     BOOLEAN DEFAULT FALSE,
    is_brics_member    BOOLEAN DEFAULT FALSE,
    is_g7_member       BOOLEAN DEFAULT FALSE,
    is_g20_member      BOOLEAN DEFAULT FALSE,
    historical_note    TEXT
);

-- Grain: 1 row per calendar year (1990–2035 covering history + forecasts/scenarios)
CREATE TABLE IF NOT EXISTS dim_date (
    year               INTEGER PRIMARY KEY,
    decade_label       TEXT NOT NULL,
    era_label          TEXT NOT NULL,
    is_observed_window BOOLEAN NOT NULL,
    is_forecast_window BOOLEAN NOT NULL,
    india_fy_label     TEXT NOT NULL
);

-- Grain: 1 row per analytical indicator / metric code
CREATE TABLE IF NOT EXISTS dim_indicator (
    indicator_code     TEXT PRIMARY KEY,
    indicator_name     TEXT NOT NULL,
    domain             TEXT NOT NULL,
    unit               TEXT NOT NULL,
    source_id          TEXT NOT NULL,
    measurement_type   TEXT NOT NULL,
    methodology_note   TEXT
);

-- Grain: 1 row per currency code
CREATE TABLE IF NOT EXISTS dim_currency (
    currency_code      TEXT PRIMARY KEY,
    currency_name      TEXT NOT NULL,
    symbol             TEXT,
    is_reserve_anchor  BOOLEAN DEFAULT FALSE
);

-- Grain: 1 row per authoritative data source
CREATE TABLE IF NOT EXISTS dim_source (
    source_id          TEXT PRIMARY KEY,
    source_name        TEXT NOT NULL,
    organization       TEXT NOT NULL,
    url                TEXT NOT NULL,
    license_summary    TEXT NOT NULL,
    update_frequency   TEXT,
    publication_date   TEXT,
    coverage_notes     TEXT
);

-- Grain: 1 row per industry sector
CREATE TABLE IF NOT EXISTS dim_industry (
    industry_id        TEXT PRIMARY KEY,
    industry_name      TEXT NOT NULL,
    domain_group       TEXT NOT NULL
);

-- Grain: 1 row per defence contractor / aggregate entity
CREATE TABLE IF NOT EXISTS dim_company (
    company_id         TEXT PRIMARY KEY,
    company_name       TEXT NOT NULL,
    country_iso3       TEXT,
    industry_id        TEXT REFERENCES dim_industry(industry_id),
    is_aggregate       BOOLEAN DEFAULT FALSE,
    ownership_type     TEXT
);

-- ----------------------------- FACTS -----------------------------------------

-- Grain: 1 row per (country_iso3, year)
CREATE TABLE IF NOT EXISTS fact_defence_expenditure (
    country_iso3            TEXT NOT NULL REFERENCES dim_country(country_iso3),
    year                    INTEGER NOT NULL REFERENCES dim_date(year),
    milex_current_usd       DOUBLE PRECISION,
    milex_constant_2015_usd DOUBLE PRECISION,
    milex_current_lcu       DOUBLE PRECISION,
    milex_pct_gdp           DOUBLE PRECISION,
    milex_pct_gov_exp       DOUBLE PRECISION,
    milex_per_capita_usd    DOUBLE PRECISION,
    armed_forces_total      DOUBLE PRECISION,
    armed_forces_pct_labor  DOUBLE PRECISION,
    milex_yoy_nominal_pct   DOUBLE PRECISION,
    milex_yoy_real_pct      DOUBLE PRECISION,
    global_share_pct        DOUBLE PRECISION,
    data_status             TEXT NOT NULL,
    source_id               TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (country_iso3, year)
CREATE TABLE IF NOT EXISTS fact_macroeconomics (
    country_iso3             TEXT NOT NULL REFERENCES dim_country(country_iso3),
    year                     INTEGER NOT NULL REFERENCES dim_date(year),
    gdp_current_usd          DOUBLE PRECISION,
    gdp_constant_2015_usd    DOUBLE PRECISION,
    gdp_growth_pct           DOUBLE PRECISION,
    gdp_deflator_index       DOUBLE PRECISION,
    cpi_inflation_pct        DOUBLE PRECISION,
    cpi_index_2010           DOUBLE PRECISION,
    population               DOUBLE PRECISION,
    fx_lcu_per_usd           DOUBLE PRECISION,
    public_debt_pct_gdp      DOUBLE PRECISION,
    fiscal_balance_pct_gdp   DOUBLE PRECISION,
    gov_expense_pct_gdp      DOUBLE PRECISION,
    interest_pct_revenue     DOUBLE PRECISION,
    gov_revenue_pct_gdp      DOUBLE PRECISION,
    trade_pct_gdp            DOUBLE PRECISION,
    current_account_pct_gdp  DOUBLE PRECISION,
    fx_reserves_usd          DOUBLE PRECISION,
    energy_imports_net_pct   DOUBLE PRECISION,
    energy_use_pcap_kgoe     DOUBLE PRECISION,
    gdp_per_capita_usd       DOUBLE PRECISION,
    us_cpi_deflator_factor   DOUBLE PRECISION,
    data_status              TEXT NOT NULL,
    source_id                TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (country_iso3, year, source_system)
-- Note: SIPRI TIV (constant 1990 USD index) and UN Comtrade HS-93 (customs USD)
-- are NEVER summed together; source_system distinguishes incompatible methods.
CREATE TABLE IF NOT EXISTS fact_defence_trade (
    country_iso3             TEXT NOT NULL,
    year                     INTEGER NOT NULL,
    source_system            TEXT NOT NULL,
    arms_imports_tiv_usd     DOUBLE PRECISION,
    arms_exports_tiv_usd     DOUBLE PRECISION,
    net_arms_tiv_usd         DOUBLE PRECISION,
    hs93_imports_usd         DOUBLE PRECISION,
    hs93_exports_usd         DOUBLE PRECISION,
    hs93_partner_count       INTEGER,
    hs93_top_partner_share   DOUBLE PRECISION,
    arms_import_per_milex    DOUBLE PRECISION,
    data_status              TEXT NOT NULL,
    source_id                TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year, source_system)
);

-- Grain: 1 row per (company_id, year)
CREATE TABLE IF NOT EXISTS fact_industry_revenue (
    company_id               TEXT NOT NULL REFERENCES dim_company(company_id),
    year                     INTEGER NOT NULL,
    company_name             TEXT NOT NULL,
    country_iso3             TEXT,
    industry_sector          TEXT,
    arms_revenue_usd_bn      DOUBLE PRECISION,
    real_yoy_growth_pct      DOUBLE PRECISION,
    sipri_rank               INTEGER,
    is_aggregate             BOOLEAN DEFAULT FALSE,
    data_status              TEXT NOT NULL,
    source_url               TEXT,
    notes                    TEXT,
    source_id                TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (company_id, year)
);

-- Grain: 1 row per (country_iso3, year) — includes 'WLD' global GPR aggregate
CREATE TABLE IF NOT EXISTS fact_geopolitical_risk (
    country_iso3             TEXT NOT NULL,
    year                     INTEGER NOT NULL,
    gpr_index_mean           DOUBLE PRECISION,
    gpr_index_max            DOUBLE PRECISION,
    gpr_index_min            DOUBLE PRECISION,
    gpr_threats_mean         DOUBLE PRECISION,
    gpr_acts_mean            DOUBLE PRECISION,
    gpr_yoy_pct              DOUBLE PRECISION,
    gpr_trend_3y_pct         DOUBLE PRECISION,
    observations_months      INTEGER,
    data_status              TEXT NOT NULL,
    source_id                TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (country_iso3, year)
CREATE TABLE IF NOT EXISTS fact_governance (
    country_iso3             TEXT NOT NULL REFERENCES dim_country(country_iso3),
    year                     INTEGER NOT NULL REFERENCES dim_date(year),
    political_stability_est  DOUBLE PRECISION,
    political_stability_sc   DOUBLE PRECISION,
    govt_effectiveness_est   DOUBLE PRECISION,
    rule_of_law_est          DOUBLE PRECISION,
    control_corruption_est   DOUBLE PRECISION,
    regulatory_quality_est   DOUBLE PRECISION,
    voice_accountability_est DOUBLE PRECISION,
    wgi_composite_est        DOUBLE PRECISION,
    data_status              TEXT NOT NULL,
    source_id                TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (fiscal_year, budget_stage)
CREATE TABLE IF NOT EXISTS fact_india_budget (
    fiscal_year                 TEXT NOT NULL,
    calendar_year               INTEGER NOT NULL,
    budget_stage                TEXT NOT NULL,
    total_defence_inr_cr        DOUBLE PRECISION,
    capital_outlay_inr_cr       DOUBLE PRECISION,
    services_revenue_inr_cr     DOUBLE PRECISION,
    defence_pensions_inr_cr     DOUBLE PRECISION,
    mod_civil_inr_cr            DOUBLE PRECISION,
    domestic_cap_earmark_inr_cr DOUBLE PRECISION,
    pct_of_union_budget         DOUBLE PRECISION,
    capital_share_pct           DOUBLE PRECISION,
    pension_share_pct           DOUBLE PRECISION,
    yoy_total_growth_pct        DOUBLE PRECISION,
    reporting_basis             TEXT,
    comparable_yoy_pct          DOUBLE PRECISION,
    data_status                 TEXT NOT NULL,
    source_url                  TEXT,
    notes                       TEXT,
    source_id                   TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (fiscal_year, budget_stage)
);

-- Grain: 1 row per (fiscal_year, data_status)
CREATE TABLE IF NOT EXISTS fact_india_production (
    fiscal_year              TEXT NOT NULL,
    calendar_year            INTEGER NOT NULL,
    production_total_inr_cr  DOUBLE PRECISION,
    dpsu_psu_share_pct       DOUBLE PRECISION,
    private_share_pct        DOUBLE PRECISION,
    exports_inr_cr           DOUBLE PRECISION,
    export_dpsu_inr_cr       DOUBLE PRECISION,
    export_private_inr_cr    DOUBLE PRECISION,
    export_to_prod_ratio_pct DOUBLE PRECISION,
    production_yoy_pct       DOUBLE PRECISION,
    exports_yoy_pct          DOUBLE PRECISION,
    data_status              TEXT NOT NULL,
    source_url               TEXT,
    notes                    TEXT,
    source_id                TEXT NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (fiscal_year, data_status)
);

-- Grain: 1 row per (commodity, country_name, record_type, year)
CREATE TABLE IF NOT EXISTS fact_resource_economics (
    commodity                TEXT NOT NULL,
    country_name             TEXT NOT NULL,
    country_iso3             TEXT,
    year                     INTEGER,
    record_type              TEXT NOT NULL,
    value_numeric            DOUBLE PRECISION,
    unit                     TEXT,
    is_strategic_mineral     BOOLEAN DEFAULT FALSE,
    net_import_reliance_pct  DOUBLE PRECISION,
    end_use_note             TEXT,
    data_status              TEXT NOT NULL,
    source_id                TEXT NOT NULL REFERENCES dim_source(source_id)
);

-- Grain: 1 row per (entity_id, metric_name, model_name, year)
CREATE TABLE IF NOT EXISTS fact_forecasts (
    entity_id                TEXT NOT NULL,
    entity_name              TEXT NOT NULL,
    metric_name              TEXT NOT NULL,
    model_name               TEXT NOT NULL,
    year                     INTEGER NOT NULL,
    point_forecast           DOUBLE PRECISION,
    lower_80                 DOUBLE PRECISION,
    upper_80                 DOUBLE PRECISION,
    lower_95                 DOUBLE PRECISION,
    upper_95                 DOUBLE PRECISION,
    backtest_mape_pct        DOUBLE PRECISION,
    backtest_rmse            DOUBLE PRECISION,
    is_selected_model        BOOLEAN DEFAULT FALSE,
    data_status              TEXT NOT NULL,
    PRIMARY KEY (entity_id, metric_name, model_name, year)
);

-- Grain: 1 row per (country_iso3, scenario_id, projection_step)
CREATE TABLE IF NOT EXISTS fact_scenarios (
    country_iso3                 TEXT NOT NULL,
    country_name                 TEXT NOT NULL,
    scenario_id                  TEXT NOT NULL,
    scenario_label               TEXT NOT NULL,
    base_year                    INTEGER NOT NULL,
    year                         INTEGER NOT NULL,
    projection_step              INTEGER NOT NULL,
    projected_nominal_gdp_usd    DOUBLE PRECISION,
    projected_milex_nominal_usd  DOUBLE PRECISION,
    projected_milex_real_usd     DOUBLE PRECISION,
    real_milex_growth_pct        DOUBLE PRECISION,
    defence_share_of_gdp_pct     DOUBLE PRECISION,
    gov_exp_share_pct            DOUBLE PRECISION,
    est_import_cost_impact_usd   DOUBLE PRECISION,
    affordability_index          DOUBLE PRECISION,
    data_status                  TEXT NOT NULL,
    PRIMARY KEY (country_iso3, scenario_id, projection_step)
);

-- Grain: 1 row per (table_name, check_name)
CREATE TABLE IF NOT EXISTS fact_data_quality (
    table_name               TEXT NOT NULL,
    check_name               TEXT NOT NULL,
    metric_value             DOUBLE PRECISION,
    metric_unit              TEXT,
    status                   TEXT NOT NULL,
    details                  TEXT,
    checked_at               TEXT NOT NULL,
    PRIMARY KEY (table_name, check_name)
);
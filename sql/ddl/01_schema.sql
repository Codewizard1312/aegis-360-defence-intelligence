-- =============================================================================
-- AEGIS 360 — DuckDB Dimensional Data Warehouse Schema
-- Database : data/warehouse/aegis360.duckdb
-- Grain documented on every table to prevent fan-out / duplicate aggregations.
-- =============================================================================

-- --------------------------- DIMENSIONS --------------------------------------

-- Grain: 1 row per world region
CREATE OR REPLACE TABLE dim_region (
    region_code        VARCHAR PRIMARY KEY,
    region_name        VARCHAR NOT NULL,
    macro_region       VARCHAR NOT NULL
);

-- Grain: 1 row per ISO-3 country/economy (excludes WB regional aggregates)
CREATE OR REPLACE TABLE dim_country (
    country_iso3       VARCHAR PRIMARY KEY,
    country_iso2       VARCHAR,
    country_name       VARCHAR NOT NULL,
    region_code        VARCHAR REFERENCES dim_region(region_code),
    region_name        VARCHAR,
    income_level_code  VARCHAR,
    income_level_name  VARCHAR,
    capital_city       VARCHAR,
    longitude          DOUBLE,
    latitude           DOUBLE,
    is_focus_country   BOOLEAN DEFAULT FALSE,
    is_nato_member     BOOLEAN DEFAULT FALSE,
    is_brics_member    BOOLEAN DEFAULT FALSE,
    is_g7_member       BOOLEAN DEFAULT FALSE,
    is_g20_member      BOOLEAN DEFAULT FALSE,
    historical_note    VARCHAR
);

-- Grain: 1 row per calendar year (1990–2035 covering history + forecasts/scenarios)
CREATE OR REPLACE TABLE dim_date (
    year               INTEGER PRIMARY KEY,
    decade_label       VARCHAR NOT NULL,
    era_label          VARCHAR NOT NULL,
    is_observed_window BOOLEAN NOT NULL,
    is_forecast_window BOOLEAN NOT NULL,
    india_fy_label     VARCHAR NOT NULL
);

-- Grain: 1 row per analytical indicator / metric code
CREATE OR REPLACE TABLE dim_indicator (
    indicator_code     VARCHAR PRIMARY KEY,
    indicator_name     VARCHAR NOT NULL,
    domain             VARCHAR NOT NULL,
    unit               VARCHAR NOT NULL,
    source_id          VARCHAR NOT NULL,
    measurement_type   VARCHAR NOT NULL,
    methodology_note   VARCHAR
);

-- Grain: 1 row per currency code
CREATE OR REPLACE TABLE dim_currency (
    currency_code      VARCHAR PRIMARY KEY,
    currency_name      VARCHAR NOT NULL,
    symbol             VARCHAR,
    is_reserve_anchor  BOOLEAN DEFAULT FALSE
);

-- Grain: 1 row per authoritative data source
CREATE OR REPLACE TABLE dim_source (
    source_id          VARCHAR PRIMARY KEY,
    source_name        VARCHAR NOT NULL,
    organization       VARCHAR NOT NULL,
    url                VARCHAR NOT NULL,
    license_summary    VARCHAR NOT NULL,
    update_frequency   VARCHAR,
    publication_date   VARCHAR,
    coverage_notes     VARCHAR
);

-- Grain: 1 row per industry sector
CREATE OR REPLACE TABLE dim_industry (
    industry_id        VARCHAR PRIMARY KEY,
    industry_name      VARCHAR NOT NULL,
    domain_group       VARCHAR NOT NULL
);

-- Grain: 1 row per defence contractor / aggregate entity
CREATE OR REPLACE TABLE dim_company (
    company_id         VARCHAR PRIMARY KEY,
    company_name       VARCHAR NOT NULL,
    country_iso3       VARCHAR,
    industry_id        VARCHAR REFERENCES dim_industry(industry_id),
    is_aggregate       BOOLEAN DEFAULT FALSE,
    ownership_type     VARCHAR
);

-- ----------------------------- FACTS -----------------------------------------

-- Grain: 1 row per (country_iso3, year)
CREATE OR REPLACE TABLE fact_defence_expenditure (
    country_iso3            VARCHAR NOT NULL REFERENCES dim_country(country_iso3),
    year                    INTEGER NOT NULL REFERENCES dim_date(year),
    milex_current_usd       DOUBLE,
    milex_constant_2015_usd DOUBLE,
    milex_current_lcu       DOUBLE,
    milex_pct_gdp           DOUBLE,
    milex_pct_gov_exp       DOUBLE,
    milex_per_capita_usd    DOUBLE,
    armed_forces_total      DOUBLE,
    armed_forces_pct_labor  DOUBLE,
    milex_yoy_nominal_pct   DOUBLE,
    milex_yoy_real_pct      DOUBLE,
    global_share_pct        DOUBLE,
    data_status             VARCHAR NOT NULL,
    source_id               VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (country_iso3, year)
CREATE OR REPLACE TABLE fact_macroeconomics (
    country_iso3             VARCHAR NOT NULL REFERENCES dim_country(country_iso3),
    year                     INTEGER NOT NULL REFERENCES dim_date(year),
    gdp_current_usd          DOUBLE,
    gdp_constant_2015_usd    DOUBLE,
    gdp_growth_pct           DOUBLE,
    gdp_deflator_index       DOUBLE,
    cpi_inflation_pct        DOUBLE,
    cpi_index_2010           DOUBLE,
    population               DOUBLE,
    fx_lcu_per_usd           DOUBLE,
    public_debt_pct_gdp      DOUBLE,
    fiscal_balance_pct_gdp   DOUBLE,
    gov_expense_pct_gdp      DOUBLE,
    interest_pct_revenue     DOUBLE,
    gov_revenue_pct_gdp      DOUBLE,
    trade_pct_gdp            DOUBLE,
    current_account_pct_gdp  DOUBLE,
    fx_reserves_usd          DOUBLE,
    energy_imports_net_pct   DOUBLE,
    energy_use_pcap_kgoe     DOUBLE,
    gdp_per_capita_usd       DOUBLE,
    us_cpi_deflator_factor   DOUBLE,
    data_status              VARCHAR NOT NULL,
    source_id                VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (country_iso3, year, source_system)
-- Note: SIPRI TIV (constant 1990 USD index) and UN Comtrade HS-93 (customs USD)
-- are NEVER summed together; source_system distinguishes incompatible methods.
CREATE OR REPLACE TABLE fact_defence_trade (
    country_iso3             VARCHAR NOT NULL,
    year                     INTEGER NOT NULL,
    source_system            VARCHAR NOT NULL,
    arms_imports_tiv_usd     DOUBLE,
    arms_exports_tiv_usd     DOUBLE,
    net_arms_tiv_usd         DOUBLE,
    hs93_imports_usd         DOUBLE,
    hs93_exports_usd         DOUBLE,
    hs93_partner_count       INTEGER,
    hs93_top_partner_share   DOUBLE,
    arms_import_per_milex    DOUBLE,
    data_status              VARCHAR NOT NULL,
    source_id                VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year, source_system)
);

-- Grain: 1 row per (company_id, year)
CREATE OR REPLACE TABLE fact_industry_revenue (
    company_id               VARCHAR NOT NULL REFERENCES dim_company(company_id),
    year                     INTEGER NOT NULL,
    company_name             VARCHAR NOT NULL,
    country_iso3             VARCHAR,
    industry_sector          VARCHAR,
    arms_revenue_usd_bn      DOUBLE,
    real_yoy_growth_pct      DOUBLE,
    sipri_rank               INTEGER,
    is_aggregate             BOOLEAN DEFAULT FALSE,
    data_status              VARCHAR NOT NULL,
    source_url               VARCHAR,
    notes                    VARCHAR,
    source_id                VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (company_id, year)
);

-- Grain: 1 row per (country_iso3, year) — includes 'WLD' global GPR aggregate
CREATE OR REPLACE TABLE fact_geopolitical_risk (
    country_iso3             VARCHAR NOT NULL,
    year                     INTEGER NOT NULL,
    gpr_index_mean           DOUBLE,
    gpr_index_max            DOUBLE,
    gpr_index_min            DOUBLE,
    gpr_threats_mean         DOUBLE,
    gpr_acts_mean            DOUBLE,
    gpr_yoy_pct              DOUBLE,
    gpr_trend_3y_pct         DOUBLE,
    observations_months      INTEGER,
    data_status              VARCHAR NOT NULL,
    source_id                VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (country_iso3, year)
CREATE OR REPLACE TABLE fact_governance (
    country_iso3             VARCHAR NOT NULL REFERENCES dim_country(country_iso3),
    year                     INTEGER NOT NULL REFERENCES dim_date(year),
    political_stability_est  DOUBLE,
    political_stability_sc   DOUBLE,
    govt_effectiveness_est   DOUBLE,
    rule_of_law_est          DOUBLE,
    control_corruption_est   DOUBLE,
    regulatory_quality_est   DOUBLE,
    voice_accountability_est DOUBLE,
    wgi_composite_est        DOUBLE,
    data_status              VARCHAR NOT NULL,
    source_id                VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (country_iso3, year)
);

-- Grain: 1 row per (fiscal_year, budget_stage)
CREATE OR REPLACE TABLE fact_india_budget (
    fiscal_year                 VARCHAR NOT NULL,
    calendar_year               INTEGER NOT NULL,
    budget_stage                VARCHAR NOT NULL,
    total_defence_inr_cr        DOUBLE,
    capital_outlay_inr_cr       DOUBLE,
    services_revenue_inr_cr     DOUBLE,
    defence_pensions_inr_cr     DOUBLE,
    mod_civil_inr_cr            DOUBLE,
    domestic_cap_earmark_inr_cr DOUBLE,
    pct_of_union_budget         DOUBLE,
    capital_share_pct           DOUBLE,
    pension_share_pct           DOUBLE,
    yoy_total_growth_pct        DOUBLE,
    reporting_basis             VARCHAR,
    comparable_yoy_pct          DOUBLE,
    data_status                 VARCHAR NOT NULL,
    source_url                  VARCHAR,
    notes                       VARCHAR,
    source_id                   VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (fiscal_year, budget_stage)
);

-- Grain: 1 row per (fiscal_year, data_status)
CREATE OR REPLACE TABLE fact_india_production (
    fiscal_year              VARCHAR NOT NULL,
    calendar_year            INTEGER NOT NULL,
    production_total_inr_cr  DOUBLE,
    dpsu_psu_share_pct       DOUBLE,
    private_share_pct        DOUBLE,
    exports_inr_cr           DOUBLE,
    export_dpsu_inr_cr       DOUBLE,
    export_private_inr_cr    DOUBLE,
    export_to_prod_ratio_pct DOUBLE,
    production_yoy_pct       DOUBLE,
    exports_yoy_pct          DOUBLE,
    data_status              VARCHAR NOT NULL,
    source_url               VARCHAR,
    notes                    VARCHAR,
    source_id                VARCHAR NOT NULL REFERENCES dim_source(source_id),
    PRIMARY KEY (fiscal_year, data_status)
);

-- Grain: 1 row per (commodity, country_name, record_type, year)
CREATE OR REPLACE TABLE fact_resource_economics (
    commodity                VARCHAR NOT NULL,
    country_name             VARCHAR NOT NULL,
    country_iso3             VARCHAR,
    year                     INTEGER,
    record_type              VARCHAR NOT NULL,
    value_numeric            DOUBLE,
    unit                     VARCHAR,
    is_strategic_mineral     BOOLEAN DEFAULT FALSE,
    net_import_reliance_pct  DOUBLE,
    end_use_note             VARCHAR,
    data_status              VARCHAR NOT NULL,
    source_id                VARCHAR NOT NULL REFERENCES dim_source(source_id)
);

-- Grain: 1 row per (entity_id, metric_name, model_name, year)
CREATE OR REPLACE TABLE fact_forecasts (
    entity_id                VARCHAR NOT NULL,
    entity_name              VARCHAR NOT NULL,
    metric_name              VARCHAR NOT NULL,
    model_name               VARCHAR NOT NULL,
    year                     INTEGER NOT NULL,
    point_forecast           DOUBLE,
    lower_80                 DOUBLE,
    upper_80                 DOUBLE,
    lower_95                 DOUBLE,
    upper_95                 DOUBLE,
    backtest_mape_pct        DOUBLE,
    backtest_rmse            DOUBLE,
    is_selected_model        BOOLEAN DEFAULT FALSE,
    data_status              VARCHAR NOT NULL,
    PRIMARY KEY (entity_id, metric_name, model_name, year)
);

-- Grain: 1 row per (country_iso3, scenario_id, projection_step)
CREATE OR REPLACE TABLE fact_scenarios (
    country_iso3                 VARCHAR NOT NULL,
    country_name                 VARCHAR NOT NULL,
    scenario_id                  VARCHAR NOT NULL,
    scenario_label               VARCHAR NOT NULL,
    base_year                    INTEGER NOT NULL,
    year                         INTEGER NOT NULL,
    projection_step              INTEGER NOT NULL,
    projected_nominal_gdp_usd    DOUBLE,
    projected_milex_nominal_usd  DOUBLE,
    projected_milex_real_usd     DOUBLE,
    real_milex_growth_pct        DOUBLE,
    defence_share_of_gdp_pct     DOUBLE,
    gov_exp_share_pct            DOUBLE,
    est_import_cost_impact_usd   DOUBLE,
    affordability_index          DOUBLE,
    data_status                  VARCHAR NOT NULL,
    PRIMARY KEY (country_iso3, scenario_id, projection_step)
);

-- Grain: 1 row per (table_name, check_name)
CREATE OR REPLACE TABLE fact_data_quality (
    table_name               VARCHAR NOT NULL,
    check_name               VARCHAR NOT NULL,
    metric_value             DOUBLE,
    metric_unit              VARCHAR,
    status                   VARCHAR NOT NULL,
    details                  VARCHAR,
    checked_at               VARCHAR NOT NULL,
    PRIMARY KEY (table_name, check_name)
);
"""90 Pure-Tableau-Syntax Calculated Fields Mapped to Exact Owning Datasources (V2).

Fixes V1 defects:
- Eliminates ALL 13 SQL NULLIF() calls (invalid in Tableau) -> IF ZN(x)=0 THEN NULL ELSE ... END
- Attaches every calculation strictly to its owning datasource (`owner_ds`) so zero red '!' field errors occur.

Tuple format:
(caption, internal_name, formula, datatype, role, fmt, domain, kind, desc, owner_ds)
"""

from __future__ import annotations

M = "aegis_country_year_master"
IB = "aegis_india_budget"
IP = "aegis_india_production"
AT = "aegis_arms_trade"
GP = "aegis_gpr_panel"
RK = "aegis_risk_scores"
SC = "aegis_stress_scenarios"
FC = "aegis_forecast_timeline"
DQ = "aegis_data_quality"

CALCULATED_FIELDS = [
    # --- Dynamic Parameters & Metric Selection (Master) ---
    ("Selected Metric Value", "[Calc_Selected_Metric]", "CASE [Parameters].[Param_Metric] WHEN 'Spend (USD Bn)' THEN SUM([milex_current_usd_bn]) WHEN 'Real Spend (2015 USD Bn)' THEN SUM([milex_constant_2015_usd_bn]) WHEN 'Share of GDP (%)' THEN AVG([milex_pct_gdp]) WHEN 'Share of Govt Exp (%)' THEN AVG([milex_pct_gov_exp]) WHEN 'Per Capita (USD)' THEN AVG([milex_per_capita_usd]) ELSE SUM([milex_current_usd_bn]) END", "real", "measure", "#,##0.00", "Dynamic Selectors", "Parameter Calc", "Switches primary KPI across 5 defence expenditure metrics.", M),
    ("Dynamic Dashboard Subtitle", "[Calc_Dynamic_Subtitle]", "'Focus Year: ' + STR([Parameters].[Param_Year]) + '  |  Metric: ' + [Parameters].[Param_Metric] + '  |  Top-N: ' + STR([Parameters].[Param_TopN])", "string", "dimension", "", "Dynamic Selectors", "Dynamic Title", "Dynamic contextual banner header.", M),
    ("Top-N Country Filter Flag", "[Calc_TopN_Flag]", "RANK(SUM([milex_current_usd_bn]), 'desc') <= [Parameters].[Param_TopN]", "boolean", "dimension", "", "Dynamic Selectors", "Table Calc", "Filters views to dynamic Top-N countries.", M),
    ("Comparison Country Group", "[Calc_Compare_Group]", "IF [country_name] = [Parameters].[Param_Country_A] THEN 'Primary: ' + [country_name] ELSEIF [country_name] = [Parameters].[Param_Country_B] THEN 'Benchmark: ' + [country_name] ELSE 'Rest of World' END", "string", "dimension", "", "Dynamic Selectors", "Parameter Calc", "Highlights Country A vs Country B.", M),
    ("Is Selected Year", "[Calc_Is_Selected_Year]", "[year] = [Parameters].[Param_Year]", "boolean", "dimension", "", "Dynamic Selectors", "Filter", "Matches parameter year.", M),

    # --- Core Defence Expenditure KPIs (Master) ---
    ("Total Spend (USD Bn)", "[Calc_Total_Spend_Bn]", "SUM([milex_current_usd_bn])", "real", "measure", "$#,##0.0\"B\"", "Defence Spending", "Aggregate", "Nominal military expenditure in USD billions.", M),
    ("Total Real Spend (2015 USD Bn)", "[Calc_Real_Spend_Bn]", "SUM([milex_constant_2015_usd_bn])", "real", "measure", "$#,##0.0\"B\"", "Defence Spending", "Aggregate", "US-CPI/GDP-deflator chained constant 2015 USD billions.", M),
    ("Global Total Spend (FIXED)", "[Calc_Global_Total_FIXED]", "{FIXED [year] : SUM([milex_current_usd_bn])}", "real", "measure", "$#,##0.0\"B\"", "Defence Spending", "LOD FIXED", "Total global spend per year ignoring country filter.", M),
    ("Global Real Spend (FIXED)", "[Calc_Global_Real_FIXED]", "{FIXED [year] : SUM([milex_constant_2015_usd_bn])}", "real", "measure", "$#,##0.0\"B\"", "Defence Spending", "LOD FIXED", "Global real spend per year ignoring filters.", M),
    ("Country Global Share % (LOD)", "[Calc_Country_Global_Share_LOD]", "IF SUM({FIXED [year] : SUM([milex_current_usd_bn])}) = 0 THEN NULL ELSE SUM([milex_current_usd_bn]) / SUM({FIXED [year] : SUM([milex_current_usd_bn])}) END", "real", "measure", "0.00%", "Defence Spending", "LOD FIXED", "Country share of annual global defence spending.", M),
    ("Regional Total Spend (FIXED)", "[Calc_Regional_Total_FIXED]", "{FIXED [region_name], [year] : SUM([milex_current_usd_bn])}", "real", "measure", "$#,##0.0\"B\"", "Defence Spending", "LOD FIXED", "Region-year total independent of country selection.", M),
    ("Share Within Region %", "[Calc_Share_In_Region]", "IF SUM({FIXED [region_name], [year] : SUM([milex_current_usd_bn])}) = 0 THEN NULL ELSE SUM([milex_current_usd_bn]) / SUM({FIXED [region_name], [year] : SUM([milex_current_usd_bn])}) END", "real", "measure", "0.0%", "Defence Spending", "LOD FIXED", "Country share inside its World Bank region.", M),
    ("Global Avg % GDP (EXCLUDE)", "[Calc_Global_Avg_GDP_EXCL]", "{EXCLUDE [country_name] : AVG([milex_pct_gdp])}", "real", "measure", "0.00\"%\"", "Defence Spending", "LOD EXCLUDE", "Peer benchmark excluding country grain.", M),
    ("Country Peak Real Spend (INCLUDE)", "[Calc_Country_Peak_INCL]", "{INCLUDE [country_name] : MAX([milex_constant_2015_usd_bn])}", "real", "measure", "$#,##0.0\"B\"", "Defence Spending", "LOD INCLUDE", "Includes country grain for peak comparison.", M),
    ("Weighted Regional % GDP", "[Calc_Wtd_Pct_GDP]", "IF ZN(SUM([gdp_current_usd_bn])) = 0 THEN NULL ELSE (SUM([milex_current_usd_bn]) / SUM([gdp_current_usd_bn])) * 100 END", "real", "measure", "0.00\"%\"", "Defence Spending", "Ratio", "GDP-weighted aggregate defence burden.", M),
    ("Unweighted Avg % GDP", "[Calc_Avg_Pct_GDP]", "AVG([milex_pct_gdp])", "real", "measure", "0.00\"%\"", "Defence Spending", "Aggregate", "Simple mean of defence share of GDP.", M),
    ("Defence % Govt Exp Avg", "[Calc_Avg_Pct_Gov]", "AVG([milex_pct_gov_exp])", "real", "measure", "0.0\"%\"", "Fiscal Burden", "Aggregate", "Average share of general govt expenditure.", M),
    ("Spend Per Capita (USD)", "[Calc_Spend_Per_Capita]", "AVG([milex_per_capita_usd])", "real", "measure", "$#,##0", "Defence Spending", "Aggregate", "Military expenditure per resident (USD).", M),
    ("Weighted Per Capita (USD)", "[Calc_Wtd_Per_Capita]", "IF ZN(SUM([population])) = 0 THEN NULL ELSE SUM([milex_current_usd]) / SUM([population]) END", "real", "measure", "$#,##0", "Defence Spending", "Ratio", "Population-weighted per capita spending.", M),
    ("Spending Rank (Annual)", "[Calc_Annual_Rank]", "RANK(SUM([milex_current_usd_bn]), 'desc')", "integer", "measure", "#,##0", "Defence Spending", "Table Calc", "Dynamic rank by current USD spending.", M),
    ("Running Cumulative Share %", "[Calc_Pareto_Cum_Pct]", "IF ZN(TOTAL(SUM([milex_current_usd_bn]))) = 0 THEN NULL ELSE RUNNING_SUM(SUM([milex_current_usd_bn])) / TOTAL(SUM([milex_current_usd_bn])) END", "real", "measure", "0.0%", "Concentration", "Table Calc", "Pareto cumulative share of global spend.", M),
    ("Global HHI Contribution", "[Calc_HHI_Term]", "IF ZN(SUM({FIXED [year] : SUM([milex_current_usd_bn])})) = 0 THEN NULL ELSE POWER((SUM([milex_current_usd_bn]) / SUM({FIXED [year] : SUM([milex_current_usd_bn])})) * 100, 2) END", "real", "measure", "#,##0.0", "Concentration", "LOD FIXED", "Summed across countries equals Spending HHI.", M),
    ("Top 5 Share Flag", "[Calc_Is_Top5]", "RANK(SUM([milex_current_usd_bn]), 'desc') <= 5", "boolean", "dimension", "", "Concentration", "Table Calc", "Identifies Top 5 global spenders.", M),
    ("Top 10 Share Flag", "[Calc_Is_Top10]", "RANK(SUM([milex_current_usd_bn]), 'desc') <= 10", "boolean", "dimension", "", "Concentration", "Table Calc", "Identifies Top 10 global spenders.", M),

    # --- Growth, Momentum & Purchasing Power KPIs (Master) ---
    ("YoY Nominal Growth % (Table)", "[Calc_YoY_Nom_TC]", "IF ZN(ABS(LOOKUP(SUM([milex_current_usd_bn]), -1))) = 0 THEN NULL ELSE (SUM([milex_current_usd_bn]) - LOOKUP(SUM([milex_current_usd_bn]), -1)) / ABS(LOOKUP(SUM([milex_current_usd_bn]), -1)) END", "real", "measure", "+0.0%;-0.0%", "Growth & Momentum", "Table Calc", "Year-over-year nominal USD growth.", M),
    ("YoY Real Growth % (Table)", "[Calc_YoY_Real_TC]", "IF ZN(ABS(LOOKUP(SUM([milex_constant_2015_usd_bn]), -1))) = 0 THEN NULL ELSE (SUM([milex_constant_2015_usd_bn]) - LOOKUP(SUM([milex_constant_2015_usd_bn]), -1)) / ABS(LOOKUP(SUM([milex_constant_2015_usd_bn]), -1)) END", "real", "measure", "+0.0%;-0.0%", "Growth & Momentum", "Table Calc", "Year-over-year real 2015 USD growth.", M),
    ("Inflation Erosion Gap (pp)", "[Calc_Inflation_Gap_pp]", "AVG([milex_yoy_nominal_pct]) - AVG([milex_yoy_real_pct])", "real", "measure", "0.00\" pp\"", "Growth & Momentum", "Derived", "Gap between nominal and US-CPI deflated growth.", M),
    ("Real Spend 3Y Moving Avg", "[Calc_MA3_Real]", "WINDOW_AVG(SUM([milex_constant_2015_usd_bn]), -2, 0)", "real", "measure", "$#,##0.0\"B\"", "Growth & Momentum", "Table Calc", "3-year trailing moving average.", M),
    ("Real Spend 5Y Moving Avg", "[Calc_MA5_Real]", "WINDOW_AVG(SUM([milex_constant_2015_usd_bn]), -4, 0)", "real", "measure", "$#,##0.0\"B\"", "Growth & Momentum", "Table Calc", "5-year trailing moving average.", M),
    ("Indexed Real Spend (Base=100)", "[Calc_Indexed_100]", "IF ZN(LOOKUP(SUM([milex_constant_2015_usd_bn]), FIRST())) = 0 THEN NULL ELSE (SUM([milex_constant_2015_usd_bn]) / LOOKUP(SUM([milex_constant_2015_usd_bn]), FIRST())) * 100 END", "real", "measure", "0.0", "Growth & Momentum", "Table Calc", "Indexes selected start year to 100.", M),
    ("Spending Volatility (StdDev)", "[Calc_Spend_Vol]", "WINDOW_STDEV(AVG([milex_yoy_real_pct]))", "real", "measure", "0.0\"%\"", "Growth & Momentum", "Table Calc", "Dispersion of real YoY spending growth.", M),
    ("Spend vs GDP Growth Spread", "[Calc_Def_GDP_Growth_Spread]", "AVG([milex_yoy_real_pct]) - AVG([gdp_growth_pct])", "real", "measure", "+0.0;-0.0", "Growth & Momentum", "Derived", "Positive = defence outpacing real GDP.", M),
    ("Country Real Spend vs Peak %", "[Calc_Pct_Of_Peak]", "IF ZN(SUM({FIXED [country_iso3] : MAX([milex_constant_2015_usd_bn])})) = 0 THEN NULL ELSE SUM([milex_constant_2015_usd_bn]) / SUM({FIXED [country_iso3] : MAX([milex_constant_2015_usd_bn])}) END", "real", "measure", "0.0%", "Growth & Momentum", "LOD FIXED", "Current real spend relative to historical peak.", M),
    ("Defence Spend Delta ($ Bn)", "[Calc_YoY_Dollar_Delta]", "SUM([milex_current_usd_bn]) - LOOKUP(SUM([milex_current_usd_bn]), -1)", "real", "measure", "+$#,##0.0\"B\";-$#,##0.0\"B\"", "Growth & Momentum", "Table Calc", "Absolute USD billion change vs prior year.", M),
    ("GDP Share Delta (pp YoY)", "[Calc_PctGDP_Delta]", "AVG([milex_pct_gdp]) - LOOKUP(AVG([milex_pct_gdp]), -1)", "real", "measure", "+0.00;-0.00", "Growth & Momentum", "Table Calc", "Annual percentage-point shift in GDP share.", M),

    # --- Alliance & Bloc Indicators (Master) ---
    ("Strategic Bloc Label", "[Calc_Strategic_Bloc]", "IF [is_nato_member] THEN 'NATO Ally' ELSEIF [is_brics_member] THEN 'BRICS+ Member' ELSE 'Non-Aligned / Other' END", "string", "dimension", "", "Geopolitics", "Grouping", "Primary analytical bloc tag (non-overlapping priority).", M),
    ("NATO 2% Guideline Met", "[Calc_NATO_2Pct_Status]", "IF NOT [is_nato_member] THEN 'Non-NATO' ELSEIF [milex_pct_gdp] >= 2.0 THEN 'Meets >=2% GDP' ELSEIF [milex_pct_gdp] >= 1.5 THEN 'Approaching (1.5-2%)' ELSE 'Below 1.5% GDP' END", "string", "dimension", "", "Geopolitics", "Threshold", "Evaluates NATO 2% GDP guideline.", M),
    ("NATO 2% Gap (pp)", "[Calc_NATO_2Pct_Gap]", "IF ATTR([is_nato_member]) THEN AVG([milex_pct_gdp]) - 2.0 ELSE NULL END", "real", "measure", "+0.00;-0.00", "Geopolitics", "Derived", "Surplus/deficit vs NATO 2% benchmark.", M),
    ("G7 Membership Label", "[Calc_G7_Label]", "IF [is_g7_member] THEN 'G7' ELSE 'Non-G7' END", "string", "dimension", "", "Geopolitics", "Grouping", "G7 indicator.", M),
    ("G20 Membership Label", "[Calc_G20_Label]", "IF [is_g20_member] THEN 'G20' ELSE 'Non-G20' END", "string", "dimension", "", "Geopolitics", "Grouping", "G20 indicator.", M),

    # --- Fiscal Pressure & Macroeconomic Resilience KPIs (Master) ---
    ("Fiscal Balance % GDP", "[Calc_Fiscal_Bal]", "AVG([fiscal_balance_pct_gdp])", "real", "measure", "+0.0%;-0.0%", "Fiscal Burden", "Aggregate", "Negative values represent fiscal deficit.", M),
    ("Public Debt % GDP", "[Calc_Debt_GDP]", "AVG([public_debt_pct_gdp])", "real", "measure", "0.0\"%\"", "Fiscal Burden", "Aggregate", "Central govt gross debt stock / GDP.", M),
    ("Interest / Revenue %", "[Calc_Interest_Rev]", "AVG([interest_pct_revenue])", "real", "measure", "0.0\"%\"", "Fiscal Burden", "Aggregate", "Share of govt revenue spent on debt interest.", M),
    ("CPI Inflation %", "[Calc_CPI_Infl]", "AVG([cpi_inflation_pct])", "real", "measure", "0.0\"%\"", "Macroeconomics", "Aggregate", "Consumer price inflation (annual %).", M),
    ("Real GDP Growth %", "[Calc_GDP_Growth]", "AVG([gdp_growth_pct])", "real", "measure", "+0.0%;-0.0%", "Macroeconomics", "Aggregate", "Annual real GDP growth.", M),
    ("FX Reserves (USD Bn)", "[Calc_FX_Reserves]", "SUM([fx_reserves_usd_bn])", "real", "measure", "$#,##0\"B\"", "Macroeconomics", "Aggregate", "Total foreign exchange & gold reserves.", M),
    ("Def Spend to Reserves Ratio", "[Calc_Def_Reserves_Ratio]", "IF ZN(SUM([fx_reserves_usd_bn])) = 0 THEN NULL ELSE SUM([milex_current_usd_bn]) / SUM([fx_reserves_usd_bn]) END", "real", "measure", "0.00", "Fiscal Burden", "Ratio", "Annual defence spend relative to FX buffer.", M),
    ("Dual Fiscal Pressure Flag", "[Calc_Dual_Fiscal_Flag]", "IF AVG([public_debt_pct_gdp]) > 80 AND AVG([milex_pct_gdp]) > 2.5 THEN 'High Dual Pressure' ELSEIF AVG([public_debt_pct_gdp]) > 60 OR AVG([milex_pct_gdp]) > 2.5 THEN 'Moderate Pressure' ELSE 'Lower Pressure' END", "string", "dimension", "", "Fiscal Burden", "Threshold", "Flags high debt + high defence share.", M),
    ("Energy Import Dependency %", "[Calc_Energy_Imp_Pct]", "AVG([energy_imports_net_pct])", "real", "measure", "+0.0%;-0.0%", "Resources", "Aggregate", "Negative = net energy exporter.", M),
    ("Energy Exporter Status", "[Calc_Energy_Status]", "IF [energy_imports_net_pct] < 0 THEN 'Net Exporter' ELSEIF [energy_imports_net_pct] < 30 THEN 'Low Dependency' ELSEIF [energy_imports_net_pct] < 60 THEN 'Moderate Dependency' ELSE 'High Import Reliance' END", "string", "dimension", "", "Resources", "Threshold", "Categorizes net energy import reliance.", M),
    ("Macro Trade Openness % GDP", "[Calc_Trade_Openness]", "AVG([trade_pct_gdp])", "real", "measure", "0.0\"%\"", "Macroeconomics", "Aggregate", "Total goods & services trade as % of GDP.", M),
    ("GDP Per Capita (USD)", "[Calc_GDP_Per_Capita]", "AVG([gdp_per_capita_usd])", "real", "measure", "$#,##0", "Macroeconomics", "Aggregate", "Nominal GDP per capita.", M),
    ("Defence Burden Tier", "[Calc_Burden_Tier]", "IF [milex_pct_gdp] >= 4.0 THEN 'Very High (>=4%)' ELSEIF [milex_pct_gdp] >= 2.5 THEN 'Elevated (2.5-4%)' ELSEIF [milex_pct_gdp] >= 1.5 THEN 'Moderate (1.5-2.5%)' ELSE 'Low (<1.5%)' END", "string", "dimension", "", "Defence Spending", "Threshold", "Categorical GDP-share tier.", M),
    ("Defence Spend per $1k GDP", "[Calc_Spend_Per_1k_GDP]", "IF ZN(SUM([gdp_current_usd_bn])) = 0 THEN NULL ELSE (SUM([milex_current_usd_bn]) / SUM([gdp_current_usd_bn])) * 1000 END", "real", "measure", "$0.00", "Defence Spending", "Ratio", "Defence dollars per $1,000 of GDP.", M),
    ("Armed Forces Personnel (K)", "[Calc_Forces_K]", "SUM([armed_forces_total]) / 1000", "real", "measure", "#,##0\"K\"", "Defence Spending", "Aggregate", "Total active/paramilitary personnel (IISS via WB).", M),
    ("Spend Per Personnel (USD K)", "[Calc_Spend_Per_Soldier]", "IF ZN(SUM([armed_forces_total])) = 0 THEN NULL ELSE (SUM([milex_current_usd]) / SUM([armed_forces_total])) / 1000 END", "real", "measure", "$#,##0\"K\"", "Defence Spending", "Ratio", "Capital/cost intensity proxy (NOT capability).", M),

    # --- Arms Trade & Dependency KPIs (aegis_arms_trade) ---
    ("Arms Imports TIV (M USD)", "[Calc_Arms_Imp_TIV]", "SUM([arms_imports_tiv_m])", "real", "measure", "#,##0\"M\"", "Arms Trade", "Aggregate", "SIPRI TIV volume index (constant 1990 USD).", AT),
    ("Arms Exports TIV (M USD)", "[Calc_Arms_Exp_TIV]", "SUM([arms_exports_tiv_m])", "real", "measure", "#,##0\"M\"", "Arms Trade", "Aggregate", "SIPRI TIV volume index (constant 1990 USD).", AT),
    ("Net Arms TIV Balance (M)", "[Calc_Net_TIV]", "SUM([net_arms_tiv_m])", "real", "measure", "+#,##0\"M\";-#,##0\"M\"", "Arms Trade", "Aggregate", "Exports minus imports (TIV units).", AT),
    ("Arms Exporter Role", "[Calc_Trade_Role]", "IF SUM([arms_exports_tiv_m]) > SUM([arms_imports_tiv_m]) THEN 'Net Exporter' ELSEIF SUM([arms_imports_tiv_m]) > 0 THEN 'Net Importer' ELSE 'Minimal/No TIV' END", "string", "dimension", "", "Arms Trade", "Derived", "Classifies net trade balance in TIV.", AT),
    ("Import Dependency Ratio %", "[Calc_Imp_Dep_Ratio]", "AVG([arms_import_per_milex])", "real", "measure", "0.0\"%\"", "Arms Trade", "Aggregate", "SIPRI TIV imports relative to milex USD (proxy).", AT),
    ("Global Export Share % (TIV)", "[Calc_Exp_Global_Share]", "IF ZN(TOTAL(SUM([arms_exports_tiv_m]))) = 0 THEN NULL ELSE SUM([arms_exports_tiv_m]) / TOTAL(SUM([arms_exports_tiv_m])) END", "real", "measure", "0.00%", "Arms Trade", "Table Calc", "Country share of global TIV exports.", AT),
    ("Top Partner Share % (HS-93)", "[Calc_HS93_Top_Partner]", "AVG([hs93_top_partner_share])", "real", "measure", "0.0\"%\"", "Arms Trade", "Aggregate", "UN Comtrade customs import concentration.", AT),
    ("Cumulative TIV Imports", "[Calc_Cum_TIV_Imp]", "RUNNING_SUM(SUM([arms_imports_tiv_m]))", "real", "measure", "#,##0\"M\"", "Arms Trade", "Table Calc", "Running total of TIV imports.", AT),

    # --- Geopolitical Risk & Governance KPIs ---
    ("GPR Index Mean", "[Calc_GPR_Mean]", "AVG([gpr_index_mean])", "real", "measure", "0.00", "Geopolitical Risk", "Aggregate", "Annual mean Caldara-Iacoviello GPR index.", GP),
    ("GPR Spike Intensity", "[Calc_GPR_Spike]", "IF ZN(AVG([gpr_index_mean])) = 0 THEN NULL ELSE MAX([gpr_index_max]) / AVG([gpr_index_mean]) END", "real", "measure", "0.00\"x\"", "Geopolitical Risk", "Ratio", "Peak month relative to annual average.", GP),
    ("GPR 3Y Trend %", "[Calc_GPR_3Y_Trend]", "AVG([gpr_trend_3y_pct])", "real", "measure", "+0.0%;-0.0%", "Geopolitical Risk", "Aggregate", "3-year change in geopolitical risk index.", GP),
    ("Political Stability (WGI)", "[Calc_WGI_PV]", "AVG([political_stability_est])", "real", "measure", "+0.00;-0.00", "Governance", "Aggregate", "WGI estimate (-2.5 unstable to +2.5 stable).", M),
    ("WGI Composite Governance", "[Calc_WGI_Comp]", "AVG([wgi_composite_est])", "real", "measure", "+0.00;-0.00", "Governance", "Aggregate", "Mean of all 6 WGI governance estimates.", M),
    ("WGI Stability Band", "[Calc_WGI_Band]", "IF [political_stability_est] >= 0.5 THEN 'High Stability' ELSEIF [political_stability_est] >= -0.25 THEN 'Moderate' ELSE 'Lower Stability' END", "string", "dimension", "", "Governance", "Threshold", "Governance stability band.", M),

    # --- India Strategic KPIs (owning India datasources!) ---
    ("India Capital Ratio %", "[Calc_IND_Cap_Ratio]", "IF ZN(SUM([total_defence_inr_cr])) = 0 THEN NULL ELSE (SUM([capital_outlay_inr_cr]) / SUM([total_defence_inr_cr])) * 100 END", "real", "measure", "0.0\"%\"", "India Intelligence", "Ratio", "Capital modernisation share of MoD budget.", IB),
    ("India Pension Ratio %", "[Calc_IND_Pen_Ratio]", "IF ZN(SUM([total_defence_inr_cr])) = 0 THEN NULL ELSE (SUM([defence_pensions_inr_cr]) / SUM([total_defence_inr_cr])) * 100 END", "real", "measure", "0.0\"%\"", "India Intelligence", "Ratio", "Defence pensions share of MoD budget.", IB),
    ("India Rev + Pension Share %", "[Calc_IND_Fixed_Share]", "IF ZN(SUM([total_defence_inr_cr])) = 0 THEN NULL ELSE ((SUM([services_revenue_inr_cr]) + SUM([defence_pensions_inr_cr])) / SUM([total_defence_inr_cr])) * 100 END", "real", "measure", "0.0\"%\"", "India Intelligence", "Ratio", "Fixed/committed expenditure share.", IB),
    ("India Domestic Cap %", "[Calc_IND_Dom_Cap_Pct]", "IF ZN(SUM([capital_outlay_inr_cr])) = 0 THEN NULL ELSE (SUM([domestic_cap_earmark_inr_cr]) / SUM([capital_outlay_inr_cr])) * 100 END", "real", "measure", "0.0\"%\"", "India Intelligence", "Ratio", "Aatmanirbhar domestic procurement earmark %.", IB),
    ("India Export-to-Production %", "[Calc_IND_Exp_Prod_Pct]", "IF ZN(SUM([production_total_inr_cr])) = 0 THEN NULL ELSE (SUM([exports_inr_cr]) / SUM([production_total_inr_cr])) * 100 END", "real", "measure", "0.0\"%\"", "India Intelligence", "Ratio", "Share of domestic output exported.", IP),
    ("India Target Production Gap", "[Calc_IND_Prod_Target_Gap]", "300000 - SUM([production_total_inr_cr])", "real", "measure", "₹#,##0\" Cr\"", "India Intelligence", "Derived", "Gap to official FY2028-29 ₹3L Cr target.", IP),
    ("India Target Export Gap", "[Calc_IND_Exp_Target_Gap]", "50000 - SUM([exports_inr_cr])", "real", "measure", "₹#,##0\" Cr\"", "India Intelligence", "Derived", "Gap to official FY2028-29 ₹50K Cr target.", IP),
    ("India Budget (Lakh Crore)", "[Calc_IND_Budget_Lakh_Cr]", "SUM([total_defence_inr_cr]) / 100000", "real", "measure", "₹0.00\" L Cr\"", "India Intelligence", "Unit Scale", "Converts ₹ crore to ₹ lakh crore.", IB),

    # --- Risk Composite & Stress-Test Interactive Simulator KPIs ---
    ("Composite Risk Score (Balanced)", "[Calc_Risk_Balanced]", "AVG([risk_balanced])", "real", "measure", "0.0", "Risk Analytics", "Aggregate", "0-100 research risk indicator (NOT official rating).", RK),
    ("Risk Uncertainty Band Width", "[Calc_Risk_Uncertainty]", "AVG([risk_score_max_scheme]) - AVG([risk_score_min_scheme])", "real", "measure", "0.0\" pts\"", "Risk Analytics", "Derived", "Spread across 4 alternative weighting schemes.", RK),
    ("Risk Coverage Label", "[Calc_Risk_Coverage_Lbl]", "IF [data_coverage_pct] >= 80 THEN 'High Coverage (>=80%)' ELSEIF [data_coverage_pct] >= 60 THEN 'Medium (60-79%)' ELSE 'Limited (<60%)' END", "string", "dimension", "", "Risk Analytics", "Threshold", "Discloses missing-data coverage.", RK),
    ("Custom Sim Real Growth %", "[Calc_Sim_Real_Growth]", "((1 + [Parameters].[Param_Sim_Def_Growth]/100) / (1 + [Parameters].[Param_Sim_Inflation]/100) - 1) * 100", "real", "measure", "+0.00%;-0.00%", "Stress Simulator", "Parameter Calc", "Exact Fisher real defence growth (no double count).", SC),
    ("Custom Sim Y5 Nominal GDP", "[Calc_Sim_Y5_GDP]", "SUM([projected_nominal_gdp_usd]) / 1000000000000", "real", "measure", "$0.00\"T\"", "Stress Simulator", "Unit Scale", "Projected nominal GDP in USD trillions.", SC),
    ("Custom Sim Y5 Def % GDP", "[Calc_Sim_Y5_Def_GDP]", "AVG([defence_share_of_gdp_pct])", "real", "measure", "0.00\"%\"", "Stress Simulator", "Aggregate", "Projected defence share of GDP.", SC),
    ("Custom Sim Import Shock ($ Bn)", "[Calc_Sim_Import_Impact_Bn]", "SUM([est_import_cost_impact_usd]) / 1000000000", "real", "measure", "$#,##0.00\"B\"", "Stress Simulator", "Unit Scale", "FX + price combined import cost impact.", SC),
    ("Scenario Affordability Tier", "[Calc_Afford_Tier]", "IF [affordability_index] >= 70 THEN 'Comfortable' ELSEIF [affordability_index] >= 50 THEN 'Manageable' ELSE 'Strained' END", "string", "dimension", "", "Stress Simulator", "Threshold", "Classifies hypothetical affordability score.", SC),
    ("Forecast Band Width 95%", "[Calc_FC_Band_95]", "SUM([upper_95]) - SUM([lower_95])", "real", "measure", "$#,##0.0\"B\"", "Forecasting", "Derived", "Width of 95% prediction interval.", FC),
    ("Forecast Confidence Rating", "[Calc_FC_Conf_Rating]", "IF [backtest_mape_pct] <= 10 THEN 'High (MAPE <=10%)' ELSEIF [backtest_mape_pct] <= 20 THEN 'Moderate (10-20%)' ELSE 'Wide Uncertainty (>20%)' END", "string", "dimension", "", "Forecasting", "Threshold", "Honest unseen final test error category.", FC),
    ("Data Quality Pass Flag", "[Calc_DQ_Pass]", "IF [status] = 'PASS' THEN 1 ELSE 0 END", "integer", "measure", "#,##0", "Governance", "KPI", "Counts passed automated integrity checks.", DQ),
    ("Data Quality Pass Rate %", "[Calc_DQ_Pass_Rate]", "IF ZN(SUM(IF [status] != 'INFO' THEN 1 ELSE 0 END)) = 0 THEN NULL ELSE SUM(IF [status] = 'PASS' THEN 1 ELSE 0 END) / SUM(IF [status] != 'INFO' THEN 1 ELSE 0 END) END", "real", "measure", "0.0%", "Governance", "Ratio", "Share of non-info quality checks passing.", DQ),
]

assert len(CALCULATED_FIELDS) == 90, f"Expected 90 calcs, got {len(CALCULATED_FIELDS)}"
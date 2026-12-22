"""Export Tableau-ready CSV datasets and native Tableau .hyper extracts from DuckDB."""

from __future__ import annotations

from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

from .common import (
    DUCKDB_PATH, MARTS_DIR, MODEL_OUTPUTS_DIR, TABLEAU_CSV_DIR,
    TABLEAU_EXTRACTS_DIR, ensure_dirs,
)

try:
    from tableauhyperapi import (
        Connection, CreateMode, HyperProcess, Inserter, SqlType, TableDefinition, TableName, Telemetry,
    )
    HAS_HYPER = True
except Exception:
    HAS_HYPER = False


def _sql_type(dtype) -> "SqlType":
    if pd.api.types.is_bool_dtype(dtype):
        return SqlType.bool()
    if pd.api.types.is_integer_dtype(dtype):
        return SqlType.big_int()
    if pd.api.types.is_float_dtype(dtype):
        return SqlType.double()
    return SqlType.text()


def _write_hyper_conn(hyper: "HyperProcess", df: pd.DataFrame, hyper_path: Path, table_name: str) -> None:
    if hyper_path.exists():
        hyper_path.unlink()
    cols = [TableDefinition.Column(name=str(c), type=_sql_type(df[c].dtype)) for c in df.columns]
    tdef = TableDefinition(table_name=TableName("Extract", table_name), columns=cols)
    is_bool = [pd.api.types.is_bool_dtype(df[c].dtype) for c in df.columns]
    is_int = [pd.api.types.is_integer_dtype(df[c].dtype) for c in df.columns]
    is_flt = [pd.api.types.is_float_dtype(df[c].dtype) for c in df.columns]
    records = []
    for row in df.itertuples(index=False, name=None):
        rec = []
        for idx, val in enumerate(row):
            if val is None or (isinstance(val, float) and np.isnan(val)) or pd.isna(val):
                rec.append(None)
            elif is_bool[idx]:
                rec.append(bool(val))
            elif is_int[idx]:
                rec.append(int(val))
            elif is_flt[idx]:
                rec.append(float(val))
            else:
                rec.append(str(val))
        records.append(tuple(rec))
    with Connection(endpoint=hyper.endpoint, database=str(hyper_path), create_mode=CreateMode.CREATE_AND_REPLACE) as conn:
        conn.catalog.create_schema("Extract")
        conn.catalog.create_table(tdef)
        with Inserter(conn, tdef) as ins:
            ins.add_rows(records)
            ins.execute()


def build_tableau_exports() -> list[dict]:
    ensure_dirs()
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    mart_queries = {
        "aegis_country_year_master": "SELECT * FROM vw_country_year_master",
        "aegis_global_summary": "SELECT * FROM vw_global_annual_summary",
        "aegis_regional_summary": "SELECT * FROM vw_regional_annual_summary",
        "aegis_arms_trade": "SELECT * FROM vw_arms_trade_comparison",
        "aegis_india_budget": "SELECT * FROM fact_india_budget ORDER BY calendar_year",
        "aegis_india_production": "SELECT * FROM fact_india_production ORDER BY calendar_year",
        "aegis_india_strategic": "SELECT * FROM vw_india_strategic_view ORDER BY calendar_year",
        "aegis_industry_revenue": "SELECT * FROM fact_industry_revenue ORDER BY year, sipri_rank",
        "aegis_critical_minerals": "SELECT * FROM vw_critical_minerals_summary",
        "aegis_gpr_panel": "SELECT * FROM fact_geopolitical_risk ORDER BY country_iso3, year",
        "aegis_forecast_timeline": "SELECT * FROM vw_forecast_timeline ORDER BY entity_id, model_name, year",
        "aegis_stress_scenarios": "SELECT * FROM fact_scenarios ORDER BY country_iso3, scenario_id, projection_step",
        "aegis_data_quality": "SELECT * FROM fact_data_quality ORDER BY table_name, check_name",
    }
    frames = {n: con.execute(sql).fetchdf() for n, sql in mart_queries.items()}
    con.close()

    model_files = {
        "aegis_risk_scores": MODEL_OUTPUTS_DIR / "risk_composite_scores.csv",
        "aegis_clusters": MODEL_OUTPUTS_DIR / "model3_country_clusters.csv",
        "aegis_anomalies": MODEL_OUTPUTS_DIR / "model4_anomalies.csv",
        "aegis_regression_coefs": MODEL_OUTPUTS_DIR / "model2_regression_coefficients.csv",
        "aegis_india_industrial_fc": MODEL_OUTPUTS_DIR / "model5_india_industrial_scenarios.csv",
        "aegis_forecast_backtest": MODEL_OUTPUTS_DIR / "model1_backtest_summary.csv",
    }
    for name, fp in model_files.items():
        if fp.exists():
            frames[name] = pd.read_csv(fp)

    # Save CSV + Parquet first
    for name, df in frames.items():
        df.to_csv(TABLEAU_CSV_DIR / f"{name}.csv", index=False)
        df.to_parquet(MARTS_DIR / f"{name}.parquet", index=False)

    exported = []
    if HAS_HYPER:
        try:
            with HyperProcess(telemetry=Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_dir": str(TABLEAU_EXTRACTS_DIR)}) as hyper:
                for name, df in frames.items():
                    _write_hyper_conn(hyper, df, TABLEAU_EXTRACTS_DIR / f"{name}.hyper", name)
                    exported.append({"name": name, "rows": len(df), "cols": len(df.columns), "hyper": True})
                    print(f"  [HYPER+CSV] {name:30s}: {len(df):6d} rows x {len(df.columns):2d} cols")
            return exported
        except Exception as e:
            print(f"  [WARN] HyperProcess unavailable ({e}); CSV fallback exported cleanly.")
    for name, df in frames.items():
        exported.append({"name": name, "rows": len(df), "cols": len(df.columns), "hyper": False})
        print(f"  [CSV]       {name:30s}: {len(df):6d} rows x {len(df.columns):2d} cols")
    return exported


if __name__ == "__main__":
    print("=== Exporting AEGIS 360 Tableau CSVs & Native .hyper Extracts ===")
    build_tableau_exports()
    print("=== Tableau Exports Complete ===")
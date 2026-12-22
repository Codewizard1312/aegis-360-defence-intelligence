p = "src/aegis/etl.py"
t = open(p, "r", encoding="utf-8").read()
t = t.replace(
    "def run_data_quality_checks(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:\n    ts = utc_now_iso()",
    "def run_data_quality_checks(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:\n    con = con.cursor()\n    ts = utc_now_iso()",
)
t = t.replace(
    'con.execute(f"INSERT INTO {name} ({sel}) SELECT {sel} FROM tmp_df")',
    'con.execute(f"INSERT INTO {name} ({sel}) SELECT {sel} FROM tmp_df").fetchall()',
)
t = t.replace(
    'con.execute("INSERT INTO fact_data_quality SELECT * FROM tmp_dq")',
    'con.execute("INSERT INTO fact_data_quality SELECT * FROM tmp_dq").fetchall()',
)
open(p, "w", encoding="utf-8").write(t)
print("Patched etl.py cleanly.")
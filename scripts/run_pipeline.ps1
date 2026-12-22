# AEGIS 360 — Reproducible End-to-End Refresh Pipeline (Windows PowerShell)
param(
    [switch]$SkipIngest
)
$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "."

if (-not $SkipIngest) {
    Write-Host "[1/6] Running public data ingestion..." -ForegroundColor Cyan
    python -u -m src.aegis.ingest
}
Write-Host "[2/6] Building Parquet intermediates & DuckDB warehouse..." -ForegroundColor Cyan
python -u -m src.aegis.etl

Write-Host "[3/6] Building analytical SQL views..." -ForegroundColor Cyan
$vcode = "import duckdb, pathlib; con=duckdb.connect('data/warehouse/aegis360.duckdb'); con.execute(pathlib.Path('sql/views/02_analytical_views.sql').read_text(encoding='utf-8')); con.close()"
$vcode | python -

Write-Host "[4/6] Running 5 statistical & predictive model families..." -ForegroundColor Cyan
python -u -m src.aegis.models

Write-Host "[5/6] Running Risk Framework & Economic Stress-Testing Engine..." -ForegroundColor Cyan
python -u -m src.aegis.risk_and_scenarios

Write-Host "[6/6] Exporting Tableau CSVs, .hyper extracts & .twb/.twbx workbook..." -ForegroundColor Cyan
python -u -m src.aegis.export_tableau
python -u -m src.aegis.build_tableau_workbook

Write-Host "Running automated QA & reconciliation tests..." -ForegroundColor Green
python -m pytest -v
python -u scripts/audit_sql_65.py
Write-Host "AEGIS 360 refresh complete!" -ForegroundColor Green
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$api = 8010

docker compose up -d postgres qdrant | Out-Null
$env:PERSISTENCE_MODE = "sqlalchemy"
$env:DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/sourcepilot"
$env:PYTHONPATH = "src"
Push-Location "$root\services\api"
& ".\.venv\Scripts\python.exe" -m alembic upgrade head
Pop-Location
$process = Start-Process -FilePath "$root\services\api\.venv\Scripts\python.exe" -WorkingDirectory "$root\services\api" -ArgumentList "-m uvicorn sourcepilot_api.main:app --host 127.0.0.1 --port $api --app-dir src" -PassThru -WindowStyle Hidden
try {
  Start-Sleep -Seconds 5
  $health = Invoke-RestMethod "http://127.0.0.1:$api/health"
  if ($health.status -ne "ok") { throw "SQL-backed API health check failed" }
  $documents = Invoke-RestMethod "http://127.0.0.1:$api/documents"
  Write-Host "PASS  PostgreSQL-backed API" -ForegroundColor Green
  Write-Host "INFO  Documents in SQL mode: $($documents.documents.Count)" -ForegroundColor Cyan
} finally {
  Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
}

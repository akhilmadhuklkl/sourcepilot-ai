$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

$api = Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue
if (-not $api) {
  Start-Process -FilePath "$root\services\api\.venv\Scripts\python.exe" -WorkingDirectory "$root\services\api" -ArgumentList "-m uvicorn sourcepilot_api.main:app --host 127.0.0.1 --port 8001 --app-dir src" -WindowStyle Normal
  Write-Host "Started API on http://localhost:8001" -ForegroundColor Green
} else { Write-Host "API already running on port 8001" -ForegroundColor Yellow }

$web = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue
if (-not $web) {
  Start-Process -FilePath "cmd.exe" -WorkingDirectory $root -ArgumentList "/c corepack pnpm --filter @sourcepilot/web dev" -WindowStyle Normal
  Write-Host "Started frontend on http://localhost:3000" -ForegroundColor Green
} else { Write-Host "Frontend already running on port 3000" -ForegroundColor Yellow }

Write-Host "Run .\scripts\smoke-test.ps1 after the services finish starting." -ForegroundColor Cyan

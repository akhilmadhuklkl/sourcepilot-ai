$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

$apiPort = if ($env:SOURCEPILOT_API_PORT) { [int]$env:SOURCEPILOT_API_PORT } else { 8001 }
$webPort = if ($env:SOURCEPILOT_WEB_PORT) { [int]$env:SOURCEPILOT_WEB_PORT } else { 3000 }

$api = Get-NetTCPConnection -LocalPort $apiPort -State Listen -ErrorAction SilentlyContinue
if (-not $api) {
  $apiCommand = "Set-Location -LiteralPath '$root\services\api'; .\.venv\Scripts\python.exe -m uvicorn sourcepilot_api.main:app --host 127.0.0.1 --port $apiPort --app-dir src"
  Start-Process -FilePath "powershell.exe" -WorkingDirectory "$root\services\api" -ArgumentList "-NoExit", "-Command", $apiCommand -WindowStyle Normal
  Write-Host "Started API on http://localhost:$apiPort" -ForegroundColor Green
} else { Write-Host "API already running on port $apiPort" -ForegroundColor Yellow }

$web = Get-NetTCPConnection -LocalPort $webPort -State Listen -ErrorAction SilentlyContinue
if (-not $web) {
  $webCommand = "Set-Location -LiteralPath '$root'; `$env:NEXT_PUBLIC_API_URL='http://localhost:$apiPort'; corepack pnpm --filter @sourcepilot/web dev -- --port $webPort"
  Start-Process -FilePath "powershell.exe" -WorkingDirectory $root -ArgumentList "-NoExit", "-Command", $webCommand -WindowStyle Normal
  Write-Host "Started frontend on http://localhost:$webPort" -ForegroundColor Green
} else { Write-Host "Frontend already running on port $webPort" -ForegroundColor Yellow }

Write-Host "Run .\scripts\smoke-test.ps1 after the services finish starting." -ForegroundColor Cyan

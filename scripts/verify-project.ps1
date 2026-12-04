$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

Set-Location $root
corepack pnpm --filter @sourcepilot/web typecheck
corepack pnpm --filter @sourcepilot/web lint
corepack pnpm --filter @sourcepilot/web build

Set-Location "$root\services\api"
$env:PYTHONPATH = "src"
& ".\.venv\Scripts\python.exe" -m ruff check src tests migrations
& ".\.venv\Scripts\python.exe" -m pytest -q --basetemp .pytest-temp

Set-Location $root
corepack pnpm test:e2e
if ($LASTEXITCODE -ne 0) { throw "Playwright E2E verification failed with exit code $LASTEXITCODE" }
powershell -ExecutionPolicy Bypass -File "$root\scripts\smoke-test.ps1"
if ($LASTEXITCODE -ne 0) { throw "Smoke verification failed with exit code $LASTEXITCODE" }
Write-Host "Full verification passed." -ForegroundColor Green

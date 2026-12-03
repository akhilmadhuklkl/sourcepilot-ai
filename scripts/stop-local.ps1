$ErrorActionPreference = "SilentlyContinue"

foreach ($port in @(3000, 8001)) {
  $listeners = Get-NetTCPConnection -LocalPort $port -State Listen
  foreach ($listener in $listeners) {
    Stop-Process -Id $listener.OwningProcess -Force
    Write-Host "Stopped process $($listener.OwningProcess) on port $port" -ForegroundColor Yellow
  }
}

Write-Host "Local SourcePilot services stopped." -ForegroundColor Green

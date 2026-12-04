$ErrorActionPreference = "Stop"

function Assert-HttpOk([string] $Name, [string] $Url) {
  try {
    $response = Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 -Uri $Url
    if ($response.StatusCode -lt 200 -or $response.StatusCode -ge 300) { throw "HTTP $($response.StatusCode)" }
    Write-Host "PASS  $Name" -ForegroundColor Green
    return $response
  } catch {
    Write-Host "FAIL  $Name - $($_.Exception.Message)" -ForegroundColor Red
    exit 1
  }
}

Assert-HttpOk "Frontend" "http://127.0.0.1:3000/" | Out-Null
Assert-HttpOk "API health" "http://127.0.0.1:8001/health" | Out-Null
$status = Assert-HttpOk "System status" "http://127.0.0.1:8001/system/status"
$statusPayload = $status.Content | ConvertFrom-Json
if (-not $statusPayload.ok) { throw "System status reports an unhealthy dependency" }
$documents = Assert-HttpOk "Documents API" "http://127.0.0.1:8001/documents"
$payload = $documents.Content | ConvertFrom-Json
Write-Host "INFO  Indexed documents: $($payload.documents.Count)" -ForegroundColor Cyan
Write-Host "Smoke test passed." -ForegroundColor Green

$ErrorActionPreference = "Stop"
$api = "http://127.0.0.1:8001"
$benchmarkPath = Join-Path $PSScriptRoot "..\services\api\evals\starter_benchmark.json"
$cases = Get-Content -Raw $benchmarkPath | ConvertFrom-Json
$results = @()

foreach ($case in $cases) {
  $answer = Invoke-RestMethod -Method Post -Uri "$api/answer" -ContentType "application/json" -Body (@{ question = $case.question; limit = 3 } | ConvertTo-Json)
  $results += @{
    question = $case.question
    expected_keywords = @($case.expected_keywords)
    expected_page = $case.expected_page
    answer = $answer.answer
    evidence = @($answer.evidence)
  }
  Write-Host ("{0} [{1}] {2} ms" -f $case.question, $answer.mode, $answer.latency_ms) -ForegroundColor Cyan
}

$summary = Invoke-RestMethod -Method Post -Uri "$api/evaluation/score" -ContentType "application/json" -Body (@{ cases = $results } | ConvertTo-Json -Depth 8)
Write-Host ("Cases: {0} | Hit rate@3: {1:P0} | Relevance: {2:P0} | Citations: {3:P0}" -f $summary.summary.cases, $summary.summary.hit_at_3, $summary.summary.answer_relevance, $summary.summary.citation_coverage) -ForegroundColor Green

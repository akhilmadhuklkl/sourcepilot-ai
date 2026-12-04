# Demo runbook

## Start

```powershell
.\scripts\start-local.ps1
.\scripts\smoke-test.ps1
```

Open `http://localhost:3000`.

## Recommended flow

1. Show the service status indicator.
2. Upload a text-based PDF.
3. Point out the indexed page and chunk count.
4. Ask a question clearly answered by the PDF.
5. Show the Gemini answer mode, latency, page citation, and evidence card.
6. Ask an unrelated question and show the grounded refusal.
7. Open the Evaluation cockpit and show the session metrics.
8. Run `.\scripts\run-benchmark.ps1` to show repeatable quality scores.

## Troubleshooting

- If the backend is offline, run `.\scripts\start-local.ps1`.
- If Qdrant or PostgreSQL is unavailable, start Docker Desktop and run `docker compose up -d postgres qdrant`.
- If Gemini is unavailable, check `services/api/.env` and confirm `GEMINI_API_KEY` is set. Never paste the key into chat or commit it.
- Run `.\scripts\verify-project.ps1` before a recorded demo.

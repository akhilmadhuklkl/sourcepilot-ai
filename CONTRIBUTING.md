# Contributing

## Local setup

1. Copy `services/api/.env.example` to `services/api/.env`.
2. Add a Gemini API key locally; never commit it.
3. Start PostgreSQL and Qdrant with Docker Desktop.
4. Run `.\scripts\start-local.ps1`.

## Before opening a pull request

Run the complete local checks:

```powershell
corepack pnpm --filter @sourcepilot/web typecheck
corepack pnpm --filter @sourcepilot/web lint
corepack pnpm --filter @sourcepilot/web build
corepack pnpm test:e2e

Set-Location services/api
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m ruff check src tests migrations
.\.venv\Scripts\python.exe -m pytest -q
```

You can also run `.\scripts\smoke-test.ps1` while the services are running.

## Pull requests

- Keep changes focused and include tests for new behavior.
- Do not commit `.env`, credentials, private PDFs, generated reports, or build artifacts.
- Explain user-visible changes and include verification results in the pull request description.

# SourcePilot AI

![CI](https://github.com/akhilmadhuklkl/sourcepilot-ai/actions/workflows/ci.yml/badge.svg)

Ask your documents. Verify every answer.

SourcePilot AI is a citation-first document Q&A workspace. It will let users upload PDFs, ask questions, inspect the evidence behind each answer, and receive a clear refusal when the documents do not contain enough information.

## Current stack

- Web: Next.js 16, TypeScript, custom responsive UI
- API: FastAPI, Python, Pydantic
- Retrieval: Qdrant REST API, PostgreSQL
- Documents: pypdf with page metadata and overlapping chunks
- AI: Google Gemini API for embeddings and grounded answers
- No Streamlit dependency

## Features

- PDF upload with page-aware extraction
- Overlapping document chunks and citation metadata
- Gemini embeddings and Gemini answer generation with a deterministic local fallback
- Qdrant semantic retrieval
- Grounded answers with refusal behavior
- PDF evidence viewer with page citations
- JWT authentication foundation
- Workspace-scoped document access
- SQLAlchemy models, repositories, and Alembic migrations
- Evaluation metrics and API integration tests
- GitHub Actions CI and Playwright coverage

## Configuration

Copy `services/api/.env.example` to `services/api/.env` and set `GEMINI_API_KEY`. For local development, keep `AUTH_REQUIRED=false` and `PERSISTENCE_MODE=json`. For database-backed runs, use `PERSISTENCE_MODE=sqlalchemy` and start PostgreSQL and Qdrant with Docker Compose.

Production safety: set `APP_ENV=production`, `PERSISTENCE_MODE=sqlalchemy`, `AUTH_REQUIRED=true`, and a long random `JWT_SECRET`. The API refuses health/readiness checks when production authentication or persistence is not configured. Revoke any previously exposed Gemini key before adding its replacement to a secret manager.

## Testing

```bash
pnpm --filter @sourcepilot/web typecheck
pnpm test:e2e
cd services/api
uv run ruff check src tests migrations
uv run pytest
```

On Windows, with both local services running, verify the stack with:

```powershell
.\scripts\smoke-test.ps1
```

Run the starter benchmark against the live API with:

```powershell
.\scripts\run-benchmark.ps1
```

Run the complete verification workflow with:

```powershell
.\scripts\verify-project.ps1
```

Verify the PostgreSQL-backed API separately with:

```powershell
.\scripts\verify-sql.ps1
```

To start both local services from one PowerShell command:

```powershell
.\scripts\start-local.ps1
```

Stop both services with:

```powershell
.\scripts\stop-local.ps1
```

## Project documentation

- [Architecture](docs/architecture.md)
- [Evaluation](docs/evaluation.md)
- [Database](docs/database.md)
- [API reference](docs/api.md)
- [Workspace isolation](docs/workspace-isolation.md)
- [Demo runbook](docs/demo-runbook.md)

## Repository layout

```text
apps/web       Next.js frontend
services/api   FastAPI backend
docs           Architecture and product documentation
```

## Local development

Prerequisites: Node.js 22+, pnpm 10+, Python 3.12+, Docker Desktop, and Git.

```bash
corepack pnpm install
docker compose up -d postgres qdrant
corepack pnpm --filter @sourcepilot/web dev

# In another terminal
cd services/api
$env:PYTHONPATH="src"
\.venv\Scripts\python.exe -m uvicorn sourcepilot_api.main:app --host 127.0.0.1 --port 8001 --app-dir src
```

The web app runs on `http://localhost:3000`, the API on `http://localhost:8001`, and API docs on `http://localhost:8001/docs`.

## Status

Core upload, indexing, retrieval, grounded answering, citations, evaluation metrics, and local development flows are working. Deployment remains separate.
## Demo walkthrough

SourcePilot is an evidence-first document research workspace. A typical demo takes less than two minutes:

1. Run `.scriptsstart-local.ps1` from PowerShell.
2. Open `http://localhost:3000`.
3. Upload a PDF from the Document room.
4. Ask a question answered by the PDF and inspect the filename/page citation.
5. Ask an unrelated question and verify that the assistant refuses to guess.
6. Open Evaluation to review retrieval and answer-quality signals.

### What to show in a portfolio demo

- The document room showing indexed page and chunk metadata.
- A grounded answer with a clickable source citation.
- The refusal response when evidence is missing.
- The evaluation cockpit and service-status indicators.

The repository intentionally keeps secrets out of source control. Configure the local Gemini key in `services/api/.env` and use a production secret manager for deployment.

## Authentication

The app currently includes a local JWT authentication flow for development and automated verification. Production Supabase Auth can be enabled by supplying the Supabase project URL and publishable key, then connecting the frontend session token to the API's JWT verifier. Do not place a Supabase service-role key in the browser.


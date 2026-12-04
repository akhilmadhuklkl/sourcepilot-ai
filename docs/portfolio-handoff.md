# Portfolio handoff

## Project summary

SourcePilot AI is a citation-first document research workspace. It extracts PDFs page by page, creates overlapping chunks, indexes embeddings, retrieves evidence, and generates grounded answers with source citations.

## Current capabilities

- Next.js and TypeScript research workspace
- FastAPI document and retrieval API
- PDF validation and page-aware extraction
- Chunking with overlap and metadata preservation
- Gemini embeddings and Gemini answer generation with a deterministic development fallback
- Qdrant vector-store adapter
- Grounded answer generation and refusal behavior
- Page-level PDF evidence viewer
- JWT authentication foundation
- Workspace-scoped documents
- JSON and SQLAlchemy persistence modes
- Alembic schema migration
- Evaluation metrics
- API integration tests
- GitHub Actions CI

## Interview explanation

> I built a citation-first document Q&A system using a RAG architecture. The system extracts page-aware PDF text, creates overlapping chunks, embeds them into a vector database, retrieves the strongest evidence, and generates answers constrained to that evidence. Every answer exposes filename and page citations, and the system refuses unsupported questions. I also added evaluation metrics, workspace isolation, authentication, automated tests, and CI.

## Verification status

- Frontend production build: passed
- Frontend TypeScript check: passed
- Backend Ruff checks: passed
- Backend tests: 47 passed
- Playwright E2E tests: 8 passed
- Smoke verification: passed for frontend, API health, system status, and documents API
- PostgreSQL/Qdrant runtime: verified locally when Docker Desktop is available
- Full verification command: `scripts/verify-project.ps1` passed

## Final local verification

```bash
docker compose up -d postgres qdrant
cd services/api
uv run alembic upgrade head
uv run pytest
cd ../..
corepack pnpm --filter @sourcepilot/web build
corepack pnpm test:e2e
powershell -ExecutionPolicy Bypass -File scripts/verify-project.ps1
```

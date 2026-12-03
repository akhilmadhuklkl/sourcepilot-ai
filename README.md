# SourcePilot AI

![CI](https://github.com/akhilmadhuklkl/sourcepilot-ai/actions/workflows/ci.yml/badge.svg)

Ask your documents. Verify every answer.

SourcePilot AI is a citation-first document Q&A workspace. It will let users upload PDFs, ask questions, inspect the evidence behind each answer, and receive a clear refusal when the documents do not contain enough information.

## Planned stack

- Web: Next.js, TypeScript, Tailwind CSS, shadcn/ui
- API: FastAPI, Python, Pydantic
- Retrieval: LlamaIndex, Qdrant, PostgreSQL
- Documents: PyMuPDF and Unstructured
- AI: Vercel AI SDK with configurable model providers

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

Copy `.env.example` to `.env` and configure the values needed for the feature you are using. For local development, keep `AUTH_REQUIRED=false` and `PERSISTENCE_MODE=json`. For database-backed runs, use `PERSISTENCE_MODE=sqlalchemy` and start PostgreSQL and Qdrant with Docker Compose.

## Testing

```bash
pnpm --filter @sourcepilot/web typecheck
pnpm test:e2e
cd services/api
uv run ruff check src tests migrations
uv run pytest
```

## Project documentation

- [Architecture](docs/architecture.md)
- [Evaluation](docs/evaluation.md)
- [Database](docs/database.md)
- [Workspace isolation](docs/workspace-isolation.md)

## Repository layout

```text
apps/web       Next.js frontend
services/api   FastAPI backend
docs           Architecture and product documentation
```

## Local development

Prerequisites: Node.js 22+, pnpm 10+, Python 3.12+, Docker Desktop, and Git.

```bash
pnpm install
docker compose up -d postgres qdrant
pnpm dev
```

The web app runs on `http://localhost:3000` and the API runs on `http://localhost:8000`.

## Status

Foundation in progress.

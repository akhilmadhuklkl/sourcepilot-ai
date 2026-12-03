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

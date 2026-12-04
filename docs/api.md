# API reference

The local API runs at `http://localhost:8001`; interactive OpenAPI docs are available at `/docs`.

## Health

- `GET /health` — confirms the API process is running.
- `GET /system/status` — reports Gemini configuration, Qdrant reachability, and PDF extraction readiness.

## Documents

- `GET /documents` — lists indexed documents for the current workspace.
- `POST /documents/upload` — accepts a PDF up to 50 MB, extracts page text, chunks it, and indexes it.
- `GET /documents/{document_id}/file` — serves the original PDF for evidence viewing.
- `DELETE /documents/{document_id}` — removes the PDF, extracted manifest, database/JSON record, and indexed Qdrant vectors.

## Questions

`POST /answer`

```json
{
  "question": "What is the leave policy?",
  "limit": 3
}
```

The response includes `answer`, `grounded`, `mode`, `citations`, `evidence`, `latency_ms`, and optional Gemini `usage` token counts. Answer modes are `llm`, `extractive-development-fallback`, `extractive-api-fallback`, or `refusal`.

## Evaluation

`POST /evaluation/score` accepts evaluation cases with expected keywords and page numbers, returning hit rate@3, answer relevance, and citation coverage.

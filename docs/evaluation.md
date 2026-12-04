# Evaluation

SourcePilot measures retrieval and answer quality with a small, repeatable question set.

- `hit_at_3`: expected page appeared in the top three results
- `answer_relevance`: expected keywords appeared in the answer
- `citation_coverage`: the answer had page-aware evidence

The API endpoint is `POST /evaluation/score`. Live answer requests also return `latency_ms` and a `mode` field:

The starter benchmark is stored at `services/api/evals/starter_benchmark.json`. It contains three page-grounded questions for the sample certificate PDF and can be expanded with additional documents.

- `llm`: Gemini generated the grounded answer
- `extractive-development-fallback`: no Gemini key was configured
- `extractive-api-fallback`: Gemini was temporarily unavailable
- `refusal`: the retrieved evidence was insufficient

Latency is also logged by the API without logging document text, credentials, or API keys. The `GET /metrics` endpoint aggregates Gemini-reported prompt, candidate, and total token counts without retaining prompt or answer text. Provider-specific pricing is intentionally not hard-coded; calculate cost externally using the provider's current pricing.

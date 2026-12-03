# Evaluation

SourcePilot measures retrieval and answer quality with a small, repeatable question set.

- `hit_at_3`: expected page appeared in the top three results
- `answer_relevance`: expected keywords appeared in the answer
- `citation_coverage`: the answer had page-aware evidence

The API endpoint is `POST /evaluation/score`. Live answer requests also return `latency_ms` and a `mode` field:

- `llm`: Gemini generated the grounded answer
- `extractive-development-fallback`: no Gemini key was configured
- `extractive-api-fallback`: Gemini was temporarily unavailable
- `refusal`: the retrieved evidence was insufficient

Latency is also logged by the API without logging document text, credentials, or API keys. A future benchmark can add faithfulness, token usage, and cost once provider usage metadata is available.

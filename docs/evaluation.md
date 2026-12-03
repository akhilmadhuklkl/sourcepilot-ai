# Evaluation

SourcePilot measures retrieval and answer quality with a small, repeatable question set.

- `hit_at_3`: expected page appeared in the top three results
- `answer_relevance`: expected keywords appeared in the answer
- `citation_coverage`: the answer had page-aware evidence

The API endpoint is `POST /evaluation/score`. The dataset can later be expanded to include faithfulness, latency, token usage, and cost.

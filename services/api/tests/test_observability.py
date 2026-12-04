from sourcepilot_api.observability import metrics, model_usage, record_model_usage, request_counts


def test_metrics_shape() -> None:
    request_counts.clear()
    request_counts["GET /health"] = 2
    result = metrics()
    assert result["total_requests"] == 2
    assert result["requests"]["GET /health"] == 2


def test_model_usage_is_aggregated_without_text() -> None:
    model_usage.clear()
    record_model_usage({"prompt_token_count": 12, "candidates_token_count": 8, "total_token_count": 20, "answer": "secret"})
    result = metrics()
    assert result["model_usage"] == {"prompt_token_count": 12, "candidates_token_count": 8, "total_token_count": 20}

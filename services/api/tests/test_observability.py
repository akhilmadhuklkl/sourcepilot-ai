from sourcepilot_api.observability import metrics, request_counts


def test_metrics_shape() -> None:
    request_counts.clear()
    request_counts["GET /health"] = 2
    result = metrics()
    assert result["total_requests"] == 2
    assert result["requests"]["GET /health"] == 2

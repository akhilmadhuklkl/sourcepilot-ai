from sourcepilot_api.embeddings import EmbeddingService


def test_local_embedding_is_normalized_and_deterministic(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    service = EmbeddingService(dimensions=32)
    first = service.embed("paid leave policy")
    second = service.embed("paid leave policy")

    assert first == second
    assert len(first) == 32
    assert abs(sum(value * value for value in first) - 1) < 0.00001

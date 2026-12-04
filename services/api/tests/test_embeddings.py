from sourcepilot_api.embeddings import EmbeddingService


def test_local_embedding_is_normalized_and_deterministic(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    service = EmbeddingService(dimensions=32)
    first = service.embed("paid leave policy")
    second = service.embed("paid leave policy")

    assert first == second
    assert len(first) == 32
    assert abs(sum(value * value for value in first) - 1) < 0.00001


def test_gemini_embedding_requests_configured_dimensions(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class Models:
        def embed_content(self, **kwargs: object) -> object:
            captured.update(kwargs)
            return type("Response", (), {"embeddings": [type("Embedding", (), {"values": [0.1, 0.2]})()]})()

    class Client:
        def __init__(self, **_: object) -> None:
            self.models = Models()

        def __enter__(self):
            return self

        def __exit__(self, *_: object) -> None:
            return None

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr("google.genai.Client", Client)
    service = EmbeddingService(dimensions=384)
    assert len(service.embed("policy")) == 2
    assert captured["config"].output_dimensionality == 384

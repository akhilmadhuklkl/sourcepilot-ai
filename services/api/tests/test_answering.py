from sourcepilot_api.answering import REFUSAL, generate_answer


def test_answer_refuses_without_strong_evidence() -> None:
    result = generate_answer("What is the leave policy?", [{"score": 0.1, "text": "Unrelated"}])
    assert result["answer"] == REFUSAL
    assert result["grounded"] is False


def test_development_answer_includes_citation(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    result = generate_answer(
        "What is the leave policy?",
        [{"score": 0.8, "filename": "policy.pdf", "page_number": 4, "text": "Employees receive 18 days."}],
    )
    assert result["grounded"] is True
    assert result["citations"] == [{"filename": "policy.pdf", "page_number": 4}]


def test_gemini_answer_mode_is_reported(monkeypatch) -> None:
    class FakeModels:
        def generate_content(self, **_: object) -> object:
            return type("Response", (), {"text": "Employees receive 18 days [1]."})()

    class FakeClient:
        def __init__(self, **_: object) -> None:
            self.models = FakeModels()

        def __enter__(self):
            return self

        def __exit__(self, *_: object) -> None:
            return None

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr("google.genai.Client", FakeClient)
    result = generate_answer("What is the leave policy?", [{"score": 0.8, "text": "Employees receive 18 days."}])
    assert result["mode"] == "llm"
    assert "18 days" in result["answer"]


def test_gemini_failure_uses_grounded_fallback(monkeypatch) -> None:
    class BrokenClient:
        def __init__(self, **_: object) -> None:
            raise RuntimeError("temporary provider failure")

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr("google.genai.Client", BrokenClient)
    result = generate_answer("What is the leave policy?", [{"score": 0.8, "text": "Employees receive 18 days."}])
    assert result["mode"] == "extractive-api-fallback"
    assert "Employees receive 18 days." in result["answer"]

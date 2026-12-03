from sourcepilot_api.answering import REFUSAL, generate_answer


def test_answer_refuses_without_strong_evidence() -> None:
    result = generate_answer("What is the leave policy?", [{"score": 0.1, "text": "Unrelated"}])
    assert result["answer"] == REFUSAL
    assert result["grounded"] is False


def test_development_answer_includes_citation(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = generate_answer(
        "What is the leave policy?",
        [{"score": 0.8, "filename": "policy.pdf", "page_number": 4, "text": "Employees receive 18 days."}],
    )
    assert result["grounded"] is True
    assert result["citations"] == [{"filename": "policy.pdf", "page_number": 4}]

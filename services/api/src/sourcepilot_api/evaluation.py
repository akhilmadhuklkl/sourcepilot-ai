from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationCase:
    question: str
    expected_keywords: tuple[str, ...]
    expected_page: int | None = None


def score_case(case: EvaluationCase, answer: str, evidence: list[dict]) -> dict[str, float | bool]:
    normalized = answer.lower()
    keyword_hits = sum(keyword.lower() in normalized for keyword in case.expected_keywords)
    answer_relevance = keyword_hits / len(case.expected_keywords) if case.expected_keywords else 0.0
    hit_at_3 = any(case.expected_page is None or item.get("page_number") == case.expected_page for item in evidence[:3])
    cited = bool(evidence) and any(item.get("page_number") is not None for item in evidence)
    return {"hit_at_3": float(hit_at_3), "answer_relevance": answer_relevance, "citation_coverage": float(cited)}


def summarize_scores(scores: list[dict[str, float | bool]]) -> dict[str, float | int]:
    if not scores:
        return {"cases": 0, "hit_at_3": 0.0, "answer_relevance": 0.0, "citation_coverage": 0.0}
    return {"cases": len(scores), **{key: round(sum(float(item[key]) for item in scores) / len(scores), 3) for key in ("hit_at_3", "answer_relevance", "citation_coverage")}}

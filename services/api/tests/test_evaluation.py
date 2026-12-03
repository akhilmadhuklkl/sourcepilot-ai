from sourcepilot_api.evaluation import EvaluationCase, score_case, summarize_scores


def test_evaluation_scores_keywords_and_page_hit() -> None:
    case = EvaluationCase("What is the leave policy?", ("18 days",), expected_page=4)
    score = score_case(case, "Employees receive 18 days.", [{"page_number": 4}])
    assert score == {"hit_at_3": 1.0, "answer_relevance": 1.0, "citation_coverage": 1.0}


def test_empty_evaluation_is_safe() -> None:
    assert summarize_scores([])["cases"] == 0

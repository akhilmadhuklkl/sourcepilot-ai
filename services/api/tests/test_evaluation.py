from sourcepilot_api.evaluation import EvaluationCase, score_case, summarize_scores


def test_evaluation_scores_keywords_and_page_hit() -> None:
    case = EvaluationCase("What is the leave policy?", ("18 days",), expected_page=4)
    score = score_case(case, "Employees receive 18 days.", [{"page_number": 4}])
    assert score == {"hit_at_3": 1.0, "answer_relevance": 1.0, "citation_coverage": 1.0}


def test_empty_evaluation_is_safe() -> None:
    assert summarize_scores([])["cases"] == 0


def test_partial_keyword_match_is_measured() -> None:
    case = EvaluationCase(
        "Who completed the course?",
        ("Akhil Madhu", "Coursera"),
        expected_page=1,
    )
    score = score_case(
        case,
        "Akhil Madhu completed the course.",
        [{"page_number": 1}],
    )
    assert score == {
        "hit_at_3": 1.0,
        "answer_relevance": 0.5,
        "citation_coverage": 1.0,
    }


def test_wrong_page_fails_retrieval_metric() -> None:
    case = EvaluationCase("What is the course?", ("Agentic AI",), expected_page=2)
    score = score_case(case, "Agentic AI", [{"page_number": 1}])
    assert score["hit_at_3"] == 0.0
    assert score["answer_relevance"] == 1.0

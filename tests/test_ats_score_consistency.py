from backend.services.ats_scorer import calculate_overall_score


def test_generic_jd_keywords_do_not_create_missing_keyword_penalty():
    result = calculate_overall_score(
        text="",
        parsed_resume={},
        skills=[],
        keywords=["Python"],
        action_verbs=[],
        skill_validation_results={
            "validation_percentage": 0.0,
            "validation_score": 0.0,
        },
        grammar_results={
            "penalty_applied": 0.0,
            "total_errors": 0,
        },
        location_results={
            "penalty_applied": 0.0,
        },
        jd_keywords=["Python", "Developer", "Engineer"],
    )

    assert "missing_jd_keywords" not in result["penalties"]
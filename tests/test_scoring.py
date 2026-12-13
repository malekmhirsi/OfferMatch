from offermatch.scoring import analyze


SKILLS = {"Python": ["Python"], "SQL": ["SQL"], "Docker": ["Docker"]}


def test_scoring_weights_required_skills_and_lists_gaps():
    result = analyze("Compétences\nPython et Docker", "Compétences requises : Python, SQL. Docker apprécié.", SKILLS)
    assert result.weights == {"Docker": 1, "Python": 2, "SQL": 2}
    assert result.present == ["Docker", "Python"]
    assert result.missing == ["SQL"]
    assert 0 <= result.score <= 100
    assert result.coverage == 0.6


def test_no_recognized_skills_warns_and_uses_text_similarity_only():
    result = analyze("Python developer", "Go engineer", SKILLS)
    assert result.warning
    assert result.coverage == 0
    assert result.score == result.text_similarity * 100


def test_empty_text_scores_zero():
    result = analyze("", "", SKILLS)
    assert result.score == 0
    assert result.warning


def test_custom_score_weights_are_reflected_in_result():
    result = analyze("Python", "Compétences requises : Python.", SKILLS, coverage_weight=0.5, text_weight=0.5)
    assert result.coverage_weight == 0.5
    assert result.text_weight == 0.5
    assert result.score == round(100 * (0.5 * result.coverage + 0.5 * result.text_similarity), 2)


def test_custom_score_weights_must_total_one():
    try:
        analyze("Python", "Python", SKILLS, coverage_weight=0.6, text_weight=0.3)
    except ValueError as exc:
        assert "totaliser 1" in str(exc)
    else:
        raise AssertionError("invalid weights should fail")


def test_weight_reasons_explain_required_terms():
    result = analyze("Python", "Compétences requises : Python", SKILLS)
    assert "requises" in result.weight_reasons["Python"]

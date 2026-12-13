from offermatch.candidate import extract_candidate_name


def test_extracts_name_from_cv_header():
    assert extract_candidate_name("Élodie Martin | Paris | elodie@example.test\nCompétences") == "Élodie Martin"


def test_skips_cv_heading_and_role_description():
    cv = "Curriculum Vitae\nÉtudiant en informatique\nALEX MARTIN\nCompétences"
    assert extract_candidate_name(cv) == "ALEX MARTIN"


def test_returns_none_when_no_confident_name_is_found():
    assert extract_candidate_name("Compétences\nPython, SQL\nFormation") is None

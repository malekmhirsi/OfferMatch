from offermatch.skills import extract_skills, normalize, skill_sections


def test_normalize_accents_and_case():
    assert normalize("ÉTÉ, React.js!") == "ete react.js"


def test_extract_aliases_as_canonical_skills():
    skills = {"Python": ["Python", "python3"], "React": ["React", "React.js"]}
    assert extract_skills("Développé avec PYTHON3 et React.js.", skills) == {"Python", "React"}


def test_skill_match_uses_token_boundaries():
    assert extract_skills("I like pythonic code", {"Python": ["Python"]}) == set()


def test_sections_support_case_accents_markdown_and_extended_headings():
    skills = {"Git": ["Git"], "Python": ["Python"], "React": ["React"]}
    cv = """# COMPETENCES techniques
Git, Python
Expérience professionnelle
React
"""
    assert skill_sections(cv, skills) == {
        "Git": ["Compétences"],
        "Python": ["Compétences"],
        "React": ["Expérience"],
    }

from offermatch.report import render_html, render_json, render_markdown
from offermatch.scoring import analyze


def test_reports_explain_score_weights_and_skill_weight_reasons():
    result = analyze(
        "Python", "Compétences requises : Python", {"Python": ["Python"]},
        coverage_weight=0.6, text_weight=0.4, candidate_name="Élodie Martin",
    )
    markdown = render_markdown(result)
    html = render_html(result, "Offre <fictive>")
    json_report = render_json(result)
    assert "0.6 × C + 0.4 × T" in markdown
    assert "Mentionnée près d'une rubrique" in markdown
    assert "Candidat : **Élodie Martin**" in markdown
    assert "Offre &lt;fictive&gt;" in html
    assert "Élodie Martin" in html
    assert '"candidate_name": "Élodie Martin"' in json_report
    assert "0.6 × C + 0.4 × T" in html

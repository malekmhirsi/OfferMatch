"""Markdown, JSON and HTML report rendering."""

import json
from dataclasses import asdict

from jinja2 import Environment, select_autoescape

from offermatch.scoring import Analysis


def as_data(result: Analysis, offer_name: str = "Offre") -> dict:
    data = asdict(result)
    data["offer"] = offer_name
    data["interpretation"] = "Bonne correspondance" if result.score >= 70 else "Correspondance moyenne" if result.score >= 40 else "Correspondance faible"
    return data


def render_json(result: Analysis, offer_name: str = "Offre") -> str:
    return json.dumps(as_data(result, offer_name), ensure_ascii=False, indent=2)


def render_markdown(result: Analysis, offer_name: str = "Offre") -> str:
    data = as_data(result, offer_name)
    rows = "\n".join(
        f"| {skill} | {weight} | {(result.weight_reasons or {}).get(skill, '')} |"
        for skill, weight in result.weights.items()
    ) or "| Aucune compétence reconnue | 0 | — |"
    present = ", ".join(result.present) or "Aucune"
    missing = ", ".join(result.missing) or "Aucune"
    locations = "\n".join(f"- **{name}** : {', '.join(sections)}" for name, sections in (result.locations or {}).items())
    location_section = f"\n## Où les compétences apparaissent dans le CV\n\n{locations}\n" if locations else ""
    warning_section = f"> Avertissement : {result.warning}" if result.warning else ""
    return f"""# Analyse OfferMatch — {offer_name}

## Résultat

- Candidat : **{result.candidate_name}**
- **Score : {result.score}/100** — {data['interpretation']}
- Couverture des compétences (C) : {result.coverage:.1%}
- Similarité TF-IDF (T) : {result.text_similarity:.1%}
    - Formule : `100 × ({result.coverage_weight:g} × C + {result.text_weight:g} × T)` ; si aucune compétence n'est reconnue, le score repose sur T seul.

## Compétences présentes

{present}

## Compétences manquantes (à apprendre, pas à présenter comme acquises)

{missing}

## Pondération appliquée

| Compétence demandée | Poids | Motif |
|---|---:|---|
{rows}
{location_section}
{warning_section}

> Ce score est une indication textuelle ; il ne mesure pas le niveau réel du candidat.
"""


HTML_TEMPLATE = Environment(autoescape=select_autoescape(default=True)).from_string("""<!doctype html>
<html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>OfferMatch — {{ offer }}</title>
<style>body{font:16px system-ui;max-width:850px;margin:3rem auto;padding:0 1rem;color:#182230} .score{font-size:2rem;color:#2157a5} li{padding:.35rem} .present{color:#126b3a}.missing{color:#a52b2b} table{border-collapse:collapse}td,th{padding:.5rem 1rem;border:1px solid #ddd}</style>
<h1>Analyse OfferMatch — {{ offer }}</h1><p>Candidat : <strong>{{ candidate_name }}</strong></p><p class="score">{{ score }}/100 · {{ interpretation }}</p>
<p>Couverture C : {{ coverage }} · Similarité T : {{ similarity }}</p>
<p>Formule : 100 × ({{ coverage_weight }} × C + {{ text_weight }} × T). Sans compétence reconnue, score basé sur T seul.</p>
{% if warning %}<p role="status">{{ warning }}</p>{% endif %}
<h2 class="present">Compétences présentes</h2><ul>{% for skill in present %}<li>{{ skill }}</li>{% else %}<li>Aucune</li>{% endfor %}</ul>
<h2 class="missing">Compétences manquantes (à apprendre, pas à présenter comme acquises)</h2><ul>{% for skill in missing %}<li>{{ skill }}</li>{% else %}<li>Aucune</li>{% endfor %}</ul>
<h2>Pondération appliquée</h2><table><tr><th>Compétence</th><th>Poids</th><th>Motif</th></tr>{% for skill, weight in weights.items() %}<tr><td>{{ skill }}</td><td>{{ weight }}</td><td>{{ weight_reasons[skill] }}</td></tr>{% endfor %}</table>
{% if locations %}<h2>Où apparaissent les compétences dans le CV</h2><ul>{% for skill, sections in locations.items() %}<li>{{ skill }} : {{ sections|join(', ') }}</li>{% endfor %}</ul>{% endif %}
<p><small>Ce score est une indication textuelle et ne mesure pas le niveau réel du candidat.</small></p></html>""")


def render_html(result: Analysis, offer_name: str = "Offre") -> str:
    data = as_data(result, offer_name)
    data["coverage"] = f"{result.coverage:.1%}"
    data["similarity"] = f"{result.text_similarity:.1%}"
    data["coverage_weight"] = f"{result.coverage_weight:g}"
    data["text_weight"] = f"{result.text_weight:g}"
    data["weight_reasons"] = result.weight_reasons or {}
    return HTML_TEMPLATE.render(**data)


def render(result: Analysis, format: str, offer_name: str = "Offre") -> str:
    if format == "json":
        return render_json(result, offer_name)
    if format in ("md", "markdown"):
        return render_markdown(result, offer_name)
    if format == "html":
        return render_html(result, offer_name)
    raise ValueError(f"Format inconnu : {format}")

"""Explainable skill coverage and TF-IDF similarity scoring."""

import re
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from offermatch.skills import extract_skills, normalize


@dataclass
class Analysis:
    score: float
    coverage: float
    text_similarity: float
    present: list[str]
    missing: list[str]
    weights: dict[str, int]
    warning: str | None = None
    locations: dict[str, list[str]] | None = None
    weight_reasons: dict[str, str] | None = None
    coverage_weight: float = 0.7
    text_weight: float = 0.3
    candidate_name: str = "Non détecté"


def _weight_for(skill: str, offer: str, skills: dict[str, list[str]]) -> tuple[int, str]:
    """Give higher weight when a skill appears near a requirements heading."""
    aliases = skills[skill]
    offer_lines = offer.splitlines()
    for index, line in enumerate(offer_lines):
        normalized_line = normalize(line)
        for alias in aliases:
            candidate = normalize(alias)
            match = (
                re.search(
                    rf"(?<![a-z0-9+#]){re.escape(candidate)}(?![a-z0-9+#])",
                    normalized_line,
                )
                if candidate
                else None
            )
            if match:
                prefix = normalized_line[:match.start()]
                context = re.split(r"[.!?;]", prefix)[-1]
                if index and not context.strip():
                    context = normalize(offer_lines[index - 1])
                if any(word in context for word in ("requis", "competences", "technologies", "required", "skills")):
                    return 2, "Mentionnée près d'une rubrique de compétences requises."
    return 1, "Mentionnée dans l'offre sans marqueur de priorité détecté."


def analyze(
    cv: str,
    offer: str,
    skills: dict[str, list[str]],
    locations=None,
    coverage_weight: float = 0.7,
    text_weight: float = 0.3,
    candidate_name: str | None = None,
) -> Analysis:
    if not 0 <= coverage_weight <= 1 or not 0 <= text_weight <= 1:
        raise ValueError("Les poids doivent être compris entre 0 et 1.")
    if abs(coverage_weight + text_weight - 1) > 1e-9:
        raise ValueError("Les poids de couverture et de similarité doivent totaliser 1.")
    requested = extract_skills(offer, skills)
    found = extract_skills(cv, skills)
    present = sorted(requested & found, key=str.casefold)
    missing = sorted(requested - found, key=str.casefold)
    weighted = {skill: _weight_for(skill, offer, skills) for skill in sorted(requested)}
    weights = {skill: value[0] for skill, value in weighted.items()}
    reasons = {skill: value[1] for skill, value in weighted.items()}
    total_weight = sum(weights.values())
    coverage = sum(weights[skill] for skill in present) / total_weight if total_weight else 0.0
    try:
        matrix = TfidfVectorizer().fit_transform([cv, offer])
        similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0, 0])
    except ValueError:
        similarity = 0.0
    score = 100 * (coverage_weight * coverage + text_weight * similarity) if requested else 100 * similarity
    warning = "Aucune compétence de l'offre reconnue ; le score repose uniquement sur la similarité textuelle." if not requested else None
    return Analysis(
        round(score, 2), round(coverage, 4), round(similarity, 4), present, missing,
        weights, warning, locations, reasons, coverage_weight, text_weight,
        candidate_name or "Non détecté",
    )

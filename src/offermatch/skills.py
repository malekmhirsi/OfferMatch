"""Text normalization and configurable skill extraction."""

import re
import unicodedata
from pathlib import Path

import yaml

DEFAULT_SKILLS = Path(__file__).resolve().parent / "skills.yaml"
if not DEFAULT_SKILLS.is_file():
    DEFAULT_SKILLS = Path(__file__).resolve().parents[2] / "data" / "skills.yaml"


def normalize(text: str) -> str:
    """Lowercase, remove accents and normalize punctuation/whitespace."""
    folded = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(char for char in folded if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9+#.]+", " ", plain).strip()


def load_skills(path: str | Path | None = None) -> dict[str, list[str]]:
    """Load canonical skills and aliases from YAML."""
    source = Path(path) if path else DEFAULT_SKILLS
    if not source.is_file():
        raise FileNotFoundError(f"Dictionnaire de compétences introuvable : {source}")
    data = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise TypeError("Le dictionnaire YAML doit être un objet de compétences.")
    result: dict[str, list[str]] = {}
    for name, aliases in data.items():
        if isinstance(aliases, str):
            aliases = [aliases]
        if not isinstance(aliases, list):
            raise TypeError(f"Les synonymes de {name} doivent former une liste.")
        result[str(name)] = [str(name), *(str(alias) for alias in aliases)]
    return result


def extract_skills(text: str, skills: dict[str, list[str]]) -> set[str]:
    """Find canonical skills using whole-token alias matching."""
    normalized = f" {normalize(text)} "
    found = set()
    for canonical, aliases in skills.items():
        for alias in aliases:
            candidate = normalize(alias)
            if candidate and re.search(
                rf"(?<![a-z0-9+#]){re.escape(candidate)}(?![a-z0-9+#])", normalized
            ):
                found.add(canonical)
                break
    return found


def skill_sections(text: str, skills: dict[str, list[str]]) -> dict[str, list[str]]:
    """Return likely CV sections where each detected skill appears."""
    headings = {
        "competences": "Compétences", "competences techniques": "Compétences",
        "competences informatiques": "Compétences", "skills": "Compétences",
        "technical skills": "Compétences", "hard skills": "Compétences",
        "projets": "Projets", "projets academiques": "Projets", "projects": "Projets",
        "experience": "Expérience", "experiences": "Expérience",
        "experience professionnelle": "Expérience", "professional experience": "Expérience",
        "formation": "Formation", "formation academique": "Formation",
        "education": "Formation", "education and training": "Formation",
        "langues": "Langues", "languages": "Langues",
    }
    current = "Autre"
    locations: dict[str, list[str]] = {}
    for line in text.splitlines():
        key = normalize(line.strip(" #:-•*"))
        if key in headings:
            current = headings[key]
        elif len(key) <= 48:
            # Accepte des titres enrichis tels que « Compétences techniques / outils ».
            for heading, section in headings.items():
                if key.startswith(f"{heading} "):
                    current = section
                    break
        for skill in extract_skills(line, skills):
            locations.setdefault(skill, [])
            if current not in locations[skill]:
                locations[skill].append(current)
    return locations

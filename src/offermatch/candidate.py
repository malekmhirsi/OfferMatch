"""Best-effort candidate name detection from the beginning of a CV."""

import re

from offermatch.skills import normalize


_NON_NAME_HEADINGS = {
    "cv", "curriculum vitae", "resume", "resumé", "profil", "profile",
    "competences", "skills", "experience", "formation", "education", "projets", "projects",
}
_NON_NAME_STARTS = {
    "etudiant", "etudiante", "student", "developer", "developpeur", "developpeuse",
    "ingenieur", "ingenieure", "analyste", "assistant", "assistante", "stagiaire",
    "candidate", "candidat", "software", "full stack", "data analyst",
}


def extract_candidate_name(text: str) -> str | None:
    """Guess a candidate name from the first lines, returning None if uncertain."""
    for raw_line in text.splitlines()[:12]:
        line = raw_line.strip().strip("#*• ")
        if not line:
            continue
        # CV headers often place the name before contact details on the same line.
        candidate = re.split(
            r"\s+[|·•—–]\s+|\s{2,}|(?=\s+[A-Za-z0-9._%+-]+@)|(?=\s+https?://)",
            line,
            maxsplit=1,
        )[0].strip(" ,;:-")
        normalized = normalize(candidate)
        if not normalized or normalized in _NON_NAME_HEADINGS or any(
            normalized == heading or normalized.startswith(f"{heading} ")
            for heading in _NON_NAME_STARTS
        ):
            continue
        if any(char.isdigit() for char in candidate) or "@" in candidate or "www." in candidate.casefold():
            continue
        words = candidate.split()
        if not 2 <= len(words) <= 4 or len(candidate) > 60:
            continue
        # Names generally contain letters, apostrophes, hyphens, or periods only.
        if not all(re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ'.’\-]*", word) for word in words):
            continue
        return candidate
    return None

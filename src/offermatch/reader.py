"""Read CV and offer documents."""

from pathlib import Path

import pdfplumber


def read_cv(path: str | Path) -> str:
    """Extract text from a PDF CV."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"CV introuvable : {file_path}")
    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Le CV doit être un fichier PDF.")
    try:
        with pdfplumber.open(file_path) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages).strip()
    except Exception as exc:
        raise ValueError(f"Impossible de lire le PDF : {exc}") from exc
    if not text:
        raise ValueError("Aucun texte extrait du PDF. Les PDF scannés ne sont pas pris en charge.")
    return text


def read_offer(path: str | Path) -> str:
    """Read a UTF-8 plain text offer."""
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Offre introuvable : {file_path}")
    try:
        return file_path.read_text(encoding="utf-8-sig").strip()
    except UnicodeDecodeError as exc:
        raise ValueError(f"L'offre doit être encodée en UTF-8 : {file_path}") from exc

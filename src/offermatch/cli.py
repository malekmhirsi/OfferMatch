"""OfferMatch command line interface."""

import sys
from html import escape
from pathlib import Path

import typer

from offermatch.candidate import extract_candidate_name
from offermatch.reader import read_cv, read_offer
from offermatch.report import as_data, render
from offermatch.scoring import analyze
from offermatch.skills import load_skills, skill_sections

app = typer.Typer(help="Comparez localement un CV et une ou plusieurs offres.", no_args_is_help=True)
skills_app = typer.Typer(help="Consulter le dictionnaire de compétences.")
app.add_typer(skills_app, name="skills")


def _write(content: str, out: Path | None) -> None:
    if out:
        out.write_text(content, encoding="utf-8")
        typer.echo(f"Rapport écrit dans {out}")
    else:
        typer.echo(content)


@app.command("analyze")
def analyze_command(
    cv: Path = typer.Option(..., exists=True, readable=True, help="CV au format PDF."),
    offer: Path | None = typer.Option(None, exists=True, readable=True, help="Offre texte (sinon stdin)."),
    format: str = typer.Option("md", help="Format de sortie : md, json ou html."),
    out: Path | None = typer.Option(None, help="Chemin du rapport (stdout par défaut)."),
    skills_file: Path | None = typer.Option(None, help="Dictionnaire YAML personnalisé."),
    coverage_weight: float = typer.Option(0.7, min=0, max=1, help="Poids de la couverture des compétences."),
    text_weight: float = typer.Option(0.3, min=0, max=1, help="Poids de la similarité des textes."),
    candidate_name: str | None = typer.Option(None, help="Nom à afficher si le nom du CV est mal détecté."),
) -> None:
    """Analyser un CV face à une offre."""
    try:
        cv_text = read_cv(cv)
        offer_text = read_offer(offer) if offer else sys.stdin.read()
        if not offer_text.strip():
            raise ValueError("Aucune offre fournie : utilisez --offer ou l'entrée standard.")
        dictionary = load_skills(skills_file)
        locations = skill_sections(cv_text, dictionary)
        result = analyze(
            cv_text, offer_text, dictionary, locations, coverage_weight, text_weight,
            candidate_name=candidate_name or extract_candidate_name(cv_text),
        )
        _write(render(result, format, offer.stem if offer else "Entrée standard"), out)
    except (OSError, ValueError) as exc:
        typer.echo(f"Erreur : {exc}", err=True)
        raise typer.Exit(code=1) from exc


@app.command()
def rank(
    cv: Path = typer.Option(..., exists=True, readable=True, help="CV au format PDF."),
    offers: Path = typer.Option(..., exists=True, file_okay=False, readable=True, help="Dossier d'offres .txt."),
    format: str = typer.Option("md", help="Format de sortie : md, json ou html."),
    out: Path | None = typer.Option(None, help="Chemin du rapport."),
    skills_file: Path | None = typer.Option(None, help="Dictionnaire YAML personnalisé."),
    coverage_weight: float = typer.Option(0.7, min=0, max=1, help="Poids de la couverture des compétences."),
    text_weight: float = typer.Option(0.3, min=0, max=1, help="Poids de la similarité des textes."),
    candidate_name: str | None = typer.Option(None, help="Nom à afficher si le nom du CV est mal détecté."),
) -> None:
    """Classer les offres texte par score décroissant."""
    try:
        cv_text = read_cv(cv)
        dictionary = load_skills(skills_file)
        paths = sorted(offers.glob("*.txt"))
        if not paths:
            raise ValueError(f"Aucune offre .txt dans {offers}")
        results = [
            (
                path,
                analyze(
                    cv_text, read_offer(path), dictionary, skill_sections(cv_text, dictionary),
                    coverage_weight, text_weight, candidate_name or extract_candidate_name(cv_text),
                ),
            )
            for path in paths
        ]
        results.sort(key=lambda item: item[1].score, reverse=True)
        if format == "json":
            import json
            content = json.dumps(
                [{"rank": index, **as_data(result, path.name)} for index, (path, result) in enumerate(results, 1)],
                ensure_ascii=False, indent=2,
            )
        elif format in ("md", "markdown"):
            candidate_name = results[0][1].candidate_name
            content = f"# Classement des offres\n\nCandidat : **{candidate_name}**\n\n" + "\n".join(f"{i}. **{p.name}** — {r.score}/100 ({r.present and ', '.join(r.present) or 'aucune compétence détectée'})" for i, (p, r) in enumerate(results, 1))
        elif format == "html":
            candidate_name = results[0][1].candidate_name
            content = (
                "<!doctype html><html lang='fr'><meta charset='utf-8'><title>Classement OfferMatch</title>"
                f"<h1>Classement des offres</h1><p>Candidat : {escape(candidate_name)}</p><ol>"
                + "".join(
                    f"<li>{escape(path.name)} — {result.score}/100</li>" for path, result in results
                )
                + "</ol></html>"
            )
        else:
            raise ValueError(f"Format inconnu : {format}")
        _write(content, out)
    except (OSError, ValueError) as exc:
        typer.echo(f"Erreur : {exc}", err=True)
        raise typer.Exit(code=1) from exc


@skills_app.command("list")
def list_skills(skills_file: Path | None = typer.Option(None, help="Dictionnaire YAML personnalisé.")) -> None:
    """Afficher les compétences et synonymes connus."""
    try:
        for name, aliases in load_skills(skills_file).items():
            typer.echo(f"{name}: {', '.join(aliases[1:]) or 'aucun synonyme'}")
    except (OSError, ValueError) as exc:
        typer.echo(f"Erreur : {exc}", err=True)
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    app()

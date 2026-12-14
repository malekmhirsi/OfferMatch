# OfferMatch

OfferMatch compare localement un CV PDF à une ou plusieurs offres de stage. Il calcule un score explicable, repère les compétences déjà présentes et signale celles qui sont à apprendre. Une compétence manquante ne doit jamais être ajoutée au CV comme si elle était acquise.

## Installation

Python 3.10 ou plus est requis.

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux/macOS : source .venv/bin/activate
pip install .
```

Avec Docker :

```bash
docker build -t offermatch .
docker run --rm -v "${PWD}:/work" -w /work offermatch analyze --cv cv.pdf --offer offre.txt
```

## Utilisation

```bash
offermatch analyze --cv cv.pdf --offer samples/offers/frontend.txt
offermatch analyze --cv cv.pdf --offer samples/offers/frontend.txt --format json --out rapport.json
offermatch analyze --cv cv.pdf --offer samples/offers/frontend.txt --format html --out rapport.html
offermatch analyze --cv cv.pdf --offer samples/offers/frontend.txt --coverage-weight 0.6 --text-weight 0.4
offermatch analyze --cv cv.pdf --format md < samples/offers/frontend.txt
offermatch rank --cv cv.pdf --offers samples/offers --format md
offermatch skills list
```

`analyze` accepte une offre en UTF-8 via `--offer` ou stdin. `rank` lit les fichiers `.txt` du dossier et les classe du meilleur score au plus faible. `--format` accepte `md`, `json` et `html`; sans `--out`, le rapport est écrit sur stdout. Les erreurs (fichier manquant, PDF sans texte extractible, format invalide) renvoient un code non nul.

Un CV PDF entièrement fictif est fourni dans [`samples/cv_fictif.pdf`](samples/cv_fictif.pdf) pour essayer la commande. Il contient une couche de texte extractible. Aucun document personnel n'est inclus dans les exemples.

OfferMatch essaie de détecter le nom dans les premières lignes du CV et l'ajoute aux rapports et au classement. Si le nom n'est pas détecté correctement, indiquez-le avec `--candidate-name "Prénom Nom"`.

## Le score

Le score va de 0 à 100 : `100 × (0,7 × C + 0,3 × T)`. `C` est la couverture pondérée des compétences reconnues dans l'offre ; les mentions proches de « requis », « compétences » ou « technologies » valent 2, les autres valent 1. `T` est la similarité cosinus des vecteurs TF-IDF calculée localement. Si aucune compétence demandée n'est reconnue, le score repose sur `T` seul et le rapport l'indique. À partir de 70, la correspondance est bonne ; de 40 à 69, moyenne ; en dessous de 40, faible.

Le résultat est une indication basée sur les mots du document. Il ne mesure ni le niveau réel d'une personne ni toutes les exigences d'un poste. Les PDF scannés sans couche texte ne sont pas pris en charge. La détection de sections reconnaît plusieurs variantes de titres usuels en français et en anglais, mais peut manquer les mises en page atypiques.

Les coefficients du score sont configurables avec `--coverage-weight` et `--text-weight`; ils doivent totaliser 1. Par exemple, `--coverage-weight 0.6 --text-weight 0.4` donne davantage d'importance à la similarité textuelle. Le rapport explique aussi pourquoi une compétence a reçu un poids 1 ou 2.

## Dictionnaire

Les compétences et leurs synonymes sont maintenus dans [`data/skills.yaml`](data/skills.yaml). Le dictionnaire couvre des technologies courantes, des synonymes français/anglais et quelques compétences transversales. Modifiez le YAML pour l'étendre ou passez un fichier alternatif avec `--skills-file chemin.yaml`. Les correspondances s'effectuent sur des mots entiers après mise en minuscules et retrait des accents.

## Exemples de rapports

Des exemples synthétiques sont disponibles dans [`samples/reports/`](samples/reports/). Ils ne contiennent aucune donnée réelle.

### Aperçu du rapport HTML

Le rapport présente le score, les compétences reconnues et celles à apprendre :

![Exemple de rapport HTML OfferMatch](docs/images/rapport-exemple.png)

## Développement

```bash
pip install -e ".[dev]"
pytest --cov=offermatch.scoring --cov-fail-under=80
ruff check src tests
```

GitHub Actions exécute les tests, Ruff et la construction Docker à chaque push et pull request.

## Confidentialité

Le mode normal fonctionne hors ligne : aucun CV ni texte d'offre n'est envoyé à un service externe. Le mode IA optionnel décrit dans le cahier des charges n'est pas inclus dans cette version. Les échantillons du dépôt sont fictifs.

## Licence

MIT. Voir [LICENSE](LICENSE).

## Auteurs

- Mohamed Malek Mhirsi – [@malekmhirsi](https://github.com/malekmhirsi)
- Abdelmoemen Tiliouine – [@moemen37](https://github.com/moemen37)

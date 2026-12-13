# Propositions à ajouter au cahier des charges

## Exigences fonctionnelles

**F13 — Pondération configurable du score (Should).** L'utilisateur peut régler le poids de la couverture des compétences et celui de la similarité textuelle. Les deux coefficients sont compris entre 0 et 1 et leur somme doit être égale à 1. Les valeurs par défaut restent 0,7 et 0,3. Une valeur invalide entraîne un message d'erreur clair.

**F14 — Explication des poids et des coefficients (Should).** Le rapport affiche les coefficients utilisés et, pour chaque compétence demandée, son poids ainsi que la raison de ce poids. Le rapport conserve le cas limite prévu : si aucune compétence n'est reconnue, le score repose sur la similarité textuelle et l'avertissement l'indique.

**F15 — Détection élargie des sections du CV (Should).** La détection reconnaît les titres usuels en français et en anglais, sans tenir compte des majuscules, des accents, de marqueurs Markdown ou de précisions après le titre. Elle couvre au minimum les rubriques compétences, projets, expérience, formation et langues. Chaque compétence détectée est associée à une ou plusieurs rubriques, ou à « Autre » si aucune rubrique n'est identifiée.

**F16 — Dictionnaire bilingue extensible (Should).** Le dictionnaire fourni comprend des synonymes français et anglais pour les compétences techniques courantes. L'utilisateur peut toujours ajouter ou modifier des compétences dans son fichier YAML personnalisé. Les correspondances doivent respecter les limites de mots et éviter les synonymes trop génériques qui créent des faux positifs.

**F17 — Identification du candidat dans les résultats (Should).** L'outil tente d'extraire le nom du candidat depuis les premières lignes du CV et l'affiche dans les rapports Markdown, JSON et HTML ainsi que dans le classement. Si aucun nom n'est détecté avec suffisamment de confiance, le résultat indique « Non détecté ». L'utilisateur peut fournir une valeur de remplacement avec `--candidate-name`. Le nom reste traité localement.

## Exigences non fonctionnelles

**N5 — Vérification multiplateforme.** L'intégration continue exécute les vérifications de style et les tests sous Python 3.10 et une version récente de Python, sur Windows, macOS et Linux. La construction Docker est vérifiée sous Linux.

## Critères d'acceptation à ajouter

- Des titres tels que `COMPETENCES`, `Compétences techniques`, `Projects`, `Expérience professionnelle` et `Formation` sont associés à la bonne section, avec ou sans accents et majuscules.
- Une compétence figurant sous une rubrique reconnue apparaît avec cette rubrique dans le rapport ; une compétence hors rubrique est signalée comme « Autre ».
- `--coverage-weight 0.6 --text-weight 0.4` produit le score selon ces coefficients, et le rapport les affiche.
- Des coefficients négatifs, supérieurs à 1 ou dont la somme diffère de 1 sont refusés avec une explication.
- Le rapport indique pourquoi le poids d'une compétence vaut 1 ou 2.
- Le nom détectable en tête du CV figure dans les rapports des trois formats et dans les sorties de `rank`; en cas d'échec, « Non détecté » ou la valeur donnée avec `--candidate-name` est affichée.
- Les tests couvrent les variantes de titres, les synonymes, les coefficients valides et invalides, et les trois formats de rapport.
- La CI vérifie les tests et Ruff sur les plateformes prévues, et construit l'image Docker.

## Limites à documenter

Les PDF scannés, l'OCR et l'analyse fiable des mises en page complexes restent hors du périmètre de cette version. Ils pourront faire l'objet d'une exigence ultérieure, avec des tests sur des documents fictifs et une mesure explicite de la qualité d'extraction.

# Dictionnaire de données — Satisfaction du support IT (DSI)

Fichier décrit : `data/processed/dataset_complet.csv` (produit par `src/prepare.py`, encodage `utf-8-sig`).
Source : réponses du formulaire en ligne (Form) exportées vers Excel, conservées dans `data/raw/` (non versionné).
Après suppression d'un doublon exact : 711 lignes × 15 colonnes.

## Colonnes

| # | Nom | Type | Valeurs / échelle | Signification | Rôle |
|---|---|---|---|---|---|
| 1 | `profil` | catégorielle (texte) | `Chef de projet`, `Développeur`, `Manager fonctionnel` | Profil professionnel du répondant | **feature** |
| 2 | `frequence` | catégorielle (texte) | `Rarement`, `Environ une fois par mois`, `Environ une fois par semaine`, `Plusieurs fois par semaine` (ordonnée) | Fréquence de recours au support IT | **feature** |
| 3 | `canal` | catégorielle (texte) | `E-mail`, `Portail GLPI`, `Sur place (bureau du support)`, `Téléphone / Teams` | Canal habituellement utilisé pour contacter le support | **feature** |
| 4 | `prise_en_charge` | entier | 1 à 5 (1 = très faible, 5 = très élevé) | Temps de prise en charge des tickets (évaluation 1-5) | **feature** |
| 5 | `resolution` | entier | 1 à 5 | Temps de résolution des tickets (évaluation 1-5) | **feature** |
| 6 | `communication` | entier | 1 à 5 | Communication du support : clarté, réactivité, courtoisie (évaluation 1-5) | **feature** |
| 7 | `suivi` | entier | 1 à 5 | Suivi des tickets : mises à jour, relances, clôture (évaluation 1-5) | **feature** |
| 8 | `salles_reunion` | entier | 1 à 5 | Salles de réunion : équipement, disponibilité, fonctionnement (évaluation 1-5) | **feature** |
| 9 | `reseau` | entier | 1 à 5 | Qualité du réseau : Wi-Fi, LAN, VPN, stabilité (évaluation 1-5) | **feature** |
| 10 | `materiel` | entier | 1 à 5 | Qualité du matériel : PC, écrans, périphériques (évaluation 1-5) | **feature** |
| 11 | `qualite_support` | entier | 1 à 5 | Qualité globale du support (évaluation 1-5 ; forte corrélation, environ 0,82, avec `satisfaction`) | **feature** (provisoire : décision finale en M3, test avec/sans) |
| 12 | `satisfaction` | entier | 1 à 5 (issu de libellés « 4 - Satisfait », seul le chiffre est conservé) | Niveau de satisfaction globale vis-à-vis du support IT de la DSI | **exclue** : sert à construire la cible, jamais une feature (fuite) ; conservée pour l'analyse (M2) |
| 13 | `reutilisation` | entier | 1 à 4 : 1 = Non, certainement pas ; 2 = Probablement pas ; 3 = Probablement ; 4 = Oui, certainement | Referiez-vous appel au support IT pour un prochain besoin ? (intention de réutilisation) | **exclue** : autre mesure de l'attitude, conséquence et non cause (fuite) |
| 14 | `commentaire` | texte libre | libre, peut être vide (seule colonne avec valeurs manquantes autorisées) | Commentaire libre : points positifs, difficultés rencontrées ou suggestions d'amélioration | **exclue** : texte non structuré, hors périmètre du modèle |
| 15 | `cible` | entier (0/1) | 0 ou 1 | Variable à prédire | **cible** |

## Cible

`cible = 1` si `satisfaction` ≥ 4 (satisfait), `cible = 0` si `satisfaction` ≤ 3. Les neutres (3) sont donc classés 0. Règle volontairement simple, sans reclassement : classes à peu près équilibrées (environ 379 / 333 avant dédoublonnage).

## Anti-fuite

- `satisfaction` définit directement la cible : l'utiliser comme feature reviendrait à donner la réponse au modèle.
- `reutilisation` mesure l'attitude du répondant au même moment que `satisfaction` : c'est une conséquence de la satisfaction, pas une cause.
- Listes exposées dans `src/prepare.py` : `FEATURES` (`profil`, `frequence`, `canal` + 8 critères) et `COLONNES_EXCLUES = ["satisfaction", "reutilisation", "cible", "commentaire"]`. Leur intersection doit rester vide.

## Anonymisation et historique

- Les 2 colonnes d'identité de l'export (ID, nom et prénom) sont supprimées ; aucune donnée personnelle ne figure dans le fichier traité. Le fichier brut reste uniquement dans `data/raw/` (ignoré par `.gitignore`).
- L'ancienne colonne `neutre_reclasse` (contrôle du reclassement des neutres) est abandonnée avec ce reclassement.

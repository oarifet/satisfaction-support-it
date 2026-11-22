# Analyse et visualisation — Support IT (DSI)

> Fichier généré par `src/analyse.py`, ne pas modifier à la main. Commande : `.venv\Scripts\python src/analyse.py`.

## Rappel des données

- **711 réponses** (`data/processed/dataset_complet.csv`, anonymisé, lu en lecture seule).
- Cible : `satisfaction ≥ 4` = satisfait (378), `satisfaction ≤ 3` = non satisfait (333).
- Anti-fuite : `satisfaction`, `cible` et `reutilisation` ne sont utilisées ici que comme variables analysées ; aucune colonne n'est ajoutée au CSV.
- Méthode : corrélations de Spearman, tests non paramétriques, tailles d'effet à côté des p-values, correction de Bonferroni ; lecture « associé à », jamais causale.

## Indicateurs et distribution de la satisfaction

Échantillon : **711** réponses. Les notes sont ordinales (1 à 5) ; moyennes et écarts-types sont donnés à titre indicatif, à lire avec les médianes et quartiles.

### Indicateurs des 8 critères et de la satisfaction

| Variable | Moyenne | Médiane | Écart-type | Min | Q1 | Q3 | Max | % notes ≥ 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `prise_en_charge` | 3.64 | 4.0 | 0.97 | 1 | 3.0 | 4.0 | 5 | 56.8 |
| `resolution` | 3.37 | 3.0 | 0.98 | 1 | 3.0 | 4.0 | 5 | 44.6 |
| `communication` | 3.73 | 4.0 | 0.94 | 1 | 3.0 | 4.0 | 5 | 61.9 |
| `suivi` | 3.46 | 3.0 | 1.00 | 1 | 3.0 | 4.0 | 5 | 49.6 |
| `salles_reunion` | 3.33 | 3.0 | 1.00 | 1 | 3.0 | 4.0 | 5 | 44.4 |
| `reseau` | 3.26 | 3.0 | 0.98 | 1 | 3.0 | 4.0 | 5 | 43.3 |
| `materiel` | 3.60 | 4.0 | 0.95 | 1 | 3.0 | 4.0 | 5 | 55.4 |
| `qualite_support` | 3.57 | 4.0 | 0.85 | 1 | 3.0 | 4.0 | 5 | 54.6 |
| `satisfaction` | 3.55 | 4.0 | 0.90 | 1 | 3.0 | 4.0 | 5 | 53.2 |

### Distribution des notes par critère (%)

| Critère | Note 1 (%) | Note 2 (%) | Note 3 (%) | Note 4 (%) | Note 5 (%) |
|---|---:|---:|---:|---:|---:|
| `communication` | 1.7 | 7.2 | 29.3 | 39.8 | 22.1 |
| `prise_en_charge` | 1.4 | 10.5 | 31.2 | 36.3 | 20.5 |
| `materiel` | 1.5 | 10.3 | 32.8 | 37.6 | 17.9 |
| `qualite_support` | 1.3 | 7.7 | 36.4 | 41.9 | 12.7 |
| `suivi` | 3.2 | 12.2 | 34.9 | 34.2 | 15.5 |
| `resolution` | 3.1 | 14.2 | 38.1 | 31.4 | 13.2 |
| `salles_reunion` | 3.1 | 17.3 | 35.2 | 32.2 | 12.2 |
| `reseau` | 3.8 | 18.1 | 34.7 | 34.5 | 8.9 |

![Distribution des critères](figures/m2_distribution_criteres.png)

### Satisfaction globale et classe cible

![Satisfaction selon la classe cible](figures/m2_satisfaction_classes.png)

### Satisfaction × réutilisation (effectifs)

| Satisfaction \ réutilisation | 1 | 2 | 3 | 4 | Total |
|---|---:|---:|---:|---:|---:|
| 1 - Très insatisfait | 4 | 4 | 0 | 0 | 8 |
| 2 - Insatisfait | 14 | 37 | 17 | 4 | 72 |
| 3 - Neutre | 16 | 67 | 122 | 48 | 253 |
| 4 - Satisfait | 5 | 17 | 119 | 136 | 277 |
| 5 - Très satisfait | 5 | 0 | 14 | 82 | 101 |
| Total | 44 | 125 | 272 | 270 | 711 |

_`reutilisation` est exclue des features (autre mesure de l'attitude, pas une cause) : tableau purement descriptif._

### Constats

- Satisfaction globale : moyenne 3.55, médiane 4, 53.2 % de notes ≥ 4 (378 satisfaits sur 711, 333 non satisfaits).
- Critère le mieux noté (part de notes ≥ 4) : `communication` (61.9 %, moyenne 3.73) ; le moins bien noté : `reseau` (43.3 %, moyenne 3.26).
- Les moyennes des 8 critères vont de 3.26 à 3.73 : profil plutôt modéré, sans critère nettement dominant.
- La note 3 (neutre) est la plus fréquente pour 4 critère(s) sur 8 ; seulement 11.3 % des répondants attribuent 1 ou 2 à la satisfaction globale.
- Les 711 répondants se répartissent en 378 satisfaits (53.2 %) et 333 non satisfaits (46.8 %) : classes presque équilibrées.

## Relations entre critères et facteurs associés à la satisfaction

Corrélations de Spearman (variables ordinales 1-5), n = 711. `satisfaction` est ici une variable analysée, jamais une variable explicative.

### Facteurs associés à la satisfaction

| Critère | ρ (Spearman) | p (ρ) | Moy. satisfaits | Moy. non satisfaits | Rang-bisérial | p Mann-Whitney | p Bonferroni (×8) |
|---|---|---|---|---|---|---|---|
| Qualité du support | 0,80 | < 0,001 | 4,12 | 2,94 | 0,79 | < 0,001 | < 0,001 |
| Suivi | 0,53 | < 0,001 | 3,90 | 2,97 | 0,52 | < 0,001 | < 0,001 |
| Réseau | 0,50 | < 0,001 | 3,66 | 2,81 | 0,48 | < 0,001 | < 0,001 |
| Résolution | 0,49 | < 0,001 | 3,77 | 2,92 | 0,47 | < 0,001 | < 0,001 |
| Communication | 0,47 | < 0,001 | 4,10 | 3,32 | 0,44 | < 0,001 | < 0,001 |
| Prise en charge | 0,46 | < 0,001 | 3,99 | 3,24 | 0,42 | < 0,001 | < 0,001 |
| Matériel | 0,42 | < 0,001 | 3,94 | 3,21 | 0,42 | < 0,001 | < 0,001 |
| Salles de réunion | 0,38 | < 0,001 | 3,63 | 3,00 | 0,35 | < 0,001 | < 0,001 |

Rang-bisérial : comparaison des critères entre satisfaits (≥ 4) et non satisfaits ; > 0 signifie des notes plus élevées chez les satisfaits.

![Facteurs associés à la satisfaction](figures/m2_facteurs_satisfaction.png)

### Corrélations entre critères et colinéarité

![Heatmap de Spearman](figures/m2_heatmap_spearman.png)

Paires avec |ρ| ≥ 0,7 :

| Variable 1 | Variable 2 | ρ |
|---|---|---|
| Qualité du support | Satisfaction | 0,80 |

Facteur d'inflation de la variance (VIF) des 8 critères :

| Critère | VIF |
|---|---|
| Qualité du support | 2,50 |
| Résolution | 1,66 |
| Suivi | 1,60 |
| Communication | 1,53 |
| Prise en charge | 1,52 |
| Matériel | 1,45 |
| Réseau | 1,42 |
| Salles de réunion | 1,41 |

### Constats

- **Facteur le plus associé** : Qualité du support (ρ = 0,80, rang-bisérial = 0,79) ; le moins associé : Salles de réunion (ρ = 0,38).
- **Qualité du support ↔ satisfaction** : ρ = 0,80 (annoncé ≈ 0,82 en M0). Une association forte n'implique pas une cause ; cette variable est candidate à une redondance avec la cible.
- **Colinéarité entre critères** : 0 paire(s) avec |ρ| ≥ 0,7 ; VIF maximal = 2,50 (Qualité du support) (seuil indicatif 5).
- **Tests multiples** : 8 critère(s) sur 8 restent significatifs après correction de Bonferroni (n = 711 : l'ampleur de l'effet compte plus que p).
- **Renvoi M3** : tester explicitement les modèles avec et sans `qualite_support` (tâche T3.5) ; les associations ci-dessus sont descriptives et non causales.

## Comparaison selon le profil, la fréquence et le canal

Échantillon : 711 réponses. Tests non paramétriques ; p-values corrigées par Bonferroni (×3, une famille par type de test). Les tailles d'effet (ε², V de Cramér) sont données à côté de p.

### Profil

| Modalité | n | Satisfaction moyenne | Médiane | % satisfaits |
|---|---:|---:|---:|---:|
| Développeur | 533 | 3,51 | 4,0 | 51,6 |
| Chef de projet | 121 | 3,60 | 4,0 | 53,7 |
| Manager fonctionnel | 57 | 3,81 | 4,0 | 66,7 |

### Fréquence de recours

| Modalité | n | Satisfaction moyenne | Médiane | % satisfaits |
|---|---:|---:|---:|---:|
| Rarement | 127 | 3,57 | 4,0 | 55,9 |
| Environ une fois par mois | 273 | 3,49 | 3,0 | 49,5 |
| Environ une fois par semaine | 201 | 3,61 | 4,0 | 55,7 |
| Plusieurs fois par semaine | 110 | 3,56 | 4,0 | 54,5 |

### Canal utilisé

| Modalité | n | Satisfaction moyenne | Médiane | % satisfaits |
|---|---:|---:|---:|---:|
| Portail GLPI | 344 | 3,50 | 4,0 | 52,6 |
| E-mail | 169 | 3,59 | 4,0 | 53,9 |
| Téléphone / Teams | 157 | 3,53 | 4,0 | 50,3 |
| Sur place (bureau du support) | 41 | 3,88 | 4,0 | 65,8 |

### Tests

| Variable | Kruskal-Wallis H (ddl) | p | p corrigée | ε² | χ² (ddl) | p | p corrigée | V de Cramér |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Profil | 5,91 (2) | 0,052 | 0,156 | 0,006 | 4,72 (2) | 0,095 | 0,284 | 0,081 |
| Fréquence de recours | 2,42 (3) | 0,491 | 1,000 | 0,000 | 2,51 (3) | 0,474 | 1,000 | 0,059 |
| Canal utilisé | 6,16 (3) | 0,104 | 0,312 | 0,004 | 3,24 (3) | 0,357 | 1,000 | 0,067 |

_Kruskal-Wallis : `satisfaction` (1-5) selon la variable ; χ² : `cible` (satisfait ou non) selon la variable._

![Part de satisfaits par groupe](figures/m2_satisfaction_par_groupe.png)

### Critères moyens par profil

| Profil | `prise_en_charge` | `resolution` | `communication` | `suivi` | `salles_reunion` | `reseau` | `materiel` | `qualite_support` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Développeur | 3,64 | 3,35 | 3,68 | 3,42 | 3,29 | 3,22 | 3,56 | 3,55 |
| Chef de projet | 3,55 | 3,36 | 3,76 | 3,51 | 3,43 | 3,36 | 3,64 | 3,55 |
| Manager fonctionnel | 3,79 | 3,61 | 4,14 | 3,81 | 3,53 | 3,46 | 3,82 | 3,79 |

![Critères moyens par profil](figures/m2_criteres_par_profil.png)

### Constats

- **Profil** : écart de % de satisfaits entre « Manager fonctionnel » (66,7 %) et « Développeur » (51,6 %) ; la satisfaction n'est pas nettement associée à la variable (H = 5,91, p corrigée 0,156, ε² = 0,006, effet négligeable ; V de Cramér = 0,081).
- **Fréquence de recours** : écart de % de satisfaits entre « Rarement » (55,9 %) et « Environ une fois par mois » (49,5 %) ; la satisfaction n'est pas nettement associée à la variable (H = 2,42, p corrigée 1,000, ε² = 0,000, effet négligeable ; V de Cramér = 0,059).
- **Canal utilisé** : écart de % de satisfaits entre « Sur place (bureau du support) » (65,8 %) et « Téléphone / Teams » (50,3 %) ; la satisfaction n'est pas nettement associée à la variable (H = 6,16, p corrigée 0,312, ε² = 0,004, effet négligeable ; V de Cramér = 0,067).
- **Limite** : petits groupes (n < 50) à interpréter avec prudence : « Sur place (bureau du support) » (41).
- Ces comparaisons sont descriptives : un écart entre groupes est une association, non une relation de cause à effet.

## Analyse des commentaires

> **Avertissement : faible diversité.** Les 350 commentaires non vides ne contiennent que **35 textes distincts sur 350** ; les 5 textes les plus fréquents couvrent 25,1 % des commentaires. Les comptes par thème reflètent donc surtout la fréquence de quelques phrases répétées : ils décrivent le jeu de données, pas une opinion générale. Voir `questionnaire/collecte.md` (limites).

Méthode : thèmes définis à la main (mots-clés) et tonalité par petit lexique, calculés en mémoire ; aucun modèle. Ces variables ne sont pas écrites dans le dataset et ne seront pas des features en M3. Aucun commentaire n'est recopié ici.

### Thèmes (96,0 % des commentaires non vides rattachés à au moins un thème)

| Thème | n | Satisfaction moyenne | % satisfaits |
|---|---|---|---|
| delais | 115 | 3,55 | 54,8 |
| communication | 97 | 3,87 | 70,1 |
| suivi | 75 | 3,27 | 33,3 |
| reseau | 17 | 3,18 | 41,2 |
| materiel | 7 | 2,00 | 0,0 |
| salles | 14 | 3,00 | 35,7 |
| portail_documentation | 45 | 3,76 | 75,6 |
| disponibilite_contact | 28 | 3,32 | 53,6 |
| remerciement_positif | 132 | 4,08 | 86,4 |

![Commentaires par thème](figures/m2_commentaires_themes.png)

### Tonalité

| Tonalité | n | Satisfaction moyenne | % satisfaits |
|---|---|---|---|
| négative | 121 | 2,70 | 4,1 |
| neutre / mitigée | 97 | 3,36 | 39,2 |
| positive | 132 | 4,26 | 100,0 |

### Mots les plus fréquents (hors mots vides)

| Mot | Occurrences |
|---|---|
| support | 53 |
| tickets | 48 |
| suivi | 47 |
| rapides | 37 |
| correct | 33 |
| demandes | 32 |
| service | 31 |
| communication | 30 |
| delais | 28 |
| satisfait | 28 |
| bonne | 26 |
| portail | 26 |
| tres | 25 |
| ensemble | 22 |
| ameliorer | 21 |

### Avec ou sans commentaire

| Groupe | n | Satisfaction moyenne |
|---|---|---|
| Avec commentaire | 350 | 3,47 |
| Sans commentaire | 361 | 3,63 |

Mann-Whitney : U = 57633, p = 0,032 ; taille d'effet (rang-bisérial) = -0,088.

### Constats

- Diversité : 35 textes distincts pour 350 commentaires (25,1 % pour les 5 plus fréquents).
- Thème le plus présent : « remerciement_positif » (132 commentaires, 86,4 % de satisfaits).
- Tonalité positive associée à 100,0 % de satisfaits (n = 132) contre 4,1 % pour la tonalité négative (n = 121) ; association descriptive, non causale, à interpréter avec prudence vu la faible diversité des textes.
- Rattachement aux thèmes : 96,0 % des commentaires non vides (objectif de 80 % atteint).
- Répondants avec commentaire : satisfaction moyenne 3,47 contre 3,63 sans (effet rang-bisérial -0,088).

## Synthèse et points de prudence

- Facteurs les plus associés à la satisfaction (ρ de Spearman) : Qualité du support (ρ = 0,80), Suivi (ρ = 0,53), Réseau (ρ = 0,50).
- **Colinéarité / quasi-redondance** : `qualite_support` est très corrélée à `satisfaction` (ρ = 0,80 de Spearman) ; sa conservation comme feature sera tranchée en M3 (test avec/sans, T3.5).
- **Commentaires** : seulement 35 textes distincts sur 350 commentaires non vides ; la tonalité est quasi parfaitement liée à la satisfaction (100,0 % de satisfaits pour la tonalité positive (n = 132) contre 4,1 % pour la négative (n = 121)), ce qui reflète surtout la faible diversité des textes : à ne pas surinterpréter.
- **Profil, fréquence, canal** : aucune différence significative après correction.
  - Profil : Kruskal-Wallis p ajustée = 0,156 (ε² = 0,006) ; χ² p ajustée = 0,284 (V de Cramér = 0,081).
  - Fréquence de recours : Kruskal-Wallis p ajustée = 1,000 (ε² = 0,000) ; χ² p ajustée = 1,000 (V de Cramér = 0,059).
  - Canal utilisé : Kruskal-Wallis p ajustée = 0,312 (ε² = 0,004) ; χ² p ajustée = 1,000 (V de Cramér = 0,067).
- Ces résultats décrivent des associations, pas des causes.

## Limites

- **Non causal** : les résultats décrivent des associations observées dans l'échantillon.
- **Variables ordinales** : notes de 1 à 5 ; priorité aux rangs (Spearman, Kruskal-Wallis), moyennes données à titre indicatif.
- **Tests multiples** : correction de Bonferroni appliquée par famille de tests ; avec n = 711, l'ampleur de l'effet compte plus que la p-value.
- **Petit groupe** : le canal « Sur place » (41 réponses) est de faible effectif.
- **Commentaires peu variés** : environ 35 textes distincts pour 350 commentaires non vides ; analyse textuelle limitée.
- **Représentativité non établie** : échantillon de convenance (e-mail, Teams, contact direct, sans tirage aléatoire), formulaire non transmis à l'ensemble des 1500 collaborateurs, taux de réponse réel non calculable (voir `questionnaire/collecte.md`).
- **Cible** : les neutres (note 3) sont classés « non satisfait » (choix de modélisation).

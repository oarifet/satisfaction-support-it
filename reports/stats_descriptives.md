# Statistiques descriptives — premier ensemble de réponses (M1)

_Fichier généré par `src/stats_descriptives.py` à partir de `data/processed/dataset_complet.csv` ; ne pas modifier à la main. Commande : `.venv\Scripts\python src/stats_descriptives.py`._

## Taille de l'échantillon

- Nombre de réponses (après suppression du doublon exact) : **711**

- Taux de réponse : 712 réponses pour un effectif de référence de 1500 collaborateurs ; le formulaire n'ayant pas été transmis à tous, le taux de réponse réel n'est pas calculable (population effectivement contactée non connue)

## Profil des répondants

| Profil | Effectif | % |
|---|---:|---:|
| Développeur | 533 | 75.0 |
| Chef de projet | 121 | 17.0 |
| Manager fonctionnel | 57 | 8.0 |

## Fréquence de recours au support

| Fréquence | Effectif | % |
|---|---:|---:|
| Rarement | 127 | 17.9 |
| Environ une fois par mois | 273 | 38.4 |
| Environ une fois par semaine | 201 | 28.3 |
| Plusieurs fois par semaine | 110 | 15.5 |

## Canal le plus utilisé

| Canal | Effectif | % |
|---|---:|---:|
| Portail GLPI | 344 | 48.4 |
| E-mail | 169 | 23.8 |
| Téléphone / Teams | 157 | 22.1 |
| Sur place (bureau du support) | 41 | 5.8 |

![Profil, fréquence et canal](figures/m1_profil_frequence_canal.png)

## Satisfaction globale

| Satisfaction | Effectif | % |
|---|---:|---:|
| 1 - Très insatisfait | 8 | 1.1 |
| 2 - Insatisfait | 72 | 10.1 |
| 3 - Neutre | 253 | 35.6 |
| 4 - Satisfait | 277 | 39.0 |
| 5 - Très satisfait | 101 | 14.2 |

![Distribution de la satisfaction](figures/m1_satisfaction.png)

## Cible binaire

| Cible | Effectif | % |
|---|---:|---:|
| 0 - Non satisfait (satisfaction ≤ 3) | 333 | 46.8 |
| 1 - Satisfait (satisfaction ≥ 4) | 378 | 53.2 |

## Critères notés de 1 à 5

| Critère | Moyenne | Médiane | Écart-type |
|---|---:|---:|---:|
| `prise_en_charge` | 3.64 | 4.0 | 0.97 |
| `resolution` | 3.37 | 3.0 | 0.98 |
| `communication` | 3.73 | 4.0 | 0.94 |
| `suivi` | 3.46 | 3.0 | 1.00 |
| `salles_reunion` | 3.33 | 3.0 | 1.00 |
| `reseau` | 3.26 | 3.0 | 0.98 |
| `materiel` | 3.60 | 4.0 | 0.95 |
| `qualite_support` | 3.57 | 4.0 | 0.85 |

_L'analyse détaillée (corrélations, comparaisons par profil) est traitée en M2._

## Commentaires libres

- Commentaires non vides : **350** sur 711

- Commentaires distincts : **35** (peu de variété : à signaler et à ne pas surinterpréter)

# Modélisation prédictive — Support IT (DSI)

> Fichier généré par `src/train.py`, ne pas modifier à la main. Commande : `.venv\Scripts\python src/train.py`.

## 1. Données et cible

- **711 réponses** (`data/processed/dataset_complet.csv`, anonymisé).
- Cible : `satisfaction ≥ 4` = satisfait (378), `satisfaction ≤ 3` = non satisfait (333) ; classes quasi équilibrées (53.2 % de satisfaits).
- Variables explicatives : `profil`, `frequence`, `canal`, `prise_en_charge`, `resolution`, `communication`, `suivi`, `salles_reunion`, `reseau`, `materiel`, `qualite_support` (3 catégorielles, 8 critères notés de 1 à 5 dont qualite_support, retirée du modèle retenu).
- Exclues (anti-fuite) : `cible`, `commentaire`, `reutilisation`, `satisfaction`.

## 2. Protocole

- Découpage stratifié 80/20 (graine 42), fait une seule fois avant tout prétraitement : 568 lignes d'entraînement, 143 de test.
- Prétraitement dans un `Pipeline` : one-hot sur les 3 catégorielles, standardisation des critères, ajustés uniquement sur les données d'entraînement de chaque pli.
- Comparaison par validation croisée stratifiée à 5 plis sur l'entraînement ; réglage de chaque modèle par `GridSearchCV` dans cette même validation croisée.
- Métrique de sélection : F1 macro. Grilles de réglage :

- `baseline` : aucun réglage
- `regression_logistique` : C ∈ [0.01, 0.1, 1, 10]
- `random_forest` : max_depth ∈ [None, 5, 10], min_samples_leaf ∈ [1, 5]
- `gradient_boosting` : n_estimators ∈ [100, 200], learning_rate ∈ [0.05, 0.1], max_depth ∈ [2, 3]

- Le test n'est évalué qu'une seule fois, sur le seul modèle retenu, après le choix.

## 3. Comparaison en validation croisée

Moyenne ± écart-type sur les 5 plis, meilleur réglage de chaque modèle (n = 568).

| Jeu | Modèle | F1 macro | Précision macro | Rappel macro | ROC-AUC | Accuracy |
|---|---|---|---|---|---|---|
| avec qualite_support | baseline | 0.347 ± 0.001 | 0.266 ± 0.002 | 0.500 ± 0.000 | 0.500 ± 0.000 | 0.532 ± 0.003 |
| avec qualite_support | regression_logistique | 0.846 ± 0.034 | 0.848 ± 0.035 | 0.846 ± 0.034 | 0.915 ± 0.022 | 0.847 ± 0.034 |
| avec qualite_support | random_forest | 0.858 ± 0.028 | 0.860 ± 0.029 | 0.858 ± 0.027 | 0.921 ± 0.026 | 0.859 ± 0.028 |
| avec qualite_support | gradient_boosting | 0.867 ± 0.031 | 0.869 ± 0.032 | 0.867 ± 0.031 | 0.921 ± 0.018 | 0.868 ± 0.031 |
| sans qualite_support | baseline | 0.347 ± 0.001 | 0.266 ± 0.002 | 0.500 ± 0.000 | 0.500 ± 0.000 | 0.532 ± 0.003 |
| sans qualite_support | regression_logistique | 0.758 ± 0.029 | 0.769 ± 0.034 | 0.758 ± 0.028 | 0.847 ± 0.034 | 0.762 ± 0.030 |
| sans qualite_support | random_forest | 0.751 ± 0.011 | 0.754 ± 0.010 | 0.751 ± 0.011 | 0.841 ± 0.024 | 0.753 ± 0.010 |
| sans qualite_support | gradient_boosting | 0.736 ± 0.028 | 0.738 ± 0.028 | 0.736 ± 0.028 | 0.828 ± 0.027 | 0.738 ± 0.028 |

![Comparaison des modèles en validation croisée](figures/m3_comparaison_cv.png)

## 4. Sensibilité avec ou sans qualite_support

| Modèle | F1 avec | F1 sans | Δ F1 | Δ ROC-AUC |
|---|---|---|---|---|
| baseline | 0.347 | 0.347 | +0.000 | +0.000 |
| regression_logistique | 0.846 | 0.758 | +0.088 | +0.068 |
| random_forest | 0.858 | 0.751 | +0.107 | +0.080 |
| gradient_boosting | 0.867 | 0.736 | +0.131 | +0.093 |

Se passer de `qualite_support` coûte de 0.088 à 0.131 de F1 macro selon le modèle (Δ F1 = jeu complet − jeu sans qualite_support).

## 5. Contrôles anti-fuite

- `charger_xy` refuse toute colonne exclue (`satisfaction`, `reutilisation`, `cible`, `commentaire`) et toute colonne qui n'est pas une variable explicative.
- Aucun ajustement hors `Pipeline` ; découpage avant tout prétraitement ; aucune fonction de comparaison ne reçoit le jeu de test.
- Thèmes et tonalité des commentaires jamais utilisés comme variables.
- Cible permutée : F1 macro CV = 0.514 ± 0.017 (n = 568), proche de 0.5 attendu au hasard : pas de fuite structurelle détectée par ce contrôle.

## 6. Modèle retenu et justification

- Modèle : **regression_logistique**, jeu **sans qualite_support**.
- Hyperparamètres : C = 0.01.
- Justification : jeu sans qualite_support retenu (meilleur F1 macro CV 0.758 >= baseline + 0.10 = 0.447) ; regression_logistique a le meilleur F1 macro CV (0.758).
- Règle fixée avant le test : 1) Jeu de features : on retient « sans qualite_support » (cette variable est presque une seconde mesure globale de la satisfaction, rho = 0,80 : un modèle qui l'utilise reformule surtout la cible et ses explications sont dominées par elle), sauf si le meilleur F1 macro CV de ce jeu est inférieur à celui de la baseline + 0.10 ; on retient alors le jeu complet. 2) Modèle : meilleur F1 macro CV moyen ; parmi les modèles à moins d'un écart-type du meilleur, le plus simple à expliquer (régression logistique > gradient boosting > random forest). L'écart avec/sans qualite_support est rapporté dans tous les cas.
- Raisons complémentaires : la régression logistique est la plus simple à expliquer (un coefficient par variable) et ses écarts avec les autres modèles restent dans l'ordre de l'écart-type entre plis.

## 7. Résultats sur le test

Évaluation unique sur 143 lignes de test, seuil de décision 0.5.

| Métrique | Test | CV (moyenne ± écart-type) |
|---|---|---|
| F1 macro | 0.824 | 0.758 ± 0.029 |
| Précision macro | 0.825 | 0.769 ± 0.034 |
| Rappel macro | 0.824 | 0.758 ± 0.028 |
| ROC-AUC | 0.896 | 0.847 ± 0.034 |
| Accuracy | 0.825 | 0.762 ± 0.030 |

Par classe sur le test :

| Classe | Précision | Rappel |
|---|---|---|
| non satisfait | 0.818 | 0.806 |
| satisfait | 0.831 | 0.842 |

Matrice de confusion (lignes = réel, colonnes = prédit) : non satisfait → 54 / 13 ; satisfait → 12 / 64.

![Matrice de confusion sur le test](figures/m3_matrice_confusion.png)

![Courbe ROC sur le test](figures/m3_roc.png)

Écart test − CV en F1 macro : +0.066 (écart-type entre plis : 0.029). Avec seulement 143 lignes de test, ce score est lui-même incertain.

## 8. Interprétation

Importance par permutation (baisse de F1 macro, 20 répétitions, calculée sur le jeu d'entraînement, n = 568) :

| Variable | Importance moyenne | Écart-type |
|---|---|---|
| `suivi` | 0.038 | 0.008 |
| `reseau` | 0.027 | 0.010 |
| `resolution` | 0.016 | 0.008 |
| `materiel` | 0.011 | 0.007 |
| `communication` | 0.009 | 0.013 |
| `prise_en_charge` | 0.004 | 0.010 |
| `canal` | 0.001 | 0.001 |
| `profil` | 0.000 | 0.001 |
| `frequence` | -0.001 | 0.003 |
| `salles_reunion` | -0.003 | 0.006 |

![Importance par permutation](figures/m3_importances.png)

- Variables dont la permutation dégrade le plus le F1 macro : `suivi` (0.038), `reseau` (0.027), `resolution` (0.016).
- Importance indistinguable de zéro (≤ écart-type) : `communication`, `prise_en_charge`, `canal`, `profil`, `frequence`, `salles_reunion`.

Coefficients de la régression logistique (variables transformées ; critères standardisés ; les 8 plus grands en valeur absolue) :

| Variable | Coefficient | Odds ratio |
|---|---|---|
| `suivi` | +0.346 | 1.414 |
| `reseau` | +0.289 | 1.335 |
| `communication` | +0.262 | 1.300 |
| `resolution` | +0.247 | 1.280 |
| `prise_en_charge` | +0.243 | 1.275 |
| `materiel` | +0.193 | 1.213 |
| `salles_reunion` | +0.102 | 1.107 |
| `frequence_Environ une fois par mois` | -0.028 | 0.972 |

Un coefficient positif signifie qu'une valeur plus élevée du critère est **associée à** une probabilité plus forte d'être satisfait, toutes choses égales par ailleurs dans le modèle ; ce n'est pas une relation causale.

Lecture : ces importances décrivent le comportement du modèle sur ces répondants, pas un effet causal.

## 9. Limites

- Petit échantillon (n = 711) de convenance (e-mail, Teams, contact direct) : représentativité non établie, pas de généralisation au-delà des répondants.
- Notes ordinales traitées comme numériques (standardisées).
- Neutres (note 3) classés « non satisfait » : choix de modélisation qui pèse sur la frontière entre classes.
- La validation croisée de `GridSearchCV` sert à la fois à régler et à estimer : sans validation imbriquée, les scores CV sont légèrement optimistes.
- Seuil de décision fixé à 0.5, non optimisé.
- Modèle entraîné sur 568 lignes (80 %), non ré-entraîné sur l'ensemble.
- Les écarts entre modèles sont du même ordre que l'écart-type entre plis : le classement n'est pas tranché de façon nette.
- Le retrait de qualite_support coûte environ 0,09 à 0,13 de F1 macro en validation croisée (voir section sur la sensibilité) ; il est assumé pour garder un modèle explicable par les autres critères.
- Commentaires libres peu variés : non utilisés comme variables.

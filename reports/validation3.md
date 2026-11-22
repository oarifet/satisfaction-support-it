# Validation 3 — Modélisation prédictive

Projet : satisfaction des utilisateurs du Support IT (DSI) — mini-projet 7, sujet 2.
Auteurs : ARIFET Oussema et BEN ALI Anis.

Source des chiffres : `reports/modelisation.md` (généré par `.venv\Scripts\python src/train.py`). Tous les résultats décrivent des **associations**, pas des causes.

---

## 1. Problème et cible

- Classification binaire : `satisfaction ≥ 4` = satisfait (378), `satisfaction ≤ 3` = non satisfait (333) ; 711 réponses, 53.2 % de satisfaits : classes quasi équilibrées.
- Variables explicatives : `profil`, `frequence`, `canal` et les 8 critères notés de 1 à 5 (dont qualite_support, retirée du modèle retenu).
- Anti-fuite : `satisfaction`, `reutilisation`, `cible` et `commentaire` exclues ; thèmes et tonalité des commentaires jamais utilisés.
- Les neutres (note 3) sont classés « non satisfait ».

---

## 2. Protocole

- Découpage stratifié 80/20 (graine 42), fait une fois avant tout prétraitement : 568 lignes d'entraînement, 143 de test.
- Prétraitement dans un `Pipeline` (one-hot + standardisation), ajusté sur l'entraînement seul.
- Validation croisée à 5 plis sur l'entraînement ; réglage par `GridSearchCV` ; métrique de sélection : F1 macro.
- Test utilisé **une seule fois**, sur le seul modèle retenu, après le choix.

---

## 3. Modèles testés et performances en validation croisée

F1 macro, moyenne ± écart-type sur 5 plis :

| Modèle | Avec qualite_support | Sans qualite_support |
|---|---|---|
| baseline (classe majoritaire) | 0.347 ± 0.001 | 0.347 ± 0.001 |
| régression logistique | 0.846 ± 0.034 | 0.758 ± 0.029 |
| random forest | 0.858 ± 0.028 | 0.751 ± 0.011 |
| gradient boosting | 0.867 ± 0.031 | 0.736 ± 0.028 |

- Contrôle par cible permutée : F1 macro CV = 0.514 ± 0.017 (proche du hasard : pas de fuite structurelle détectée).
- Sans `qualite_support`, les trois modèles sont séparés de 0.022 de F1 macro, du même ordre que l'écart-type entre plis (0.029).

![Comparaison des modèles en validation croisée](figures/m3_comparaison_cv.png)

---

## 4. Sensibilité avec ou sans `qualite_support`

| Modèle | Δ F1 (avec − sans) | Δ ROC-AUC |
|---|---|---|
| régression logistique | +0.088 | +0.068 |
| random forest | +0.107 | +0.080 |
| gradient boosting | +0.131 | +0.093 |

- `qualite_support` est très liée à la satisfaction (ρ = 0,80) : elle s'apparente à une seconde mesure globale.
- **Règle fixée avant le test** : jeu sans `qualite_support` retenu (meilleur F1 macro CV 0.758 ≥ baseline + 0.10 = 0.447).
- Coût de ce choix : de 0.088 à 0.131 de F1 macro selon le modèle.

---

## 5. Modèle retenu et résultats sur le test

- **Régression logistique, sans `qualite_support`** (C = 0.01) : meilleur F1 macro CV (0.758) ; la plus simple à expliquer ; écarts avec les autres modèles dans l'écart-type entre plis.
- Résultats sur le test (143 lignes, seuil 0.5), à côté de la CV :

| Métrique | Test | CV |
|---|---|---|
| F1 macro | 0.824 | 0.758 ± 0.029 |
| ROC-AUC | 0.896 | 0.847 ± 0.034 |
| Accuracy | 0.825 | 0.762 ± 0.030 |

- Matrice de confusion : non satisfait → 54 / 13 ; satisfait → 12 / 64.
- Écart test − CV : +0.066 ; avec 143 lignes de test, ce score est lui-même incertain.

![Matrice de confusion](figures/m3_matrice_confusion.png)

![Courbe ROC](figures/m3_roc.png)

---

## 6. Interprétation, limites et suite

- Importance par permutation (baisse de F1 macro, entraînement) : `suivi` (0.038), `reseau` (0.027), `resolution` (0.016) ; `profil`, `canal`, `frequence` sans effet distinguable de zéro.
- Coefficients (critères standardisés) : `suivi` +0.346, `reseau` +0.289, `communication` +0.262 : ces critères sont **associés à** une probabilité plus forte d'être satisfait.

![Importance par permutation](figures/m3_importances.png)

- **Limites** : petit échantillon (n = 711) de convenance, représentativité non établie ; scores CV légèrement optimistes (pas de validation imbriquée) ; seuil fixé à 0.5 ; neutres classés « non satisfait » ; notes ordinales traitées comme numériques ; modèle entraîné sur 80 % des données ; le retrait de qualite_support coûte environ 0,09 à 0,13 de F1 macro en validation croisée (voir section sur la sensibilité), assumé pour garder un modèle explicable par les autres critères.
- **Suite** : interface de prédiction et explication de chaque prédiction (SHAP), à partir de `models/model.joblib` et `models/meta.json`.

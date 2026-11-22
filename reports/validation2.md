# Validation 2 — Analyse et visualisation des données

Projet : satisfaction des utilisateurs du Support IT (DSI) — mini-projet 7, sujet 2.
Auteurs : ARIFET Oussema et BEN ALI Anis.

Source des chiffres : `reports/analyse.md` (généré par `.venv\Scripts\python src/analyse.py`). Tous les résultats sont des **associations**, pas des causes.

---

## 1. Rappel des données et méthode

- **711 réponses** (formulaire Microsoft Forms, e-mail, Teams et contact direct, du 09/11/2026 au 13/11/2026 ; détail dans `questionnaire/collecte.md`).
- Cible : `satisfaction ≥ 4` = satisfait (378), `satisfaction ≤ 3` = non satisfait (333).
- Anti-fuite : `satisfaction`, `cible` et `reutilisation` servent uniquement de variables analysées ; aucune colonne ajoutée au CSV.
- Méthode : corrélations de **Spearman** (notes ordinales 1-5), **tests non paramétriques** (Mann-Whitney, Kruskal-Wallis, χ²), **tailles d'effet** à côté des p-values, correction de **Bonferroni**.

---

## 2. Indicateurs et distribution de la satisfaction

- Satisfaction globale : moyenne 3.55, médiane 4, 53.2 % de notes ≥ 4.
- Seulement 11.3 % des répondants attribuent 1 ou 2 à la satisfaction globale.
- Critère le mieux noté : `communication` (61.9 % de notes ≥ 4, moyenne 3.73) ; le moins bien noté : `reseau` (43.3 %, moyenne 3.26).
- Les moyennes des 8 critères vont de 3.26 à 3.73 : profil modéré, sans critère nettement dominant.

![Distribution des critères](figures/m2_distribution_criteres.png)

![Satisfaction selon la classe cible](figures/m2_satisfaction_classes.png)

---

## 3. Relations entre critères (colinéarité)

- 0 paire entre critères ; seule qualite_support ↔ satisfaction dépasse 0,7 (|ρ| ≥ 0,7 comme seuil) ; VIF maximal = 2,50 (Qualité du support), seuil indicatif 5.
- Cette paire est **Qualité du support ↔ Satisfaction : ρ = 0,80** (≈ 0,82 annoncé en M0).
- `qualite_support` est donc très corrélée à la cible : quasi-redondance possible, à trancher en M3.

![Heatmap de Spearman](figures/m2_heatmap_spearman.png)

---

## 4. Facteurs les plus associés à la satisfaction

- 1. Qualité du support : ρ = 0,80 (rang-bisérial = 0,79).
- 2. Suivi : ρ = 0,53.
- 3. Réseau : ρ = 0,50.
- Le moins associé : Salles de réunion (ρ = 0,38).
- Les 8 critères restent significatifs après correction de Bonferroni (p Bonferroni < 0,001) ; avec n = 711, c'est l'ampleur de l'effet qui compte.

![Facteurs associés à la satisfaction](figures/m2_facteurs_satisfaction.png)

---

## 5. Profil, fréquence et canal

- **Aucune différence significative** après correction de Bonferroni.
- Profil : H = 5,91, p corrigée 0,156, ε² = 0,006 ; V de Cramér = 0,081.
- Fréquence de recours : H = 2,42, p corrigée 1,000, ε² = 0,000 ; V de Cramér = 0,059.
- Canal utilisé : H = 6,16, p corrigée 0,312, ε² = 0,004 ; V de Cramér = 0,067.
- Écarts descriptifs : Manager fonctionnel 66,7 % de satisfaits contre Développeur 51,6 % ; « Sur place » 65,8 % (n = 41, petit groupe, prudence).

![Part de satisfaits par groupe](figures/m2_satisfaction_par_groupe.png)

![Critères moyens par profil](figures/m2_criteres_par_profil.png)

---

## 6. Commentaires libres

- **Diversité faible** : seulement **35 textes distincts sur 350** commentaires non vides ; les 5 textes les plus fréquents couvrent 25,1 % des commentaires.
- 96,0 % des commentaires non vides sont rattachés à au moins un thème (thèmes définis à la main, sans modèle).
- Thème le plus présent : remerciement positif (132 commentaires, 86,4 % de satisfaits) ; thème « suivi » : 75 commentaires, 33,3 % de satisfaits.
- La tonalité est quasi parfaitement liée à la satisfaction : 100,0 % de satisfaits pour la tonalité positive (n = 132) contre 4,1 % pour la négative (n = 121). Cela reflète surtout la faible diversité des textes : à ne pas surinterpréter.

![Commentaires par thème](figures/m2_commentaires_themes.png)

---

## 7. Conclusions, limites et suite

- **Conclusions** : satisfaction globalement modérée (53.2 % de satisfaits) ; la qualité du support est le facteur le plus associé (ρ = 0,80), devant le suivi (0,53) et le réseau (0,50) ; profil, fréquence et canal ne sont pas significativement associés.
- **Limites** : non causal ; notes ordinales ; tests multiples ; échantillon de convenance, représentativité non établie (taux de réponse réel non calculable) ; commentaires peu variés ; neutres classés « non satisfait ».
- **Suite (M3)** : features retenues = `profil`, `frequence`, `canal` et les 8 critères ; test **avec/sans `qualite_support`** (T3.5) ; `satisfaction` et `reutilisation` exclues ; thèmes et tonalité des commentaires jamais utilisés comme features.

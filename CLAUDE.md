# CLAUDE.md — Mini-projet 7 : Satisfaction des utilisateurs du Support IT (DSI)

Sujet complet : [MiniProjPythonSujet2.md](MiniProjPythonSujet2.md). Planning et milestones : [plan.md](plan.md).
Langue de travail : **français** (code identifiants en français sans accents ou en anglais, au choix, mais cohérent).

## 1. Le projet en bref
- **Service numérique étudié** : support IT de la DSI (tickets GLPI). Un questionnaire de satisfaction ouvre des tickets GLPI vers l'équipe support.
- **But** : analyser les facteurs de satisfaction, prédire la satisfaction, comparer des modèles ML, expliquer chaque prédiction, le tout dans une application avec interface (exécutable).
- **4 étapes / 3 validations** : (1) collecte, (2) analyse/visualisation, (3) modélisation, (4) interface + explicabilité. Livrable final : exécutable + code (GitHub) + questionnaire + dataset + rapport de 1 à 2 pages.

## 2. Organisation multi-agent (règle centrale)

| Rôle | Modèle | Outil Agent |
|---|---|---|
| **Planificateur** (un par milestone) | **Claude Opus** | `Agent(subagent_type="Plan", model="opus")` |
| **Agents d'exécution** (code, analyses, doc, tests) | **Claude Sonnet** | `Agent(subagent_type="general-purpose", model="sonnet")` |

Règles :
1. **Avant chaque milestone ou version, on commence TOUJOURS par une phase de planning avec Opus.** Le planificateur relit `plan.md`, l'état réel du dépôt, puis **met à jour `plan.md`** (tâches détaillées du milestone, répartition entre agents, fichiers touchés, critères d'acceptation).
2. **Aucune approbation de l'utilisateur n'est requise** pour démarrer l'exécution une fois le planning écrit. On annonce en 3 lignes le planning, puis on lance.
3. L'orchestrateur (session principale) ne code pas les gros morceaux : il délègue aux agents Sonnet, vérifie les résultats (relancer les scripts, lire les fichiers produits) et met à jour `plan.md`.
4. **Parallélisme** : lancer en parallèle les tâches indépendantes ; **jamais deux agents sur les mêmes fichiers**. Chaque agent reçoit un brief autonome : objectif, fichiers à lire, fichiers à écrire (et seulement ceux-là), critère « terminé ».
5. Un agent d'exécution **ne modifie pas `plan.md`** ni `CLAUDE.md` ; il rapporte, l'orchestrateur met à jour.
6. Fin de milestone : une passe de **revue** (agent Sonnet distinct de l'auteur) + exécution de la checklist « Definition of Done » (§7), puis cocher le milestone dans `plan.md`.
7. Ce qui reste à valider par l'utilisateur : uniquement les **3 validations du sujet** (présentation à l'enseignant), pas le démarrage des milestones.

## 2bis. Travail en binôme
- Projet à deux : dépôt Git partagé, `main` stable, branches courtes par milestone/tâche (`m1-questionnaire`, …), commits petits et clairs en français.
- Les agents ne commitent/pushent **que sur demande** ; ne jamais réécrire l'historique.
- Fichiers partagés (`plan.md`, `requirements.txt`) : modifiés par l'orchestrateur uniquement, pour éviter les conflits.
- Collecte : questionnaire Form → export Excel brut (`Questionnaire de satisfaction – Support IT (DSI) DATA brute.xlsx`). C'est ce qui a été présenté à l'enseignant : la documentation et le rapport doivent rester cohérents avec cela.
- Rapport, README et exécutable mentionnent les deux auteurs.

## 3. Structure cible du dépôt
```
mini-projet/
├─ CLAUDE.md  plan.md  README.md  requirements.txt
├─ MiniProjPythonSujet2.md
├─ data/
│  ├─ raw/        # Excel brut AVEC identités — NON versionné (.gitignore)
│  ├─ processed/  # dataset_complet.csv anonymisé (livrable)
│  └─ dictionnaire_donnees.md
├─ questionnaire/ # questionnaire final (PDF/MD) + capture du formulaire
├─ src/           # prepare.py, analyse.py, nlp.py, train.py, explain.py, app.py
├─ notebooks/     # exploration uniquement, jamais la logique finale
├─ models/        # modèle retenu (.joblib) + métadonnées
├─ reports/       # figures, tableaux de résultats, rapport final
├─ tests/
└─ dist/          # exécutable (non versionné)
```
Le dossier actuel `etape1 - Préparation/` sera migré vers cette structure au milestone M0 (ne pas le renommer avant).

## 4. Bonnes pratiques Python / données
- Python 3.12, **environnement virtuel** `.venv`, dépendances figées dans `requirements.txt` (pandas, numpy, scikit-learn, matplotlib, seaborn, scipy, shap, joblib, openpyxl, + lib GUI, PyInstaller).
- **Graine aléatoire fixe** (`RANDOM_STATE = 42`) partout ; résultats reproductibles par une seule commande par étape.
- Code en **fonctions pures** typées avec docstring courte, un module par responsabilité, constantes en tête de fichier, `pathlib` pour les chemins (pas de chemins absolus en dur), pas de logique dans les notebooks.
- Les commentaires/docstrings doivent être **lisibles par l'enseignant** : en français ou anglais. Ne pas mélanger de dialecte dans le code livrable (le script actuel contient du « TN : … » à nettoyer en M0).
- Lecture/écriture CSV en `utf-8-sig`. Ne jamais modifier le fichier brut ; toute transformation passe par un script.
- Pas de `print` de debug oubliés ; utiliser `logging` ou des sorties de script claires.
- Tests `pytest` pour : encodage, création de cible, absence de fuite de données, chargement du modèle, prédiction + explication sur un exemple.

## 5. Bonnes pratiques Machine Learning (pièges à éviter)
- **Fuite de cible (target leakage)** : la variable à prédire ne doit jamais pouvoir être recalculée à partir des features. Si la cible dérive de `satisfaction`, des critères ou de `reutilisation`, ces colonnes sont **exclues** des features (ou la cible est redéfinie). Vérifier explicitement en M0/M3.
- `qualite_support` est très corrélée à `satisfaction` (~0,82) : mesurer la colinéarité (VIF/corrélations) et justifier de la garder ou non.
- **Séparation train/test stratifiée AVANT tout prétraitement ajusté** ; tout prétraitement dans un `Pipeline` scikit-learn ; **validation croisée** (StratifiedKFold) pour comparer, test final utilisé **une seule fois**.
- Dataset petit (~700 lignes) : préférer des modèles simples comparés équitablement (Régression logistique, Random Forest, Gradient Boosting, éventuellement SVM/KNN), baseline naïve obligatoire (classe majoritaire), **intervalles/écarts-types** sur les scores.
- **Métriques adaptées** : accuracy seule insuffisante si classes déséquilibrées → F1 (macro), précision/rappel, ROC-AUC, matrice de confusion ; en ordinal : MAE / kappa pondéré.
- Gérer le déséquilibre (`class_weight`, stratification) plutôt que de dupliquer des lignes ; ne jamais rééquilibrer avant le split.
- **Explicabilité** : SHAP (global + local par prédiction) en priorité, complété par les coefficients/importances par permutation ; justifier le choix dans le rapport.
- **Honnêteté méthodologique** : si les données sont synthétiques ou peu variées (ex. seulement ~35 commentaires distincts sur 350), le dire dans le rapport et ne pas surinterpréter. Le sujet demande des données **réelles** : documenter la source et le mode de collecte.

## 6. Données personnelles et sécurité
- Le fichier Excel brut contient nom/email : **jamais commité, jamais partagé, jamais envoyé à un service externe**. Seul le CSV anonymisé est un livrable.
- Pas de secrets (URL/tokens GLPI, mots de passe) dans le code ni dans les dépôts : variables d'environnement / `.env` ignoré par git.
- Commentaires libres : vérifier l'absence de noms propres avant publication.

## 7. Definition of Done (par milestone)
- [ ] Livrables du milestone présents aux emplacements prévus dans `plan.md`
- [ ] Scripts exécutables de bout en bout depuis un environnement propre (`pip install -r requirements.txt`)
- [ ] Tests `pytest` verts
- [ ] Figures lisibles (titres, axes, légendes en français), sauvegardées dans `reports/figures/`
- [ ] Hypothèses, limites et décisions notées dans `plan.md` (section « Journal de décisions »)
- [ ] Revue par un agent distinct faite et corrections appliquées
- [ ] `plan.md` mis à jour (statuts cochés)

## 8. Livrables finaux (rappel)
1. Exécutable de l'application + code source / lien GitHub
2. Questionnaire + dataset collecté
3. Rapport 1–2 pages : techniques utilisées, sources des données, résultats, **argumentation du choix du modèle et de la technique d'explicabilité**

## 9. Conventions de travail avec l'utilisateur
- Réponses en français, concises ; annoncer le planning Opus puis exécuter sans attendre d'approbation.
- Confirmer avant toute action irréversible ou externe (suppression de données, push GitHub, envoi, accès GLPI réel).

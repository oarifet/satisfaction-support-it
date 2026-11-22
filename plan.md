# plan.md — Planning des milestones

Légende : ☐ à faire · ◐ en cours · ☑ terminé.
**Règle** : chaque milestone commence par une tâche `P` = **planning avec Claude Opus** (affine ce milestone dans ce fichier). Ensuite exécution par agents **Sonnet** sans attendre d'approbation. Voir [CLAUDE.md](CLAUDE.md) §2.
Seuls les milestones M1, M2, M3 se terminent par une **validation du sujet** (présentation à l'enseignant).

## État initial (analyse du 2026-11-19)
Existant dans `etape1 - Préparation/` : `Questionnaire … DATA brute.xlsx` (réponses brutes, avec identités), `etape 1 preparation.py` (anonymisation, encodage, création de cible), `dataset_complet.csv` (712 lignes, 16 colonnes, sans valeurs manquantes hors commentaire, 1 doublon).

Constats :
- ✅ Étape 1 bien avancée : service choisi, ~712 réponses, 8 critères + satisfaction + réutilisation + commentaire + profil/fréquence/canal, anonymisation faite.
- ⚠️ **Fuite de cible** : `cible` est calculée à partir de `satisfaction`, des 8 critères et de `reutilisation` → inutilisable telle quelle avec ces colonnes en features.
- ⚠️ Reclassement des neutres (253 réponses « 3 ») artificiel : passe de 379 satisfaits (4-5) à 560 ; cible déséquilibrée (79 % / 21 %) et arbitraire.
- ⚠️ `qualite_support` ↔ `satisfaction` : corrélation ≈ 0,82 (quasi-redondant).
- ⚠️ Commentaires : 350 non vides mais seulement **35 textes distincts** (phrases répétées) → analyse texte limitée ; l'origine des données (réelles ?) doit être documentée.
- ⚠️ Le questionnaire lui-même (liste des questions, échelles) et le lien avec GLPI ne sont pas dans le dépôt : à documenter (livrable + Validation 1).
- ⚠️ Écarts avec la liste du sujet : pas de variables type de service/disponibilité/design/sécurité/accessibilité (choix métier IT support, acceptable si justifié).
- ⚠️ Environnement : pandas absent ; code avec commentaires en dialecte à nettoyer ; Excel brut avec nom/prénom à protéger.

## Journal de décisions
| Date | Décision | Raison |
|---|---|---|
| 2026-11-19 | Multi-agent : Opus planifie, Sonnet exécute | Demande utilisateur |
| 2026-11-19 | Cible à redéfinir en M0 (proposition : satisfaction ≥4 vs ≤3, ou 3 classes ; `reutilisation` exclue des features) | Éviter fuite de cible |
| 2026-11-19 | Collecte = formulaire en ligne (Form) ; les réponses exportées sont dans `Questionnaire … DATA brute.xlsx`. C'est la version présentée à l'enseignant : ne pas la contredire dans la doc/rapport | Information utilisateur |
| 2026-11-19 | Travail en **binôme** : dépôt Git partagé, branches courtes, un seul propriétaire par fichier à la fois, rapport/README mentionnent les deux auteurs | Information utilisateur |
| 2026-11-19 | **Cible M0 = binaire** : `cible = 1` si `satisfaction` ≥ 4, `0` si ≤ 3 (neutres = 0). Abandon du reclassement des neutres et de la colonne `neutre_reclasse` | Règle simple, sans fuite, classes ≈ équilibrées (≈ 379 / 333 avant dédoublonnage) |
| 2026-11-19 | Features = `profil`, `frequence`, `canal` + 8 critères. **Exclues** : `satisfaction`, `reutilisation`, `cible`, `commentaire`. `satisfaction` brute reste dans le CSV (analyse M2) mais ne doit **jamais** être une feature ; listes `FEATURES` / `COLONNES_EXCLUES` exposées comme constantes dans `src/prepare.py` | Anti-fuite (CLAUDE.md §5) ; `reutilisation` = autre mesure de l'attitude, pas une cause |
| 2026-11-19 | `qualite_support` gardée en feature pour l'instant ; décision finale en M3 (test avec/sans, T3.5) | Corrélation 0,82 avec `satisfaction` à évaluer, pas à préjuger |
| 2026-11-19 | Doublon exact (1 ligne) supprimé dans `prepare.py`, nombre loggé | Hygiène des données ; impact négligeable |
| 2026-11-19 | Pas de `git init`/commit par les agents en M0 : `.gitignore` seulement ; l'initialisation Git reste au binôme | Demande utilisateur |
| 2026-11-19 | `requirements.txt` minimal en M0 (pandas, openpyxl, pytest), complété à chaque milestone par l'orchestrateur | Mini-projet : pas de sur-ingénierie |
| 2026-11-19 | Ancien dossier `etape1 - Préparation/` : Excel → `data/raw/`, ancien script et ancien CSV → `archive/` (référence, non livrable), dossier vide supprimé | Traçabilité sans polluer `src/` |
| 2026-11-19 | Excel actuel = 16 colonnes (ID, Nom et Prénom supprimés ; positions 2-15 = réponses), mapping de prepare.py adapté. Résultat M0 : 711 lignes, cible 378/333, 12 tests verts, revue OK | Écart constaté par l'agent B, confirmé par la revue |
| 2026-11-19 | M1 : livrables en **Markdown uniquement** (`questionnaire/questionnaire.md`, `questionnaire/collecte.md`, `reports/stats_descriptives.md`, `reports/validation1.md`) ; pas de PDF/pptx | Mini-projet ; Validation 1 présentable depuis le Markdown |
| 2026-11-19 | M1 : informations de collecte inconnues (diffusion, période, population, taux de réponse, lien GLPI, auteurs) → marqueur `**À COMPLÉTER PAR LE BINÔME**`, jamais inventées | Cohérence avec ce qui a été présenté à l'enseignant ; honnêteté |
| 2026-11-19 | M1 : texte exact des questions repris des en-têtes de l'export Form (lus seuls, sans données) ; dictionnaire corrigé (`prise_en_charge`/`resolution` = **temps** de prise en charge/résolution des tickets) | Le dictionnaire M0 décrivait `resolution` comme « efficacité », contraire au libellé réel |
| 2026-11-19 | M1 : stats descriptives générées par `src/stats_descriptives.py` (rapport + 2 figures), analyse fine laissée à M2 ; `matplotlib` ajouté à `requirements.txt` par l'orchestrateur | Reproductibilité ; éviter de doublonner M2 |
| 2026-11-19 | M1 : couverture partielle de la liste du sujet assumée (pas de facilité/navigation/design/sécurité/accessibilité : service humain, pas une application) ; critères propres au support ajoutés (réseau, matériel, salles) | Choix métier justifié dans `questionnaire.md` |
| 2026-11-19 | Infos de collecte déclarées par l'utilisateur (Microsoft Forms, e-mail + Teams + contact direct, 09-13/11/2026, 712 réponses, effectif de référence 1500, collaborateurs de l'entreprise) intégrées dans la doc ; taux de réponse déclaré non calculable ; lien GLPI = outil de ticketing, pas de création automatique de tickets affirmée. Restent à fournir : noms des auteurs, URL | Déclaration de l'utilisateur ; on n'affirme que ce qui est déclaré |
| 2026-11-19 | M2 : dépendance ajoutée = **`scipy` seul** (Spearman, Mann-Whitney, Kruskal-Wallis, chi²) ; **pas de seaborn** (heatmap faite avec `matplotlib` `imshow`) ; pas de scikit-learn en M2 (pas de TF-IDF ni d'importances de modèle : renvoyées à M3) | Mini-projet : dépendances minimales ; éviter de faire de la modélisation avant M3 |
| 2026-11-19 | M2 : un module par thème (`src/analyse_descriptive.py`, `src/analyse_correlations.py`, `src/analyse_profils.py`, `src/nlp_commentaires.py`) exposant `figures(df, dossier)` et `section_markdown(df)` ; **`src/analyse.py`** assemble et génère `reports/analyse.md` (une seule commande) ; `reports/validation2.md` rédigé à la main depuis `analyse.md` | Parallélisme sans fichier partagé ; reproductibilité |
| 2026-11-19 | M2 : associations mesurées par **Spearman** (variables ordinales 1-5) et tailles d'effet (rang-bisérial, V de Cramér, ε²) en plus des p-values ; correction de **Bonferroni** pour les familles de tests ; colinéarité par paires \|ρ\| ≥ 0,7 et VIF (inverse de la matrice de corrélation, numpy) | n = 711 : presque tout est « significatif », l'effet compte plus que p ; analyse non causale |
| 2026-11-19 | M2 anti-fuite : `satisfaction`/`cible`/`reutilisation` utilisées **uniquement comme variables analysées** ; aucun module n'écrit dans `data/processed/` ni n'ajoute de colonne ; thèmes/tonalité des commentaires calculés en mémoire, **jamais features en M3** | CLAUDE.md §5 |
| 2026-11-19 | M2 commentaires : analyse par **mots-clés et thèmes définis à la main** (dictionnaire en constante) + tonalité par petit lexique maison ; **aucun verbatim recopié** dans les rapports (mots-clés, thèmes et comptes seulement) ; faible diversité (35 textes distincts / 350) affichée en tête de section | Pas de modèle lourd ni téléchargement ; CLAUDE.md §6 ; honnêteté |
| 2026-11-19 | M2 rédaction : provenance des données décrite **uniquement** avec ce qui figure dans `questionnaire/collecte.md` ; conclusions formulées en « associé à », jamais « cause » | Cohérence avec la Validation 1 ; honnêteté méthodologique |
| 2026-11-19 | M2 terminé : 44 tests verts, revue OK après correction d'une légende. Résultats : qualite_support ρ=0,80 avec satisfaction (pas 0,82 : Pearson vs Spearman) ; profil/fréquence/canal non significatifs après Bonferroni ; tonalité des commentaires quasi parfaitement liée à la satisfaction (35 textes distincts). Pause avant M3 à la demande de l'utilisateur (envoi de la Validation 2 au prof) | Résultats M2 |
| 2026-11-19 | M3 : dépendance ajoutée = **`scikit-learn` seul** (apporte `joblib`), épinglée par l'orchestrateur ; **SHAP renvoyé à M4** | Mini-projet : dépendances minimales |
| 2026-11-19 | M3 protocole : split **stratifié 80/20** (`RANDOM_STATE = 42`) fait **une fois**, avant tout prétraitement ajusté ; prétraitement dans un `Pipeline` (`ColumnTransformer` : `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` sur `profil`/`frequence`/`canal`, `StandardScaler` sur les 8 critères) ; comparaison par **`StratifiedKFold` 5 plis** sur le train uniquement ; **test évalué une seule fois**, sur le seul modèle retenu | CLAUDE.md §5 ; comparaison équitable |
| 2026-11-19 | M3 modèles : baseline `DummyClassifier(most_frequent)` + **régression logistique**, **random forest**, **gradient boosting** (`GradientBoostingClassifier`) ; pas de 5ᵉ modèle (SVM/KNN) ; petites grilles `GridSearchCV` dans la CV du train ; pas de `class_weight` (classes 378/333 quasi équilibrées, stratification suffisante) ; seuil de décision **0,5** non optimisé | Modèles simples, tous compatibles SHAP (M4) ; petit dataset |
| 2026-11-19 | M3 métriques : **F1 macro = métrique de sélection** ; aussi précision/rappel macro, ROC-AUC, accuracy (moyenne ± écart-type sur 5 plis) ; matrice de confusion et courbe ROC sur le test final | Exigences sujet + CLAUDE.md §5 |
| 2026-11-19 | M3 **règle de choix fixée avant le test** (constante dans `src/comparaison.py`) : (1) jeu de features de référence = **sans `qualite_support`** (« qualité globale du support » ≈ seconde mesure globale de la satisfaction, ρ = 0,80 : le modèle avec apprendrait surtout à reformuler la cible et ses explications seraient dominées par elle, peu utiles), sauf si son F1 macro CV < baseline + 0,10 (alors jeu complet, à justifier) ; l'écart avec/sans est rapporté dans tous les cas ; (2) modèle = meilleur F1 macro CV moyen, puis parmi ceux à moins d'un écart-type du meilleur, le plus simple à expliquer (ordre : logistique > gradient boosting > random forest) | Choix argumenté, non biaisé par le test ; explicabilité étape 4 |
| 2026-11-19 | M3 sauvegarde : pipeline complet (prétraitement + modèle) **ajusté sur le train (80 %)** → `models/model.joblib` ; `models/meta.json` (features ordonnées, modalités connues, jeu retenu, hyperparamètres, seuil, métriques CV et test, n_train/n_test, versions sklearn/Python, date, définition de la cible) ; pas de ré-entraînement sur 100 % | Métriques rapportées = modèle livré ; réutilisable par l'interface M4 |
| 2026-11-19 | M3 modules : `src/modelisation.py` (socle), `src/comparaison.py` (CV + sensibilité + règle de choix), `src/evaluation.py` (test, figures, importances, sauvegarde), **`src/train.py`** assemble (une commande) et génère `reports/modelisation.md` ; `reports/validation3.md` rédigé à la main | Parallélisme sans fichier partagé ; reproductibilité |
| 2026-11-19 | M3 terminé : 73 tests verts, revue OK. Modèle retenu : régression logistique (C=0,01) sans qualite_support, F1 macro CV 0,758 ± 0,029, test unique (n=143) F1 0,824 / AUC 0,896 ; avec qualite_support la CV monte à 0,85-0,87 (Δ 0,09-0,13) mais le modèle perd en explicabilité. Fichiers : models/model.joblib, models/meta.json | Résultats M3 |
| 2026-11-20 | M4 interface = **application de bureau Tkinter** (stdlib) + graphique `matplotlib` intégré (`FigureCanvasTkAgg`, objet `Figure`, pas `pyplot`) ; pas de Streamlit/PySide6 | Aucun serveur ni dépendance GUI à ajouter ; Tkinter s'empaquette sans difficulté avec PyInstaller → livrable « exécutable » direct |
| 2026-11-20 | M4 explicabilité = **valeurs SHAP linéaires exactes calculées en formule fermée** (pas de paquet `shap`) : sur l'espace prétraité, `φ_j = coef_j × (x_j − ref_j)` avec `ref` = moyenne des colonnes transformées sur le **train M3** (568 lignes, même split) ; colonnes one-hot **sommées par variable d'origine** ; unité = log-odds ; `base = intercept + coef·ref` et `base + Σφ = decision_function(x)` (additivité testée) | Pour un modèle logistique avec indépendance supposée, c'est exactement ce que calcule `shap.LinearExplainer` (interventionnel) ; évite `shap` (numba/llvmlite lourds et fragiles sous PyInstaller) ; vérifiable par test |
| 2026-11-20 | M4 référence d'explication : `models/reference_explication.json` (moyennes des colonnes transformées sur le train + noms de colonnes) produit par `python src/explication.py` ; l'exe n'a **pas besoin du CSV** | Pas de modification de `train.py`/`meta.json` (M3 figé) ; exe autonome |
| 2026-11-20 | M4 packaging = **PyInstaller `--onedir --windowed`** (pas `--onefile`), `--add-data "models;models"`, ressources retrouvées via `sys._MEIPASS` (repli racine du dépôt) ; dossier `dist/SatisfactionSupportIT/` zippé en `dist/SatisfactionSupportIT.zip` pour la remise ; `pyinstaller` épinglé ajouté par l'orchestrateur ; test automatique par `--selftest` (charge, prédit, explique, code de sortie 0, sans fenêtre) | `--onedir` : démarrage rapide, pas d'extraction temporaire, moins de faux positifs antivirus → plus fiable ; le zip garde un seul fichier à rendre |
| 2026-11-20 | M4 budget réduit : 3 agents d'exécution (A ‖ B sur contrat d'API, puis C) + 1 revue ; pas de document Word ; README d'utilisation seulement (README complet en M5) | Mini-projet |
| 2026-11-20 | M5 budget réduit : Sonnet A (rapport) **puis** Sonnet B (remise `livrable/`, dépend du rapport) + 1 revue C ; pas de rebuild de l'exe ni de ré-entraînement ; scripts de génération .docx dans le scratchpad, jamais dans le dépôt | Mini-projet ; éviter conflits de fichiers |
| 2026-11-20 | M5 rapport final = **Word** `livrable/04_Rapport_final.docx` (A4, 1-2 pages) : 700-900 mots, **1 figure** (`m4_contributions_globales.png`), 1 petit tableau ; longueur contrôlée par estimation de mots (pas de Word/LibreOffice) | Préférence du prof ; exigence « 1 à 2 pages » du sujet |
| 2026-11-20 | M5 faits figés pour le rapport : Microsoft Forms, collaborateurs de l'entreprise, 712 → 711, taux de réponse non calculable, auteurs ARIFET Oussema et BEN ALI Anis ; modèle logistique sans `qualite_support` (CV 0,758 ± 0,029, test F1 0,824 / AUC 0,896) ; SHAP linéaire exact ; limites explicites | Cohérence avec collecte.md, modelisation.md et les validations |
| 2026-11-20 | M5 remise : `livrable/code_source` complété (app, explication, tests M4, build_exe.ps1, référence d'explication, README, requirements) sans changer la logique et sans jargon interne ; exe livré en **zip** sous `livrable/executable/` ; questionnaire en md + docx ; exclus build/, .venv, Excel brut, archive ; `livrable/schemas.py` inattendu signalé, non supprimé ; **aucun push GitHub** | Livrables CLAUDE.md §8 ; push uniquement sur demande |

---

## M0 — Fondations & assainissement des données  ☑ (terminé 2026-11-19)
- ☑ **P** Planning Opus (2026-11-19) : cible, features et structure fixées (voir Journal de décisions).

**Ordre d'exécution**
- **Phase 1** (seul) : Sonnet A → T0.1 puis T0.2.
- **Phase 2** (en parallèle, après la phase 1) : Sonnet B → T0.3 puis T0.5 ‖ Sonnet C → T0.4.
- **Phase 3** : Sonnet D (revue, ≠ A/B/C) → T0.6, puis l'orchestrateur coche M0.

Aucun agent ne touche `plan.md`, `CLAUDE.md` ni les fichiers d'un autre agent. Aucun `git init` / commit.

**T0.1 — Environnement** *(Sonnet A)* ☑
- Écrit : `.venv/`, `requirements.txt`, `.gitignore`.
- `python -m venv .venv` ; installer `pandas`, `openpyxl`, `pytest` ; `requirements.txt` = ces 3 paquets épinglés (`==` version installée).
- `.gitignore` : `.venv/`, `data/raw/`, `dist/`, `build/`, `.env`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `*.spec`.
- ✔ `.venv\Scripts\python -c "import pandas, openpyxl, pytest"` passe ; `requirements.txt` contient 3 lignes épinglées.

**T0.2 — Migration de la structure** *(Sonnet A, après T0.1)* ☑
- Crée : `data/raw/`, `data/processed/`, `src/`, `tests/`, `reports/figures/`, `models/`, `questionnaire/`, `notebooks/`, `archive/` (dossiers vides : un `.gitkeep`).
- Déplace (sans ouvrir l'Excel) : `etape1 - Préparation/Questionnaire … DATA brute.xlsx` → `data/raw/` (nom inchangé) ; `etape 1 preparation.py` → `archive/etape1_preparation_v0.py` ; `dataset_complet.csv` → `archive/dataset_complet_v0.csv`. Supprimer le dossier `etape1 - Préparation/` uniquement s'il est vide.
- ✔ L'arborescence de CLAUDE.md §3 existe ; l'Excel est dans `data/raw/` et nulle part ailleurs ; `etape1 - Préparation/` n'existe plus.

**T0.3 — `src/prepare.py`** *(Sonnet B, phase 2)* ☑
- Lit : `archive/etape1_preparation_v0.py`, `archive/dataset_complet_v0.csv` (aperçu), ce plan (Journal de décisions). **N'ouvre pas l'Excel à la main** (le script le lit, rien n'est affiché à part des comptes).
- Écrit : `src/prepare.py`, `src/__init__.py` (vide), `data/processed/dataset_complet.csv`.
- Contenu : reprendre la logique existante en fonctions typées (`charger`, `renommer_et_anonymiser`, `encoder`, `valider`, `creer_cible`, `main`) ; commentaires/docstrings en français uniquement (plus de « TN : ») ; chemins via `Path(__file__).resolve().parents[1]` ; constantes en tête dont `FEATURES` et `COLONNES_EXCLUES = ["satisfaction", "reutilisation", "cible", "commentaire"]`.
- `creer_cible` : `cible = (satisfaction >= 4).astype(int)` — rien d'autre. Suppression de `neutre_reclasse`.
- `valider` lève une `ValueError` claire si : critères/`satisfaction` hors 1-5, `reutilisation` hors 1-4 ou non mappée (NaN), valeur manquante hors `commentaire`, colonne d'identité restante. Suppression du doublon exact (nombre affiché).
- Sortie CSV `utf-8-sig`, colonnes : `profil, frequence, canal`, 8 critères, `satisfaction, reutilisation, commentaire, cible`. Résumé final affiché : lignes, doublons supprimés, répartition de `cible`.
- ✔ `.venv\Scripts\python src/prepare.py` s'exécute sans erreur depuis la racine ; CSV de 711 lignes × 15 colonnes ; aucune colonne nom/email/date, aucun `@` dans le fichier ; `grep "TN"` vide dans `src/`.

**T0.4 — Dictionnaire de données** *(Sonnet C, phase 2, en parallèle de T0.3)* ☑
- Lit : `archive/etape1_preparation_v0.py`, `archive/dataset_complet_v0.csv` (valeurs distinctes de `profil`, `frequence`, `canal`, libellés des échelles). Ne lit pas l'Excel, n'écrit rien dans `src/` ni `data/processed/`.
- Écrit : `data/dictionnaire_donnees.md` uniquement.
- Tableau par colonne finale (15) : nom, type, valeurs/échelle, signification, rôle (**feature / cible / exclue + raison**). Section « Cible » (règle ≥ 4) et section « Anti-fuite » (pourquoi `satisfaction` et `reutilisation` ne sont jamais des features). Mention : colonnes d'identité supprimées, `neutre_reclasse` abandonnée.
- ✔ Les 15 colonnes de T0.3 sont décrites ; rôles cohérents avec `FEATURES`/`COLONNES_EXCLUES` du Journal de décisions ; aucune donnée personnelle.

**T0.5 — Tests** *(Sonnet B, après T0.3)* ☑
- Lit : `src/prepare.py`, `data/processed/dataset_complet.csv`. Écrit : `tests/test_prepare.py` (+ `tests/conftest.py` si besoin du chemin).
- Tests sur **petit DataFrame synthétique** (pas besoin de l'Excel → exécutables par le binôme) : encodage « 4 - Satisfait » → 4, mapping `reutilisation`, `creer_cible` (3 → 0, 4 → 1), `valider` lève sur une note à 6.
- Tests sur le CSV produit : colonnes attendues, pas de NaN hors commentaire, pas de doublon, pas de `@`, `cible == (satisfaction >= 4)`, **anti-fuite** : `FEATURES ∩ COLONNES_EXCLUES = ∅` et `satisfaction`, `reutilisation`, `cible` ∉ `FEATURES`.
- ✔ `.venv\Scripts\python -m pytest -q` : tous verts (≥ 8 tests).

**T0.6 — Revue** *(Sonnet D, après T0.3–T0.5)* ☑
- Lit tous les livrables M0 ; relance `src/prepare.py` et `pytest`. Écrit : rien (rapport à l'orchestrateur, qui fait appliquer les corrections par l'auteur concerné).
- ✔ Checklist CLAUDE.md §7 passée (hors figures, sans objet en M0).

**Acceptation M0** : `python src/prepare.py` régénère `data/processed/dataset_complet.csv` anonymisé avec la nouvelle cible ; `pytest` vert ; dictionnaire à jour ; aucune identité hors `data/raw/` (ignoré par `.gitignore`).

**Risques**
- Installation pip impossible (réseau/proxy) → bloque B ; A le signale immédiatement, pas de contournement.
- Nom de l'Excel avec tiret long « – » et accents → utiliser la constante exacte, ou repli sur l'unique `data/raw/*.xlsx`.
- Fuite de données personnelles dans les logs d'agent → interdiction d'afficher le contenu de l'Excel ou des colonnes 0-6.
- Ordre des colonnes de l'Excel supposé fixe (mapping par position) → `valider` détecte un décalage (échelles hors bornes).
- Doublon : peut être deux répondants réels identiques ; impact 1 ligne, décision assumée.
- Cible : neutres (3) rangés en « non satisfait » → à justifier dans le rapport (sensibilité 3 classes possible en M3, non requise).

## M1 — Étape 1 : Collecte et stockage (→ **Validation 1**)  ☑ (terminé 2026-11-19, validation 1 à présenter)
- ☑ **P** Planning Opus (2026-11-19) : 3 agents parallèles + 1 rédacteur de synthèse + revue ; Markdown uniquement (voir Journal de décisions).

**Ordre d'exécution**
- **Phase 0** (orchestrateur) : installer `matplotlib` dans `.venv` et l'ajouter épinglé à `requirements.txt` (seul l'orchestrateur touche ce fichier).
- **Phase 1** (en parallèle) : Sonnet A → T1.1 ‖ Sonnet B → T1.2 ‖ Sonnet C → T1.3.
- **Phase 2** : Sonnet D → T1.4 (après A, B, C).
- **Phase 3** : Sonnet E (revue, ≠ A-D) → T1.5, puis l'orchestrateur liste à l'utilisateur les marqueurs « À COMPLÉTER PAR LE BINÔME » et coche M1 (la Validation 1 elle-même reste à l'utilisateur).

Règles communes : aucun agent ne touche `plan.md`, `CLAUDE.md`, `requirements.txt`, `src/prepare.py`, `data/processed/` ni les fichiers d'un autre agent. Aucun `git init`/commit. **N'inventer aucune information de collecte** (date/période, mode de diffusion, population ciblée, nombre officiel de répondants, taux de réponse, lien GLPI) : écrire le marqueur exact `**À COMPLÉTER PAR LE BINÔME** : <ce qui manque>`. Ne jamais afficher de ligne de l'Excel ni les colonnes 0-1 (ID, Nom et Prénom). Pas de PDF/pptx.

Libellés exacts des questions (en-têtes de l'export Form, colonnes 2-15 de l'Excel → nom court) :
| Col. | Question (texte exact) | Variable |
|---|---|---|
| 2 | Quel est votre profil ? | `profil` |
| 3 | À quelle fréquence faites-vous appel au support IT (DSI) ? | `frequence` |
| 4 | Quel canal utilisez-vous le plus souvent pour contacter le support ? | `canal` |
| 5 | Comment évaluez-vous : Temps de prise en charge de vos tickets ? | `prise_en_charge` |
| 6 | Comment évaluez-vous : Temps de résolution de vos tickets ? | `resolution` |
| 7 | Comment évaluez-vous : Communication du support (clarté, réactivité, courtoisie) ? | `communication` |
| 8 | Comment évaluez-vous : Suivi de vos tickets (mises à jour, relances, clôture) ? | `suivi` |
| 9 | Comment évaluez-vous : Salles de réunion (équipement, disponibilité, fonctionnement) ? | `salles_reunion` |
| 10 | Comment évaluez-vous : Qualité du réseau (Wi-Fi, LAN, VPN, stabilité) ? | `reseau` |
| 11 | Comment évaluez-vous : Qualité du matériel (PC, écrans, périphériques) ? | `materiel` |
| 12 | Comment évaluez-vous : Qualité globale du support ? | `qualite_support` |
| 13 | Quel est votre niveau de satisfaction globale vis-à-vis du support IT de la DSI ? | `satisfaction` |
| 14 | Referiez-vous appel au support IT pour un prochain besoin ? | `reutilisation` |
| 15 | Commentaire libre : points positifs, difficultés rencontrées ou suggestions d'amélioration. | `commentaire` |

**T1.1 — Questionnaire + correction du dictionnaire** *(Sonnet A, phase 1)* ☑
- Lit : ce plan (tableau ci-dessus), `MiniProjPythonSujet2.md` (liste « Les données peuvent contenir »), `data/dictionnaire_donnees.md`, `src/prepare.py` (`MAP_REUTILISATION`). Pour les **libellés exacts des options** (ex. « 4 - Satisfait », libellés 1-5 des critères) : petit script ad hoc **non sauvegardé** (`.venv\Scripts\python -c …`, openpyxl ou pandas) qui affiche **uniquement les valeurs distinctes des colonnes 2-14** (jamais les colonnes 0, 1, 15, jamais de ligne entière).
- Écrit : `questionnaire/questionnaire.md`, `data/dictionnaire_donnees.md` (correction ciblée seulement).
- `questionnaire.md` : (1) titre exact du formulaire « Questionnaire de satisfaction – Support IT (DSI) », contexte (service étudié = support IT DSI / tickets GLPI), objectif ; (2) les 14 questions dans l'ordre, texte exact, type (choix unique / échelle / texte libre), options de réponse exactes, caractère obligatoire = `**À COMPLÉTER PAR LE BINÔME**` si inconnu ; (3) mention que l'identité (nom) était demandée par le formulaire et est supprimée à la préparation ; (4) tableau « Variables retenues » : question → variable → rôle (feature / cible / exclue), cohérent avec `FEATURES`/`COLONNES_EXCLUES` ; (5) tableau de correspondance avec la liste du sujet : élément du sujet → question(s) couvrante(s) ou « non couvert + justification » (type de service ≈ canal ; temps de réponse perçu ≈ prise en charge/résolution ; qualité du service ≈ qualité globale ; facilité/navigation/design/sécurité/accessibilité non couverts car service humain, pas une application — choix métier assumé ; ajout de critères propres au support : réseau, matériel, salles).
- Dictionnaire : corriger les colonnes « Signification » de `prise_en_charge` (« Temps de prise en charge des tickets ») et `resolution` (« Temps de résolution des tickets », pas « efficacité ») et aligner les autres sur les libellés exacts ; ne rien changer d'autre (rôles, cible, anti-fuite).
- ✔ 14 questions présentes avec texte identique au tableau ci-dessus ; options de chaque question à choix listées ; tableau sujet ↔ questions présent ; aucune donnée de ligne ni nom dans le fichier ; dictionnaire : seules les cellules « Signification » ont changé.

**T1.2 — Documentation de la collecte** *(Sonnet B, phase 1)* ☑
- Lit : ce plan (Journal de décisions, tableau ci-dessus), `CLAUDE.md` §1, §2bis, §6, `src/prepare.py`, `data/dictionnaire_donnees.md`. N'ouvre pas l'Excel.
- Écrit : `questionnaire/collecte.md` uniquement.
- Contenu : (1) outil = formulaire en ligne (Form), export des réponses en Excel (`data/raw/`, non versionné) — formulation cohérente avec ce qui a été présenté à l'enseignant ; (2) population ciblée, mode et date/période de diffusion, durée d'ouverture, nombre officiel de répondants / taux de réponse, lien avec GLPI (comment le questionnaire ouvre/alimente des tickets) → chacun en marqueur `**À COMPLÉTER PAR LE BINÔME**` sauf ce qui est écrit dans ce plan ou CLAUDE.md ; (3) chaîne de stockage : Excel brut → `src/prepare.py` → `data/processed/dataset_complet.csv` (712 lignes exportées, 1 doublon exact supprimé → 711 × 15) ; (4) anonymisation (colonnes ID et Nom et Prénom supprimées, brut ignoré par `.gitignore`, pas de secret GLPI dans le dépôt) ; (5) limites : commentaires peu variés (≈ 35 textes distincts), échantillon de convenance possible, représentativité non établie ; (6) section finale « Informations à compléter » listant tous les marqueurs.
- ✔ Chaque fait non présent dans plan.md/CLAUDE.md est un marqueur ; aucune date, aucun effectif de population ni URL inventés ; la section finale liste ≥ 5 marqueurs ; commande de régénération du CSV indiquée.

**T1.3 — Statistiques descriptives du premier ensemble de réponses** *(Sonnet C, phase 1, après la phase 0)* ☑
- Lit : `data/processed/dataset_complet.csv`, `src/prepare.py` (constantes `CRITERES`, chemins), `data/dictionnaire_donnees.md`. N'ouvre pas l'Excel.
- Écrit : `src/stats_descriptives.py`, `reports/stats_descriptives.md`, `reports/figures/m1_profil_frequence_canal.png`, `reports/figures/m1_satisfaction.png`, `tests/test_stats_descriptives.py`.
- Script : fonctions typées (`charger_dataset`, `repartition(df, col) -> DataFrame effectif + %`, `resume_criteres`, `figures`, `ecrire_rapport`, `main`), chemins `pathlib` relatifs à la racine, `matplotlib` backend `Agg`, figures titrées/axes en français. Importe `CRITERES` depuis `src.prepare` si possible (sinon constante recopiée, commentée).
- Rapport généré par le script (pas écrit à la main) : nombre de réponses (711 après dédoublonnage) ; répartitions effectif/% de `profil`, `frequence` (ordre logique Rarement → Plusieurs fois par semaine), `canal` ; distribution de `satisfaction` 1-5 et de `cible` ; moyenne/médiane des 8 critères (un seul tableau, l'analyse fine est en M2) ; commentaires non vides / distincts ; ligne « Taux de réponse : **À COMPLÉTER PAR LE BINÔME** (population ciblée inconnue) ».
- Figures (2, simples) : barres horizontales profil/fréquence/canal (3 sous-graphiques) ; barres de `satisfaction` 1-5.
- Tests (synthétiques, sans Excel) : `repartition` → % somme à 100 et effectifs corrects sur un mini DataFrame ; `resume_criteres` renvoie 8 lignes.
- ✔ `.venv\Scripts\python src/stats_descriptives.py` depuis la racine régénère le rapport et les 2 PNG sans erreur ; `.venv\Scripts\python -m pytest -q` tout vert (anciens + nouveaux) ; totaux du rapport = 711 ; aucun commentaire libre recopié in extenso dans le rapport (comptes seulement).

**T1.4 — Page de présentation Validation 1** *(Sonnet D, phase 2, après T1.1-T1.3)* ☑
- Lit : `questionnaire/questionnaire.md`, `questionnaire/collecte.md`, `reports/stats_descriptives.md`, `reports/figures/m1_*.png`, `data/dictionnaire_donnees.md`, `MiniProjPythonSujet2.md` (Validation 1).
- Écrit : `reports/validation1.md` uniquement.
- Structure « 6 diapositives » en sections `##` courtes (puces, ≤ 1 écran chacune) : 1. Service étudié et objectif ; 2. Questionnaire (Form, 14 questions, échelles) ; 3. Variables retenues (features / cible `satisfaction ≥ 4` / exclues + anti-fuite en une phrase) ; 4. Collecte et stockage (chaîne Excel → CSV anonymisé, marqueurs repris tels quels) ; 5. Premier ensemble de réponses (chiffres clés + 2 figures via liens relatifs `figures/m1_….png`) ; 6. Limites et suite (M2). Auteurs : `**À COMPLÉTER PAR LE BINÔME** : noms des deux auteurs`.
- ✔ Tous les chiffres identiques à `reports/stats_descriptives.md` ; liens relatifs valides vers les fichiers existants ; aucune information absente des sources (marqueurs conservés) ; lisible en ≤ 10 minutes de présentation.

**T1.5 — Revue** *(Sonnet E, phase 3)* ☑
- Lit tous les livrables M1 ; relance `src/stats_descriptives.py` et `pytest`. Écrit : rien (rapport à l'orchestrateur, corrections faites par l'auteur concerné).
- Vérifie : cohérence questions ↔ en-têtes ↔ dictionnaire ↔ `FEATURES` ; chiffres identiques entre rapport et page Validation 1 ; aucune info de collecte inventée (tout fait non sourcé = marqueur) ; aucune donnée personnelle ni commentaire nominatif ; checklist CLAUDE.md §7.
- ✔ Rapport de revue « OK » ou liste de corrections appliquées puis revérifiées ; liste consolidée des marqueurs transmise à l'orchestrateur.

**Acceptation M1** : `questionnaire/questionnaire.md`, `questionnaire/collecte.md`, `reports/stats_descriptives.md` (+ 2 figures), `reports/validation1.md` présents et cohérents ; `stats_descriptives.py` reproductible ; `pytest` vert ; marqueurs « À COMPLÉTER PAR LE BINÔME » listés à l'utilisateur. M1 passe à ☑ côté dépôt ; la Validation 1 (présentation) reste à faire par le binôme.

**Risques**
- Invention d'informations de collecte par un agent (dates, population, taux) → règle des marqueurs + contrôle explicite en revue.
- Fuite d'identité en lisant les options → script limité aux valeurs distinctes des colonnes 2-14 ; colonne 15 (commentaires) jamais affichée en entier.
- Incohérence de chiffres entre `stats_descriptives.md` et `validation1.md` → D recopie depuis le rapport généré ; E compare.
- `matplotlib` absent → phase 0 par l'orchestrateur avant de lancer C ; si l'installation échoue, C produit le rapport sans figures et le signale.
- Import `src.prepare` depuis un script lancé par chemin → `sys.path` / `conftest.py` existant ; repli : constante recopiée.
- Faible variété des commentaires et origine des réponses → présentée comme limite, sans spéculer.
- **Question à trancher par l'utilisateur** : origine réelle des 712 réponses (impact sur la crédibilité de l'analyse) — à formuler dans `collecte.md` via marqueur, pas à deviner.

## M2 — Étape 2 : Analyse et visualisation (→ **Validation 2**)  ☑ (terminé 2026-11-19, validation 2 à envoyer au prof)
- ☑ **P** Planning Opus (2026-11-19) : 4 modules thématiques en parallèle + assemblage + page Validation 2 + revue ; `scipy` seul ajouté (voir Journal de décisions).

**Ordre d'exécution**
- **Phase 0** (orchestrateur) : installer `scipy` dans `.venv`, l'ajouter épinglé (`==`) à `requirements.txt`. Pas de seaborn ni scikit-learn.
- **Phase 1** (en parallèle) : Sonnet A → T2.1 ‖ Sonnet B → T2.2 ‖ Sonnet C → T2.3 ‖ Sonnet D → T2.4.
- **Phase 2** : Sonnet E → T2.5 puis T2.6 (après A-D).
- **Phase 3** : Sonnet F (revue, ≠ A-E) → T2.7, puis l'orchestrateur coche M2 (la Validation 2 elle-même reste au binôme).

**Règles communes (A-E)**
- Aucun agent ne touche `plan.md`, `CLAUDE.md`, `requirements.txt`, `src/prepare.py`, `src/stats_descriptives.py`, `tests/conftest.py`, `data/` ni les fichiers d'un autre agent. Aucun `git init`/commit. Ne jamais ouvrir l'Excel brut : seule source = `data/processed/dataset_complet.csv`.
- Imports en lecture seule autorisés : `CRITERES`, `FEATURES`, `SORTIE` depuis `src.prepare` ; `charger_dataset`, `repartition`, `ORDRE_FREQUENCE`, `LIBELLES_SATISFACTION` depuis `src.stats_descriptives`. Même en-tête `sys.path` que `stats_descriptives.py`.
- **Contrat de module** (A-D) : constantes en tête (dont noms des figures `DOSSIER_FIGURES / "m2_….png"`), fonctions pures typées + docstring FR, et obligatoirement :
  - `figures(df: pd.DataFrame, dossier: Path = DOSSIER_FIGURES) -> list[Path]` : enregistre ses PNG (`matplotlib` backend `Agg`, dpi 150, titres/axes/légendes en français, effectif `n` indiqué) et renvoie leurs chemins ;
  - `section_markdown(df: pd.DataFrame) -> str` : section Markdown commençant par un titre `## …`, tableaux chiffrés, liens d'images relatifs `figures/m2_….png`, 3 à 5 puces « Constats » chiffrées ;
  - `main()` : charge le CSV, appelle `figures`, affiche la section sur la sortie standard. **N'écrit aucun fichier .md.**
- Statistiques : `scipy.stats` ; arrondis 2-3 décimales ; p-values formatées (`< 0,001` si besoin) ; toujours une **taille d'effet** à côté de p ; formulation « associé à », jamais « cause ». Anti-fuite : aucune colonne ajoutée au CSV, rien écrit dans `data/`.
- Tests sur **petit DataFrame synthétique** (déterministe) + 1 test « fumée » sur le CSV réel ; `.venv\Scripts\python -m pytest -q` reste vert (anciens tests compris).

**T2.1 — Indicateurs et distribution de la satisfaction** *(Sonnet A, phase 1)* ☑
- Lit : `data/processed/dataset_complet.csv`, `src/prepare.py`, `src/stats_descriptives.py`, `reports/stats_descriptives.md`, `data/dictionnaire_donnees.md`.
- Écrit : `src/analyse_descriptive.py`, `tests/test_analyse_descriptive.py`, `reports/figures/m2_distribution_criteres.png`, `reports/figures/m2_satisfaction_classes.png`.
- Fonctions : `indicateurs(df) -> DataFrame` (8 critères + `satisfaction` : moyenne, médiane, écart-type, min, Q1, Q3, max, % de notes ≥ 4) ; `distribution_notes(df) -> DataFrame` (% de chaque note 1-5 par critère, lignes sommant à 100) ; `tableau_satisfaction_reutilisation(df)` (tableau croisé effectifs, descriptif seulement, avec mention « `reutilisation` exclue des features »).
- Figures : barres horizontales empilées 1-5 (%) des 8 critères triés par % de notes ≥ 4 ; satisfaction 1-5 colorée selon la classe `cible` (0/1) avec effectifs et %.
- ✔ `indicateurs` renvoie 9 lignes, Q1 ≤ médiane ≤ Q3 ; `distribution_notes` somme à 100 (±0,1) par ligne ; totaux = 711 ; moyennes identiques à `reports/stats_descriptives.md` ; `python src/analyse_descriptive.py` produit les 2 PNG sans erreur ; tests verts.

**T2.2 — Relations entre facteurs et facteurs associés à la satisfaction** *(Sonnet B, phase 1)* ☑
- Lit : mêmes sources que A.
- Écrit : `src/analyse_correlations.py`, `tests/test_analyse_correlations.py`, `reports/figures/m2_heatmap_spearman.png`, `reports/figures/m2_facteurs_satisfaction.png`.
- Fonctions : `matrice_spearman(df) -> DataFrame` (8 critères + `satisfaction`, 9 × 9) ; `paires_colineaires(mat, seuil=0.7)` ; `vif(df) -> Series` (diagonale de l'inverse de la matrice de corrélation des 8 critères, numpy) ; `facteurs_associes(df) -> DataFrame` par critère : ρ de Spearman avec `satisfaction` + p, moyennes satisfaits/non satisfaits (`cible`), test de Mann-Whitney + rang-bisérial, p corrigée Bonferroni (×8), trié par ρ décroissant.
- Figures : heatmap `imshow` annotée (valeurs à 2 décimales, échelle de couleur divergente centrée, barre de couleur titrée) ; barres horizontales de ρ par critère (triées).
- Constats attendus à vérifier (pas à présumer) : niveau de corrélation `qualite_support` ↔ `satisfaction` (≈ 0,82 annoncé en M0) et sa colinéarité avec les autres critères → **renvoi explicite au test avec/sans en M3 (T3.5)**.
- ✔ Matrice symétrique, diagonale = 1 ; tests synthétiques : colonne copiée → ρ = 1, VIF ≥ 1 ; tableau des facteurs de 8 lignes trié ; 2 PNG produits ; tests verts.

**T2.3 — Comparaison selon profil, fréquence et canal** *(Sonnet C, phase 1)* ☑
- Lit : mêmes sources que A.
- Écrit : `src/analyse_profils.py`, `tests/test_analyse_profils.py`, `reports/figures/m2_satisfaction_par_groupe.png`, `reports/figures/m2_criteres_par_profil.png`.
- Fonctions : `satisfaction_par_groupe(df, col) -> DataFrame` (n, satisfaction moyenne/médiane, % satisfaits ; ordre logique pour `frequence`) ; `test_kruskal(df, col)` sur `satisfaction` (H, p, ε²) ; `test_chi2(df, col)` sur `cible` × groupe (χ², ddl, p, V de Cramér, alerte si effectif attendu < 5) ; `criteres_par_groupe(df, col)` (moyennes des 8 critères par modalité). Bonferroni ×3 sur chaque famille de tests.
- Figures : 3 sous-graphiques « % de satisfaits par modalité » (profil, fréquence, canal) avec n par barre ; heatmap/tableau coloré des moyennes des 8 critères par profil (matplotlib).
- ✔ Les n par groupe somment à 711 ; p ∈ [0, 1], V et ε² ∈ [0, 1] ; petit groupe « Sur place » (≈ 41) signalé comme limite ; 2 PNG ; tests verts.

**T2.4 — Analyse des commentaires** *(Sonnet D, phase 1)* ☑
- Lit : `data/processed/dataset_complet.csv` (colonne `commentaire`, pour concevoir thèmes et lexique), `src/stats_descriptives.py`, `questionnaire/collecte.md` (section limites).
- Écrit : `src/nlp_commentaires.py`, `tests/test_nlp_commentaires.py`, `reports/figures/m2_commentaires_themes.png`.
- Fonctions (bibliothèque standard + pandas, **aucun modèle ni téléchargement**) : `normaliser(texte) -> str` (minuscules, accents retirés via `unicodedata`, ponctuation retirée) ; `mots_frequents(df, n=15)` (liste de mots vides FR en constante) ; `THEMES: dict[str, list[str]]` (ex. délais, communication, suivi, réseau, matériel, salles, remerciement/positif — à ajuster après lecture des 35 textes distincts) et `themes(texte) -> list[str]` ; `tonalite(texte) -> int` (-1/0/+1, petits lexiques positif/négatif en constantes) ; `lien_satisfaction(df) -> DataFrame` (par thème et par tonalité : n, satisfaction moyenne, % satisfaits ; comparaison avec/sans commentaire : Mann-Whitney + effet) ; `diversite(df) -> dict` (non vides, distincts, part couverte par les 5 textes les plus fréquents).
- Section : commence par l'**avertissement de faible diversité** (35 textes distincts sur 350, chiffres recalculés) ; **aucun commentaire recopié en entier** (mots-clés, thèmes, comptes seulement) ; pas d'hypothèse sur l'origine des textes au-delà de `collecte.md`.
- Figure : barres du nombre de commentaires par thème avec % de satisfaits annoté.
- ✔ Tests : `normaliser("Très BIEN, merci !") == "tres bien merci"` ; `themes` et `tonalite` sur 3-4 phrases inventées ; `diversite` sur mini DataFrame. Sur le CSV : non vides = 350, distincts = 35 (sinon expliquer l'écart) ; ≥ 80 % des commentaires non vides rattachés à au moins un thème (sinon le dire) ; aucun texte complet de commentaire dans la sortie ; PNG produit ; tests verts.

**T2.5 — Assemblage `reports/analyse.md`** *(Sonnet E, phase 2, après T2.1-T2.4)* ☑
- Lit : les 4 modules ci-dessus et leurs sorties, `reports/stats_descriptives.md`, `questionnaire/collecte.md`.
- Écrit : `src/analyse.py`, `tests/test_analyse.py`, `reports/analyse.md` (généré).
- `src/analyse.py` : charge le CSV une fois, appelle `figures` puis `section_markdown` des 4 modules, écrit `reports/analyse.md` (`utf-8`) = titre + bandeau « généré par `src/analyse.py`, ne pas modifier à la main, commande `.venv\Scripts\python src/analyse.py` » + rappel données (711 réponses, cible `satisfaction ≥ 4` = 378/333, anti-fuite en 1 phrase) + 4 sections + section « Limites » (non causal, ordinal, tests multiples, petit groupe, commentaires peu variés, représentativité non établie — formulée depuis `collecte.md`). Ne modifie pas les 4 modules (anomalie → rapport à l'orchestrateur).
- Test : `construire_rapport(df) -> str` contient les 4 titres de section et des liens `figures/m2_` ; tous les PNG référencés existent après exécution.
- ✔ `.venv\Scripts\python src/analyse.py` régénère `reports/analyse.md` + 7 figures `m2_*.png` sans erreur ; tous les liens d'image valides ; pytest vert.

**T2.6 — Page de présentation Validation 2** *(Sonnet E, après T2.5)* ☑
- Lit : `reports/analyse.md`, `reports/figures/m2_*.png`, `reports/validation1.md` (style), `MiniProjPythonSujet2.md` (Étape 2), `questionnaire/collecte.md`.
- Écrit : `reports/validation2.md` uniquement (rédigé à la main).
- Structure « 7 diapositives » (`##` courtes, puces, ≤ 1 écran) : 1. Rappel données et méthode (Spearman, tests non paramétriques, tailles d'effet) ; 2. Indicateurs et distribution de la satisfaction ; 3. Relations entre critères (colinéarité, cas `qualite_support`) ; 4. Facteurs les plus associés à la satisfaction (top 3 chiffré) ; 5. Profils / fréquence / canal ; 6. Commentaires (diversité faible d'abord, thèmes) ; 7. Conclusions, limites et suite (M3 : features retenues, test avec/sans `qualite_support`). Auteurs : marqueur `**À COMPLÉTER PAR LE BINÔME**` si toujours inconnus.
- ✔ Chaque chiffre est présent tel quel dans `reports/analyse.md` ; liens relatifs `figures/m2_….png` valides ; couvre les 7 points de l'Étape 2 du sujet ; aucune affirmation sur la provenance absente de `collecte.md` ; aucun verbatim de commentaire ; présentable en ≤ 10 minutes.

**T2.7 — Revue** *(Sonnet F, phase 3, ≠ A-E)* ☑
- Lit tous les livrables M2 ; relance `src/analyse.py` (et chaque module seul) puis `pytest`. Écrit : rien (rapport à l'orchestrateur ; corrections par l'auteur concerné, puis revérification).
- Vérifie : chiffres cohérents entre modules, `analyse.md`, `validation2.md` et `stats_descriptives.md` (711, 378/333, moyennes) ; anti-fuite (rien écrit dans `data/`, aucune colonne ajoutée, pas de causalité affirmée) ; tailles d'effet et correction multiple présentes ; figures lisibles (titres, axes, légendes FR, n) ; aucun verbatim ni nom propre ; checklist CLAUDE.md §7.
- ✔ Rapport « OK » ou corrections appliquées et revérifiées.

**Acceptation M2** : `.venv\Scripts\python src/analyse.py` régénère `reports/analyse.md` et les 7 figures `reports/figures/m2_*.png` ; `pytest` vert ; `reports/validation2.md` présente des conclusions chiffrées et visualisées, cohérentes avec `analyse.md`, réutilisables dans le rapport final. M2 passe à ☑ côté dépôt ; la Validation 2 (présentation) reste au binôme.

**Risques**
- `scipy` non installable → phase 0 bloquante ; repli : Spearman = Pearson sur rangs (`pandas.rank`), tests omis et signalés.
- p-values toutes « significatives » avec n = 711 → tailles d'effet obligatoires, conclusions sur l'ampleur.
- Échelles ordinales à nombreuses ex-aequo → Spearman/Kruskal (gèrent les ex-aequo), pas de moyennes interprétées seules.
- Surinterprétation des commentaires (35 textes répétés) → avertissement en tête, pas de modèle, pas de verbatim, pas de spéculation sur l'origine.
- Conclusions causales ou ciblant `qualite_support` comme « cause » → vocabulaire « associé à », décision feature renvoyée à M3.
- Petits effectifs (« Sur place » ≈ 41, « Manager fonctionnel » ≈ 57) → n affiché, alerte chi² si attendu < 5.
- Incohérence de chiffres entre `analyse.md` et `validation2.md` → E recopie depuis le fichier généré, F compare.
- Conflits de fichiers → chaque agent n'écrit que ses fichiers listés ; seul E écrit `analyse.md`/`validation2.md` ; seul l'orchestrateur touche `requirements.txt`/`plan.md`.

## M3 — Étape 3 : Modélisation prédictive (→ **Validation 3**)  ☑ (terminé 2026-11-19, validation 3 à présenter)
- ☑ **P** Planning Opus (2026-11-19) : cible inchangée (`satisfaction ≥ 4`, 378/333), features = `FEATURES` de `src/prepare.py` (± `qualite_support`), protocole split 80/20 → CV 5 plis → test unique, règle de choix fixée avant le test, 4 modules + rapport généré + page Validation 3 + revue (voir Journal de décisions).

**Ordre d'exécution**
- **Phase 0** (orchestrateur) : installer `scikit-learn` dans `.venv`, l'ajouter épinglé (`==`) à `requirements.txt`. Pas de SHAP (M4), pas de seaborn.
- **Phase 1** (seul) : Sonnet A → T3.1 (socle commun : split + pipeline ; tout le reste en dépend).
- **Phase 2** (en parallèle, après T3.1) : Sonnet B → T3.2 ‖ Sonnet C → T3.3.
- **Phase 3** : Sonnet D → T3.4 puis T3.5 (après B et C).
- **Phase 4** : Sonnet E (revue, ≠ A-D) → T3.6, puis l'orchestrateur coche M3 (la Validation 3 elle-même reste au binôme).

**Règles communes (A-D)**
- Aucun agent ne touche `plan.md`, `CLAUDE.md`, `requirements.txt`, `data/`, `tests/conftest.py`, les modules `src/` de M0-M2 ni les fichiers d'un autre agent. Aucun `git init`/commit. Ne jamais ouvrir l'Excel brut : seule source = `data/processed/dataset_complet.csv`.
- Imports en lecture seule : `FEATURES`, `CRITERES`, `COLONNES_EXCLUES`, `SORTIE` depuis `src.prepare` ; `charger_dataset` depuis `src.stats_descriptives` ; même en-tête `sys.path` que les modules M2.
- Style : constantes en tête (`RANDOM_STATE = 42`, noms de figures `DOSSIER_FIGURES / "m3_….png"`), fonctions pures typées + docstring FR, `matplotlib` backend `Agg`, dpi 150, titres/axes/légendes en français avec `n` indiqué ; arrondis 3 décimales ; `logging` ou sorties claires, pas de `print` de debug.
- **Anti-fuite** : `X` ne contient **que** des colonnes de `FEATURES` (jamais `satisfaction`, `reutilisation`, `cible`, `commentaire`, ni thèmes/tonalité des commentaires) ; aucun `fit` hors `Pipeline` ; aucune fonction de comparaison/réglage ne reçoit `X_test`/`y_test`.
- Tests sur **petit DataFrame synthétique déterministe** (rapides : grilles réduites, `cv=3` autorisé en test) + 1 test « fumée » sur le CSV réel ; `.venv\Scripts\python -m pytest -q` reste vert (44 anciens tests compris) en < 2 min.
- Rédaction : factuelle, « associé à », jamais causal ; échantillon de convenance (cf. `questionnaire/collecte.md`) → pas de généralisation au-delà des répondants.

**T3.1 — Socle : données, split, pipeline** *(Sonnet A, phase 1)* ☑
- Lit : `src/prepare.py`, `src/stats_descriptives.py`, `data/dictionnaire_donnees.md`, `data/processed/dataset_complet.csv`, ce plan (Journal M3).
- Écrit : `src/modelisation.py`, `tests/test_modelisation.py`.
- Constantes : `RANDOM_STATE = 42`, `TAILLE_TEST = 0.2`, `N_PLIS = 5`, `CATEGORIELLES = ["profil", "frequence", "canal"]`, `FEATURES_COMPLET = FEATURES`, `FEATURES_SANS_QS = [f for f in FEATURES if f != "qualite_support"]`, `JEUX_FEATURES = {"complet": …, "sans_qualite_support": …}`, `SCORING = {"f1_macro", "precision_macro", "recall_macro", "roc_auc", "accuracy"}`.
- Fonctions : `charger_xy(df, features) -> (X, y)` (lève `ValueError` si une colonne de `COLONNES_EXCLUES` est demandée) ; `decouper(X, y) -> X_train, X_test, y_train, y_test` (stratifié, graine fixe) ; `construire_preprocesseur(features) -> ColumnTransformer` (OneHot sur les catégorielles présentes, `StandardScaler` sur les critères présents ; noms lisibles via `get_feature_names_out`) ; `construire_modeles() -> dict[str, (estimateur, grille)]` pour `baseline` (Dummy most_frequent, grille vide), `regression_logistique` (`C` ∈ {0,01 ; 0,1 ; 1 ; 10}, `max_iter=1000`), `random_forest` (`n_estimators=300`, `max_depth` ∈ {None, 5, 10}, `min_samples_leaf` ∈ {1, 5}), `gradient_boosting` (`n_estimators` ∈ {100, 200}, `learning_rate` ∈ {0,05 ; 0,1}, `max_depth` ∈ {2, 3}) ; `construire_pipeline(nom, features) -> Pipeline` (`("prep", …), ("modele", …)`) ; `validation_croisee() -> StratifiedKFold` (shuffle, graine).
- ✔ Tests : `charger_xy` refuse `satisfaction`/`reutilisation`/`cible`/`commentaire` ; `FEATURES_SANS_QS` a 10 colonnes sans `qualite_support` ; split réel = 568/143, disjoint, % de satisfaits train/test à ±2 pts de 53,2 % ; le pipeline commence par un `ColumnTransformer` et s'ajuste/prédit sur un mini DataFrame ; une modalité inconnue en prédiction ne lève pas d'erreur ; 4 modèles déclarés ; tests verts.

**T3.2 — Comparaison en validation croisée, sensibilité et règle de choix** *(Sonnet B, phase 2)* ☑
- Lit : `src/modelisation.py`, `reports/analyse.md` (sections corrélations et synthèse), ce plan (Journal M3, règle de choix).
- Écrit : `src/comparaison.py`, `tests/test_comparaison.py`, `reports/figures/m3_comparaison_cv.png`.
- Fonctions (toutes sur **`X_train`/`y_train` uniquement**) : `regler_et_evaluer(nom, features, X_train, y_train) -> dict` (`GridSearchCV` scoring `f1_macro`, `refit=True`, puis scores CV du meilleur réglage pour les 5 métriques : moyenne ± écart-type issus de `cv_results_` ; meilleurs hyperparamètres ; estimateur ajusté) ; `comparer_jeux(X_train, y_train) -> DataFrame` (4 modèles × 2 jeux = 8 lignes) ; `controle_cible_permutee(X_train, y_train) -> dict` (régression logistique avec `y` mélangé, F1 macro CV attendu ≈ 0,5 : contrôle qu'aucune fuite structurelle ne gonfle les scores) ; `ecart_avec_sans(resultats) -> DataFrame` (ΔF1 et ΔROC-AUC par modèle) ; `choisir(resultats) -> dict` appliquant la **règle fixée dans le Journal** (constante `REGLE_CHOIX` en texte + code ; renvoie jeu, modèle, justification en une phrase) ; `figures(resultats, dossier)` (barres F1 macro moyen ± écart-type par modèle, 2 couleurs = 2 jeux, ligne horizontale = baseline) ; `section_markdown(resultats, controle, choix) -> str` (tableau comparatif « moyenne ± écart-type », tableau avec/sans, contrôle permuté, choix + justification, 3-5 constats chiffrés) ; `main()` (split via T3.1, affiche la section, ne touche jamais au test, n'écrit aucun .md).
- ✔ Tests : `choisir` sur résultats synthétiques couvre les 3 cas (sans QS retenu ; repli sur jeu complet si F1 < baseline + 0,10 ; départage à un écart-type au profit du modèle plus simple) ; `comparer_jeux` renvoie 8 lignes, écarts-types ≥ 0, baseline F1 macro ≤ 0,40 sur données réelles ; contrôle permuté F1 ≤ 0,60 ; aucune signature ne prend `X_test` ; PNG produit ; tests verts.

**T3.3 — Évaluation finale, interprétation, sauvegarde** *(Sonnet C, phase 2, en parallèle de B)* ☑
- Lit : `src/modelisation.py`, `src/prepare.py`, ce plan (Journal M3, champs de `meta.json`), `CLAUDE.md` §5.
- Écrit : `src/evaluation.py`, `tests/test_evaluation.py` (code seulement ; ses figures et `models/` sont produits par `src/train.py` en T3.4).
- Fonctions (reçoivent un pipeline **déjà ajusté** sur le train) : `metriques_test(pipe, X_test, y_test, seuil=0.5) -> dict` (F1 macro, précision/rappel macro et par classe, ROC-AUC, accuracy, matrice de confusion) ; `figure_matrice_confusion(...)` → `m3_matrice_confusion.png` (libellés « non satisfait / satisfait », effectifs) ; `figure_roc(...)` → `m3_roc.png` (AUC dans la légende, diagonale du hasard) ; `importances(pipe, X, y) -> DataFrame` (importance par permutation sur les **features d'origine**, `n_repeats=20`, graine, scoring `f1_macro`, moyenne ± écart-type) + `coefficients(pipe)` si le modèle est linéaire (sinon `None`) ; `figure_importances(...)` → `m3_importances.png` ; `construire_meta(pipe, features, choix, metriques_cv, metriques_test, n_train, n_test) -> dict` (champs du Journal M3 + modalités connues de chaque catégorielle lues dans le `OneHotEncoder` ajusté + versions `sklearn.__version__`/Python + `classes = {0: "non satisfait", 1: "satisfait"}`) ; `sauvegarder(pipe, meta, dossier=models)` (`joblib.dump` + JSON `utf-8`, indenté) ; `charger_modele(dossier=models) -> (pipe, meta)` (avertit si la version sklearn diffère) — destinée à l'interface M4.
- ✔ Tests (synthétiques, `tmp_path`) : métriques ∈ [0, 1], matrice 2 × 2 sommant à `len(y_test)` ; aller-retour `sauvegarder`/`charger_modele` → mêmes probabilités sur un exemple ; `meta.json` contient `features`, `seuil`, `version_sklearn`, `metriques_test`, `modalites` ; importances = une ligne par feature d'origine ; 3 figures créées dans `tmp_path` ; tests verts.

**T3.4 — Assemblage `src/train.py` et `reports/modelisation.md`** *(Sonnet D, phase 3, après T3.2 et T3.3)* ☑
- Lit : `src/modelisation.py`, `src/comparaison.py`, `src/evaluation.py`, `reports/analyse.md`, `questionnaire/collecte.md` (limites), `src/analyse.py` (style du bandeau).
- Écrit : `src/train.py`, `tests/test_train.py` ; générés par l'exécution : `reports/modelisation.md`, `reports/figures/m3_comparaison_cv.png`, `m3_matrice_confusion.png`, `m3_roc.png`, `m3_importances.png`, `models/model.joblib`, `models/meta.json`.
- `main()` dans cet ordre strict : charger CSV → split (T3.1) → `comparer_jeux` + `controle_cible_permutee` sur le train → `choisir` → **un seul appel** à l'évaluation finale du pipeline retenu (déjà ajusté sur le train par `GridSearchCV`) sur le test → importances (+ coefficients) → `sauvegarder` → écrire `reports/modelisation.md`. Ne modifie pas les modules B/C (anomalie → rapport à l'orchestrateur).
- `reports/modelisation.md` (généré, `utf-8`) : bandeau « généré par `src/train.py`, ne pas modifier à la main, commande `.venv\Scripts\python src/train.py` » ; 1. Données et cible (711, 378/333, features, exclusions anti-fuite) ; 2. Protocole (split 568/143, pipeline, CV 5 plis, grilles, F1 macro de sélection, test unique) ; 3. Comparaison CV (section B) ; 4. Sensibilité avec/sans `qualite_support` ; 5. Contrôles anti-fuite (liste des garde-fous + cible permutée) ; 6. Modèle retenu et justification (règle fixée avant le test) ; 7. Résultats sur le test (tableau + matrice + ROC, comparaison au score CV) ; 8. Interprétation (importances/coefficients, sens des effets, « associé à ») ; 9. Limites (petit échantillon de convenance, notes ordinales traitées en numérique, neutres = non satisfaits, CV de `GridSearchCV` légèrement optimiste, modèle entraîné sur 80 %, pas de généralisation hors répondants).
- Test : `construire_rapport(...) -> str` contient les 9 titres et des liens `figures/m3_` ; après exécution, tous les PNG référencés et `models/model.joblib`/`meta.json` existent ; le modèle rechargé prédit une probabilité ∈ [0, 1] sur un exemple type construit depuis `meta["modalites"]`.
- ✔ `.venv\Scripts\python src/train.py` régénère tout sans erreur en < 3 min, résultats identiques à la relance (graine) ; le test n'est évalué qu'une fois (vérifiable dans le code) ; pytest vert.

**T3.5 — Page de présentation Validation 3** *(Sonnet D, après T3.4)* ☑
- Lit : `reports/modelisation.md`, `reports/figures/m3_*.png`, `models/meta.json`, `reports/validation2.md` (style), `MiniProjPythonSujet2.md` (Étape 3), `questionnaire/collecte.md`.
- Écrit : `reports/validation3.md` uniquement (rédigé à la main).
- Structure « 6 diapositives » (`##` courtes, puces, ≤ 1 écran) : 1. Problème et cible (classification binaire, classes équilibrées, anti-fuite) ; 2. Protocole (split 80/20, pipeline, CV 5 plis, test unique, F1 macro) ; 3. Modèles testés et performances CV (tableau ± écart-type + figure, baseline) ; 4. Sensibilité avec/sans `qualite_support` et choix du jeu ; 5. Modèle retenu : justification + résultats test (matrice, ROC) ; 6. Interprétation, limites et suite (M4 : interface + SHAP). Auteurs : marqueur `**À COMPLÉTER PAR LE BINÔME**` si toujours inconnus.
- ✔ Chaque chiffre présent tel quel dans `reports/modelisation.md` ; liens `figures/m3_….png` valides ; couvre « modèles testés, performances, modèle retenu » (Validation 3 du sujet) ; aucune affirmation de provenance absente de `collecte.md` ; présentable en ≤ 10 minutes.

**T3.6 — Revue** *(Sonnet E, phase 4, ≠ A-D)* ☑
- Lit tous les livrables M3 ; relance `src/train.py` puis `pytest`. Écrit : rien (rapport à l'orchestrateur ; corrections par l'auteur concerné, puis revérification).
- Vérifie : anti-fuite (colonnes de `X`, `fit` uniquement dans les pipelines, split avant tout ajustement, test utilisé une fois et sans décision prise après) ; équité (même split, mêmes plis, même métrique de sélection pour tous) ; règle de choix appliquée telle que fixée ; chiffres identiques entre `modelisation.md`, `validation3.md` et `meta.json` ; `meta.json` suffisant pour M4 ; scores suspects (F1 ≈ 1) expliqués ; figures lisibles ; pas de causalité ni de surinterprétation ; checklist CLAUDE.md §7.
- ✔ Rapport « OK » ou corrections appliquées et revérifiées.

**Acceptation M3** : `.venv\Scripts\python src/train.py` régénère `reports/modelisation.md`, les 4 figures `m3_*.png`, `models/model.joblib` et `models/meta.json` ; comparaison équitable (baseline + 3 modèles × 2 jeux, moyenne ± écart-type) ; test utilisé une seule fois ; choix argumenté selon une règle fixée avant le test ; résultats interprétés ; `pytest` vert ; `reports/validation3.md` cohérent. M3 passe à ☑ côté dépôt ; la Validation 3 (présentation) reste au binôme.

**Risques**
- `scikit-learn` non installable → phase 0 bloquante, rien ne démarre ; signalé à l'utilisateur.
- Scores très élevés avec `qualite_support` (quasi-reformulation de la cible) → sensibilité obligatoire, jeu sans QS de référence, écart rapporté sans masquer la meilleure performance du jeu complet.
- Écarts faibles entre modèles (n_test = 143, écarts-types CV de quelques points) → départage par simplicité, pas de « vainqueur » affirmé au-delà de l'incertitude.
- Tentation de re-régler après avoir vu le test → règle figée dans le code avant, une seule évaluation, revue dédiée.
- Optimisme de la CV issue de `GridSearchCV` (pas de CV imbriquée) → grilles petites, limite écrite dans le rapport ; le test reste l'estimation non biaisée.
- Importances par permutation biaisées par la colinéarité modérée (VIF max 2,5) → présentées comme indicatives ; SHAP en M4.
- Incompatibilité de version du `.joblib` en M4/exécutable → version sklearn dans `meta.json`, `charger_modele` avertit ; même `requirements.txt`.
- Tests lents (grilles) → grilles réduites et `cv=3` dans les tests synthétiques ; un seul test fumée sur données réelles.
- Conflits de fichiers → chaque agent n'écrit que ses fichiers listés ; seul D exécute `train.py` (figures, `models/`, `modelisation.md`) ; seul l'orchestrateur touche `requirements.txt`/`plan.md`.

## M4 — Étape 4 : Interface et explicabilité  ☑ (terminé 2026-11-20)
- ☑ **P** Planning Opus (2026-11-20) : Tkinter + SHAP linéaire exact en formule fermée (sans paquet `shap`) + PyInstaller `--onedir` ; 3 agents + 1 revue (voir Journal de décisions).

**Ordre d'exécution**
- **Phase 0** (orchestrateur) : installer `pyinstaller` dans `.venv`, l'ajouter épinglé (`==`) à `requirements.txt`. **Pas de `shap`**. Vérifier `.venv\Scripts\python -c "import tkinter"`.
- **Phase 1** (en parallèle) : Sonnet A → T4.1 ‖ Sonnet B → T4.2 (B code contre le **contrat d'API** ci-dessous, sans créer ni modifier `src/explication.py`). À la fin de la phase, l'orchestrateur lance `pytest` complet ; écart au contrat → corrigé par l'auteur fautif.
- **Phase 2** : Sonnet C → T4.3 (après A et B).
- **Phase 3** : Sonnet D (revue unique, ≠ A-C) → T4.4, puis l'orchestrateur coche M4.

**Règles communes** : aucun agent ne touche `plan.md`, `CLAUDE.md`, `requirements.txt`, `data/`, `tests/conftest.py`, les modules `src/` de M0-M3, `models/model.joblib`, `models/meta.json` ni les fichiers d'un autre agent. Aucun `git init`/commit. Ne jamais ouvrir l'Excel brut. Pas de ré-entraînement. Style : constantes en tête, fonctions typées + docstring FR, `logging` (pas de `print` de debug), textes d'interface en français. Formulation des explications : « a contribué à / tiré vers », jamais causal ; rappeler « indicatif, modèle entraîné sur 568 réponses ».

**Contrat d'API `src/explication.py`** (fixe ; dépendances à l'import : stdlib, `numpy`, `pandas`, `joblib`, `sklearn` seulement — **n'importe pas `src.evaluation`** (force le backend `Agg`) ; `matplotlib` et `src.modelisation` importés uniquement dans `main()`)
```python
RACINE: Path                      # Path(__file__).resolve().parents[1]
FICHIER_REFERENCE = "reference_explication.json"
CRITERES_NOTES = ["prise_en_charge", "resolution", "communication", "suivi",
                  "salles_reunion", "reseau", "materiel"]           # notes entières 1-5
LIBELLES: dict[str, str]          # 10 variables -> libellé FR court (ex. "resolution": "Temps de résolution")

def chemin_ressource(relatif: str) -> Path
    # Path(getattr(sys, "_MEIPASS", RACINE)) / relatif  (exe PyInstaller ou dépôt)

@dataclass(frozen=True)
class ModeleCharge:
    pipe: Pipeline; meta: dict; reference: np.ndarray; colonnes: list[str]

def charger(dossier: Path | None = None) -> ModeleCharge
    # défaut chemin_ressource("models") ; lit model.joblib, meta.json, reference_explication.json ;
    # FileNotFoundError au message FR clair si un fichier manque ; vérifie que `colonnes`
    # == pipe.named_steps["prep"].get_feature_names_out() (ValueError sinon) ;
    # warnings.warn si meta["version_sklearn"] != sklearn.__version__.

def valider_saisie(saisie: dict, meta: dict) -> dict
    # clés EXACTEMENT meta["features"] (manquante/en trop -> ValueError) ; profil/frequence/canal
    # ∈ meta["modalites"][col] ; notes : int (ou str "1".."5" convertie) dans 1..5, bool/float
    # non entier refusés ; ValueError au message FR nommant la variable. Renvoie un dict normalisé.

def predire(modele: ModeleCharge, saisie: dict) -> dict
    # {"probabilite": float (classe 1), "classe": 0|1 (proba >= meta["seuil"]),
    #  "libelle": meta["classes"][str(classe)], "seuil": float}

def expliquer(modele: ModeleCharge, saisie: dict) -> dict
    # {"base": float (log-odds de référence), "logit": float (= decision_function),
    #  "contributions": DataFrame[variable, libelle, valeur, contribution]}
    # 10 lignes (une par variable d'origine, one-hot sommées), triées par |contribution| décroissante ;
    # base + contributions.sum() == logit à 1e-9 près.

def analyser(modele: ModeleCharge, saisie: dict) -> dict
    # valider_saisie puis {"saisie": ..., "prediction": predire(...), "explication": expliquer(...)}

def exemple_saisie(meta: dict) -> dict
    # exemple type valide : 1re modalité de chaque catégorielle, toutes les notes = 3

def calculer_reference(pipe: Pipeline, X_train: pd.DataFrame) -> tuple[np.ndarray, list[str]]
    # moyenne des colonnes de pipe["prep"].transform(X_train) + noms de colonnes

def main() -> None
    # recharge CSV, charger_xy(df, meta["features"]) + decouper (split M3 identique),
    # écrit models/reference_explication.json et reports/figures/m4_contributions_globales.png
    # (moyenne des |contribution| par variable sur le train, barres horizontales, n indiqué).
```
Regroupement one-hot → variable : par la structure du `ColumnTransformer` (`transformers_` + longueurs de `categories_`), **pas** par découpage des noms de colonnes.

**T4.1 — Explication et prédiction sans interface** *(Sonnet A, phase 1)* ☑
- Lit : `src/modelisation.py`, `src/evaluation.py` (`charger_modele`, `coefficients`, `_modalites`), `models/meta.json`, `reports/modelisation.md` (§ interprétation), ce plan (Journal M4, contrat).
- Écrit : `src/explication.py`, `tests/test_explication.py` ; généré par `python src/explication.py` : `models/reference_explication.json`, `reports/figures/m4_contributions_globales.png`.
- ✔ Tests : additivité `base + Σ = pipe.decision_function` (1e-9) sur l'exemple type et 5 saisies variées ; `predire` = `pipe.predict_proba` ; 10 contributions, variables = `meta["features"]` ; contribution d'un critère = `coef × (x_std − ref)` calculée à la main ; `valider_saisie` refuse note 0, 6, 3.5, `True`, modalité inconnue, clé manquante/en trop ; proba(toutes notes 5) > proba(toutes notes 1) ; `charger()` fonctionne après `monkeypatch.chdir(tmp_path)` ; `chemin_ressource` suit `sys._MEIPASS` monkeypatché ; référence : colonnes des critères ≈ 0 (StandardScaler ajusté sur le train) et chaque bloc one-hot somme à 1. `python src/explication.py` sans erreur ; pytest vert.

**T4.2 — Interface Tkinter** *(Sonnet B, phase 1, contre le contrat)* ☑
- Lit : contrat ci-dessus, `models/meta.json`, `src/evaluation.py` (`CLASSES`), `data/dictionnaire_donnees.md` (libellés).
- Écrit : `src/app.py`, `tests/test_app.py`.
- Fenêtre (titre « Satisfaction Support IT — prédiction ») : 3 `ttk.Combobox` en lecture seule (valeurs issues de `meta["modalites"]`, `frequence` dans l'ordre Rarement → Plusieurs fois par semaine) ; 7 `tk.Scale` entiers 1-5 (défaut 3) avec libellés FR ; bouton **Prédire** ; résultat : « Probabilité d'être satisfait : 72 % » + libellé coloré (satisfait / non satisfait, seuil 0,5) ; graphique en barres horizontales des 10 contributions (vert = vers « satisfait », rouge = vers « non satisfait », triées, axe « Contribution (log-odds) », ligne 0) ; phrase des 3 principaux facteurs ; mention « Résultat indicatif — modèle de régression logistique entraîné sur 568 réponses » ; ligne Auteurs = constante `AUTEURS = "À compléter par le binôme"`. Erreurs (`ValueError`, modèle introuvable) → `messagebox.showerror` au message FR, jamais de trace brute.
- Fonctions testables sans fenêtre : `lire_saisie(valeurs: dict[str, str]) -> dict` ; `texte_resultat(prediction: dict) -> str` ; `phrase_facteurs(contribs: pd.DataFrame, n=3) -> str` ; `figure_contributions(contribs: pd.DataFrame) -> matplotlib.figure.Figure` (objet `Figure`, pas `pyplot`) ; `selftest() -> int` (charge, `analyser(exemple_saisie)`, contrôle additivité et proba ∈ [0,1], **aucune fenêtre Tk**, renvoie 0 sinon 1, robuste à `sys.stdout is None` en mode fenêtré) ; `main(argv: list[str] | None = None) -> int` (`--selftest` → `selftest()`, sinon lance la fenêtre). En-tête `sys.path` identique aux modules existants ; `if __name__ == "__main__": sys.exit(main())`.
- ✔ Tests (sans ouvrir de fenêtre) : `texte_resultat` contient « % » et le libellé ; `figure_contributions` → 10 barres, couleurs selon le signe ; `phrase_facteurs` cite les 3 variables de plus grande |contribution| ; `main(["--selftest"]) == 0` ; `lire_saisie` + `valider_saisie` refusent une note « 7 ». Lancement manuel `python src/app.py` ouvre la fenêtre (vérifié par B, capture non requise).

**T4.3 — Packaging, test de l'exe, README d'utilisation** *(Sonnet C, phase 2)* ☑
- Lit : `src/app.py`, `src/explication.py`, `requirements.txt`, `.gitignore`.
- Écrit : `build_exe.ps1` (racine), `tests/test_exe.py`, `README.md` (créé, ou section « Utilisation de l'application » ajoutée sans toucher le reste) ; génère `build/`, `dist/SatisfactionSupportIT/`, `dist/SatisfactionSupportIT.zip` (non versionnés).
- `build_exe.ps1` : vérifie que `models/model.joblib`, `meta.json`, `reference_explication.json` existent, puis `.venv\Scripts\pyinstaller --noconfirm --clean --onedir --windowed --name SatisfactionSupportIT --paths . --add-data "models;models" src/app.py` (ajouter `--hidden-import`/`--collect-submodules sklearn` **seulement** si le selftest échoue), lance `dist\SatisfactionSupportIT\SatisfactionSupportIT.exe --selftest` et vérifie `$LASTEXITCODE -eq 0`, puis `Compress-Archive` → `dist/SatisfactionSupportIT.zip`.
- `tests/test_exe.py` : `skip` si l'exe est absent ; `subprocess.run([exe, "--selftest"], timeout=120)` → code 0 ; exe lancé depuis un autre répertoire de travail (`cwd=tmp_path`) → code 0.
- Contrôle « machine propre » léger : copier `dist/SatisfactionSupportIT/` dans un dossier temporaire hors du dépôt et relancer `--selftest` (code 0) ; lancer l'exe sans argument, vérifier qu'il tourne encore après 5 s, puis l'arrêter.
- README (FR, sobre) : prérequis, `pip install -r requirements.txt`, `python src/explication.py` (référence), `python src/app.py`, `.\build_exe.ps1`, emplacement et lancement de l'exe, utilisation (saisie → Prédire → lecture du graphique : unité log-odds, vert/rouge), limites (indicatif, 568 réponses, non causal), auteurs `**À COMPLÉTER PAR LE BINÔME**`.
- ✔ `.\build_exe.ps1` réussit ; selftest de l'exe = 0 depuis le dépôt et depuis une copie hors dépôt ; zip créé ; pytest vert (test exe compris) ; taille du dossier exe indiquée dans le rapport.

**T4.4 — Revue** *(Sonnet D, phase 3, ≠ A-C)* ☑
- Lit tous les livrables M4 ; relance `python src/explication.py`, `pytest`, le selftest de l'exe. Écrit : rien (rapport ; corrections par l'auteur concerné).
- Vérifie : contrat respecté ; additivité exacte ; pas de `qualite_support` ni colonne exclue saisissable ; modèle et référence M3 inchangés (même split) ; pas de chemin absolu ; textes FR, non causaux ; graphique lisible (titre, axe, légende) ; checklist CLAUDE.md §7.
- ✔ Rapport « OK » ou corrections appliquées et revérifiées.

**Acceptation M4** : `python src/app.py` et l'exe `dist/SatisfactionSupportIT/SatisfactionSupportIT.exe` ouvrent une fenêtre où l'on saisit profil, fréquence, canal et 7 notes, puis affichent la probabilité, le libellé prédit et le graphique des contributions par variable ; `--selftest` de l'exe renvoie 0 (y compris copié hors dépôt) ; `pytest` vert ; README d'utilisation présent. M4 passe alors à ☑.

**Risques**
- Contrat mal suivi entre A et B (phase parallèle) → signatures figées ici ; pytest complet par l'orchestrateur en fin de phase 1.
- Référence d'explication incohérente si `train.py` est relancé avec un autre split → même `decouper` (graine 42) ; test « critères ≈ 0, blocs one-hot = 1 » ; relancer `explication.py` après tout `train.py`.
- PyInstaller : modules sklearn/scipy manquants → selftest l'exhibe, `--collect-submodules` en dernier recours ; antivirus/SmartScreen sur un exe non signé → signalé dans le README.
- Mode `--windowed` : `sys.stdout` vaut `None` → `selftest` n'écrit pas sur la sortie standard (code de sortie seul).
- Écart de version sklearn entre `.joblib` et environnement → `charger` avertit ; même `requirements.txt` pour le build.
- Contributions en log-odds peu intuitives → légende et phrase des 3 principaux facteurs ; lecture « associé à », pas causale ; corrélation entre critères (indépendance supposée par SHAP linéaire) notée comme limite pour le rapport M5.
- Tkinter absent du Python installé → contrôle en phase 0 ; bloquant, signalé à l'utilisateur.

## M5 — Livrables finaux & clôture  ☑ (terminé 2026-11-20)
- ☑ **P** Planning Opus (2026-11-20) : budget réduit = 2 agents Sonnet séquentiels (A rapport Word, puis B remise du dossier `livrable/`) + 1 revue C ; aucun push GitHub (voir Journal de décisions).

**Ordre d'exécution**
- **Phase 1** : Sonnet A → T5.1 (rapport).
- **Phase 2** : Sonnet B → T5.2 (après A : le rapport doit exister pour être référencé dans `livrable/` et dans la présentation).
- **Phase 3** : Sonnet C (revue, ≠ A/B) → T5.3, corrections par l'auteur concerné, puis l'orchestrateur coche M5.

**Règles communes** : aucun agent ne touche `plan.md`, `CLAUDE.md`, `requirements.txt` (racine), `data/`, `models/`, `src/`, `tests/` du dépôt (lecture seule) ni les fichiers d'un autre agent. Aucun `git init`/commit/push. Ne jamais ouvrir l'Excel brut. Pas de ré-entraînement ni de rebuild de l'exe. Scripts de génération des .docx **dans le scratchpad** (`…\scratchpad\`, outils `md2docx.py` / `presentation.md` existants réutilisables), jamais dans le dépôt. Textes livrés : FR, auteurs « ARIFET Oussema et BEN ALI Anis », **aucun jargon interne** (« M0-M5 », « agent », « Sonnet/Opus », « plan.md », « orchestrateur », « T4.2 »…), aucune donnée personnelle, aucun verbatim de commentaire, formulation « associé à », jamais causale.

**Faits imposés** (ne rien ajouter d'autre sur la collecte) : collecte par **Microsoft Forms** auprès de collaborateurs de l'entreprise (diffusion e-mail, Teams, contact direct, 09-13/11/2026) ; **712 réponses brutes → 711** après suppression d'1 doublon exact ; taux de réponse **non calculable** ; identités supprimées à la préparation. Cible = `satisfaction ≥ 4` (378 satisfaits / 333 non). Modèle = **régression logistique (C = 0,01) sans `qualite_support`**, split stratifié 80/20 (568/143), CV 5 plis F1 macro **0,758 ± 0,029**, test unique **F1 macro 0,824, ROC-AUC 0,896** ; avec `qualite_support` CV 0,85-0,87 (rejeté : reformulation de la satisfaction). Explicabilité = **SHAP linéaire exact** (φ = coef × (x − moyenne train), additivité testée). Tout autre chiffre est recopié depuis `reports/modelisation.md` / `models/meta.json` (virgule décimale dans le rapport).

**T5.1 — Rapport final Word** *(Sonnet A, phase 1)* ☑
- Lit : `MiniProjPythonSujet2.md` (« Livrable »), `questionnaire/collecte.md`, `questionnaire/questionnaire.md`, `reports/analyse.md` (synthèse), `reports/modelisation.md`, `models/meta.json`, `README.md` (limites), `src/explication.py` (docstring de la méthode), `reports/figures/m4_contributions_globales.png`, `reports/figures/m3_matrice_confusion.png` ; scratchpad `md2docx.py`.
- Écrit : `livrable/04_Rapport_final.docx` (+ source/script dans le scratchpad uniquement).
- Contenu, dans cet ordre, titres courts : en-tête (titre, auteurs, date) ; 1. Contexte et objectif (support IT de la DSI, prédire la satisfaction et l'expliquer) ; 2. Sources des données (Forms, population, période, 712 → 711, anonymisation, taux non calculable) ; 3. Techniques (préparation pandas, analyse Spearman/tests non paramétriques + tailles d'effet, pipeline scikit-learn, comparaison baseline/logistique/random forest/gradient boosting en CV 5 plis, interface Tkinter, exe PyInstaller) ; 4. Résultats (constats clés d'analyse + **1 petit tableau** ≤ 5 lignes : CV vs test, avec/sans `qualite_support`) ; 5. Choix du modèle (règle fixée avant le test, performances proches, simplicité, coefficients lisibles, rejet de `qualite_support`) ; 6. Choix de l'explicabilité (SHAP linéaire exact vs permutation/LIME/paquet `shap` : exact pour un modèle linéaire, local + global, additif, sans dépendance lourde dans l'exe) ; 7. Limites (échantillon de convenance, 35 commentaires distincts, notes ordinales traitées en numérique, neutres = non satisfaits, indépendance supposée par SHAP linéaire, n_test = 143, non causal) ; Livrables (exe, code, questionnaire, dataset — sans URL inventée).
- Mise en page : A4, marges 2 cm, Calibri/Arial 10-11 pt, interligne simple, **1 seule figure** (`m4_contributions_globales.png`, largeur ≤ 12 cm, légende), 1 tableau.
- ✔ Le .docx s'ouvre avec python-docx ; **contrôle de longueur par estimation** (Word/LibreOffice indisponibles) : 700-900 mots de corps (compte affiché dans le rapport d'agent), exactement 1 image et 1 tableau, section A4 vérifiée par python-docx ; les 4 exigences du sujet (techniques, sources, résultats, argumentation modèle + explicabilité) ont chacune une section ; chiffres = faits imposés ; aucun jargon interne (grep sur le texte extrait).

**T5.2 — Remise finale du dossier `livrable/`** *(Sonnet B, phase 2, après T5.1)* ☑
- Lit : arborescence actuelle de `livrable/`, `README.md`, `requirements.txt`, `pytest.ini`, `build_exe.ps1`, `src/app.py`, `src/explication.py`, `tests/test_app.py`, `tests/test_explication.py`, `tests/test_exe.py`, `questionnaire/*.md`, scratchpad `presentation.md` + `md2docx.py`.
- Écrit (uniquement sous `livrable/`) :
  - `livrable/code_source/` : copier **sans changer la logique** `src/app.py`, `src/explication.py`, `build_exe.ps1`, `tests/test_app.py`, `tests/test_explication.py`, `tests/test_exe.py`, `models/reference_explication.json`, `requirements.txt` (copie du racine, à jour avec pyinstaller) ; `README.md` d'utilisation (dérivé du README racine : installation, lancement sources/exe, tests, structure, limites, auteurs). Seuls les **commentaires/docstrings** citant des références internes (« M4 », « agent », « plan.md », « T4.x ») peuvent être reformulés dans les copies.
  - `livrable/executable/SatisfactionSupportIT.zip` (copie de `dist/SatisfactionSupportIT.zip`, ≈ 97 Mo ; pas le dossier décompressé).
  - `livrable/questionnaire/` : `questionnaire.md`, `collecte.md` (copies) + `05_Questionnaire.docx` généré via `md2docx.py`.
  - `livrable/00_Presentation.docx` régénéré : sommaire du dossier, 4 étapes **faites**, rapport, exécutable, questionnaire + dataset (`livrable/dataset_complet.csv` = copie identique de `data/processed/`), mode d'emploi en 5 lignes.
  - `livrable/schemas.py` : fichier inattendu → **ne pas supprimer**, le signaler à l'orchestrateur (décision utilisateur).
- Exclus : `build/`, `dist/SatisfactionSupportIT/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `data/raw/`, Excel brut, `archive/`, scratchpad.
- ✔ Depuis `livrable/code_source` : `..\..\.venv\Scripts\python -m pytest -q` vert (`test_exe` peut être `skip` faute d'exe local : le dire) ; `grep -riE "M[0-5]\b|agent|sonnet|opus|plan\.md|orchestrat"` vide dans `livrable/code_source` (hors faux positifs justifiés) ; `diff` logique : seules lignes de commentaire diffèrent entre `src/` et les copies ; zip copié de taille identique ; aucun `.xlsx` sous `livrable/` ; arborescence finale listée dans le rapport d'agent.

**T5.3 — Revue finale** *(Sonnet C, phase 3, ≠ A/B)* ☑
- Lit : `livrable/` entier (texte des .docx via python-docx), `reports/modelisation.md`, `models/meta.json`, `questionnaire/collecte.md`, `MiniProjPythonSujet2.md`, CLAUDE.md §7-8. Écrit : rien (rapport à l'orchestrateur).
- Vérifie : rapport = 4 exigences du sujet, chiffres identiques aux sources, faits de collecte non enrichis, longueur estimée (700-900 mots, 1 figure, 1 tableau), limites présentes ; `livrable/` contient exe (zip), code source testable, questionnaire + dataset (711 lignes, aucune colonne d'identité, aucun `@`), rapport, présentation à jour ; liens/références entre présentation, rapport et dossiers cohérents ; aucun nom propre hors auteurs, aucun jargon interne ; pytest relancé depuis `livrable/code_source`.
- ✔ Rapport « OK » ou corrections appliquées par A/B et revérifiées.

**Acceptation M5** : `livrable/` contient `00_Presentation.docx` (à jour), `01-03_Validation*.docx`, `04_Rapport_final.docx` (1-2 pages estimées), `executable/SatisfactionSupportIT.zip`, `code_source/` complet (app + explication + tests + build + README + requirements) avec pytest vert, `questionnaire/` (md + docx) et `dataset_complet.csv` ; revue OK. M5 passe à ☑ ; relecture et remise (et push GitHub éventuel) restent au binôme.

**Risques**
- Rapport > 2 pages (non vérifiable sans Word) → plafond 900 mots, figure ≤ 12 cm, marges 2 cm ; relecture visuelle par les étudiants.
- Chiffres divergents (point vs virgule, arrondis) → recopie depuis `modelisation.md`/`meta.json`, contrôle en revue.
- Modification involontaire de la logique en nettoyant les commentaires → diff ligne à ligne en T5.2, pytest depuis `livrable/code_source`.
- Zip lourd (≈ 97 Mo) pour la remise → le signaler ; lien GitHub/Release au choix des étudiants.
- Fichier inconnu `livrable/schemas.py` → signalé, jamais supprimé sans accord.

---
## Prochaine action immédiate
Projet terminé côté code ; reste : relecture finale par les étudiants et remise.

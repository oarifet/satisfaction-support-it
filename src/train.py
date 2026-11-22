"""Entraînement de bout en bout : comparaison, choix, évaluation unique, sauvegarde, rapport.

Ordre strict : chargement -> découpage -> comparaison en validation croisée sur le
train -> choix par la règle fixée (avant toute évaluation sur le test) -> UNE seule
évaluation du modèle retenu sur le test -> interprétation -> sauvegarde -> rapport.

Commande : .venv\\Scripts\\python src/train.py
"""
import logging
import sys
import warnings
from pathlib import Path

import pandas as pd
from sklearn.exceptions import UndefinedMetricWarning

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src import comparaison, evaluation  # noqa: E402
from src.modelisation import (  # noqa: E402
    COLONNES_EXCLUES,
    FEATURES_COMPLET,
    N_PLIS,
    RANDOM_STATE,
    TAILLE_TEST,
    charger_dataset,
    charger_xy,
    construire_modeles,
    decouper,
)

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_RAPPORTS = RACINE / "reports"
SORTIE_MD = DOSSIER_RAPPORTS / "modelisation.md"
DOSSIER_FIGURES = DOSSIER_RAPPORTS / "figures"
DOSSIER_MODELES = RACINE / "models"
TITRES = [
    "## 1. Données et cible",
    "## 2. Protocole",
    "## 3. Comparaison en validation croisée",
    "## 4. Sensibilité avec ou sans qualite_support",
    "## 5. Contrôles anti-fuite",
    "## 6. Modèle retenu et justification",
    "## 7. Résultats sur le test",
    "## 8. Interprétation",
    "## 9. Limites",
]
NOMS_JEUX = {"complet": "avec qualite_support", "sans_qualite_support": "sans qualite_support"}
TOP_COEFFICIENTS = 8


def _f(x: float, nd: int = 3) -> str:
    s = f"{x:.{nd}f}"
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def _hyper(h: dict) -> str:
    return ", ".join(f"{k} = {v}" for k, v in h.items()) if h else "aucun"


# ----------------------------------------------------------------------
# Rapport
# ----------------------------------------------------------------------
def construire_rapport(*, n: int, n_pos: int, n_train: int, n_test: int,
                       resultats: pd.DataFrame, controle: dict, choix: dict,
                       metriques_cv: dict, metriques_test: dict,
                       imp: pd.DataFrame, coef: pd.DataFrame | None) -> str:
    """Assemble le texte Markdown du rapport à partir des résultats déjà calculés."""
    n_neg = n - n_pos
    jeu = NOMS_JEUX[choix["jeu"]]
    mt, mc = metriques_test, metriques_cv
    mat = mt["matrice_confusion"]
    ecarts = comparaison.ecart_avec_sans(resultats)
    cand = ecarts[ecarts["modele"].isin(comparaison.MODELES_CANDIDATS)]
    grilles = [f"- `{nom}` : " + (", ".join(f"{k.replace('modele__', '')} ∈ {v}"
                                          for k, v in g.items()) or "aucun réglage")
               for nom, (_, g) in construire_modeles().items()]
    section_cv = comparaison.section_markdown(resultats, controle, choix)
    # La section de comparaison contient ses propres sous-titres (###) : on les répartit.
    avant, _, reste = section_cv.partition("### Sensibilité : avec ou sans qualite_support")
    sensib, _, reste = reste.partition("### Contrôle par cible permutée")
    _, _, constats = reste.partition("Constats :")

    lignes = [
        "# Modélisation prédictive — Support IT (DSI)", "",
        "> Fichier généré par `src/train.py`, ne pas modifier à la main. "
        "Commande : `.venv\\Scripts\\python src/train.py`.", "",
        TITRES[0], "",
        f"- **{n} réponses** (`data/processed/dataset_complet.csv`, anonymisé).",
        f"- Cible : `satisfaction ≥ 4` = satisfait ({n_pos}), `satisfaction ≤ 3` = non satisfait "
        f"({n_neg}) ; classes quasi équilibrées ({100 * n_pos / n:.1f} % de satisfaits).",
        f"- Variables explicatives : {', '.join('`' + f + '`' for f in FEATURES_COMPLET)} "
        "(3 catégorielles, 8 critères notés de 1 à 5 dont qualite_support, retirée du modèle retenu).",
        f"- Exclues (anti-fuite) : {', '.join('`' + c + '`' for c in sorted(COLONNES_EXCLUES))}.", "",
        TITRES[1], "",
        f"- Découpage stratifié {int(100 * (1 - TAILLE_TEST))}/{int(100 * TAILLE_TEST)} "
        f"(graine {RANDOM_STATE}), fait une seule fois avant tout prétraitement : "
        f"{n_train} lignes d'entraînement, {n_test} de test.",
        "- Prétraitement dans un `Pipeline` : one-hot sur les 3 catégorielles, standardisation "
        "des critères, ajustés uniquement sur les données d'entraînement de chaque pli.",
        f"- Comparaison par validation croisée stratifiée à {N_PLIS} plis sur l'entraînement ; "
        "réglage de chaque modèle par `GridSearchCV` dans cette même validation croisée.",
        "- Métrique de sélection : F1 macro. Grilles de réglage :", "", *grilles, "",
        "- Le test n'est évalué qu'une seule fois, sur le seul modèle retenu, après le choix.", "",
        TITRES[2], "",
        avant.split("\n", 2)[2].strip(), "",
        "![Comparaison des modèles en validation croisée](figures/m3_comparaison_cv.png)", "",
        TITRES[3], "", sensib.strip(), "",
        f"Se passer de `qualite_support` coûte de {cand['delta_f1'].min():.3f} à "
        f"{cand['delta_f1'].max():.3f} de F1 macro selon le modèle (Δ F1 = jeu complet − "
        "jeu sans qualite_support).", "",
        TITRES[4], "",
        "- `charger_xy` refuse toute colonne exclue (`satisfaction`, `reutilisation`, `cible`, "
        "`commentaire`) et toute colonne qui n'est pas une variable explicative.",
        "- Aucun ajustement hors `Pipeline` ; découpage avant tout prétraitement ; "
        "aucune fonction de comparaison ne reçoit le jeu de test.",
        "- Thèmes et tonalité des commentaires jamais utilisés comme variables.",
        f"- Cible permutée : F1 macro CV = {_f(controle['f1_macro_moy'])} ± "
        f"{_f(controle['f1_macro_std'])} (n = {controle['n']}), proche de 0.5 attendu au hasard : "
        "pas de fuite structurelle détectée par ce contrôle.", "",
        TITRES[5], "",
        f"- Modèle : **{choix['modele']}**, jeu **{jeu}**.",
        f"- Hyperparamètres : {_hyper(choix.get('hyperparametres'))}.",
        f"- Justification : {choix['justification']}",
        f"- Règle fixée avant le test : {comparaison.REGLE_CHOIX}",
        "- Raisons complémentaires : la régression logistique est la plus simple à expliquer "
        "(un coefficient par variable) et ses écarts avec les autres modèles restent dans "
        "l'ordre de l'écart-type entre plis.", "",
        TITRES[6], "",
        f"Évaluation unique sur {mt['n']} lignes de test, seuil de décision {mt['seuil']}.", "",
        "| Métrique | Test | CV (moyenne ± écart-type) |", "|---|---|---|",
        f"| F1 macro | {_f(mt['f1_macro'])} | {_f(mc['f1_macro_moy'])} ± {_f(mc['f1_macro_std'])} |",
        f"| Précision macro | {_f(mt['precision_macro'])} | "
        f"{_f(mc['precision_macro_moy'])} ± {_f(mc['precision_macro_std'])} |",
        f"| Rappel macro | {_f(mt['rappel_macro'])} | "
        f"{_f(mc['recall_macro_moy'])} ± {_f(mc['recall_macro_std'])} |",
        f"| ROC-AUC | {_f(mt['roc_auc'])} | {_f(mc['roc_auc_moy'])} ± {_f(mc['roc_auc_std'])} |",
        f"| Accuracy | {_f(mt['accuracy'])} | {_f(mc['accuracy_moy'])} ± {_f(mc['accuracy_std'])} |",
        "",
        "Par classe sur le test :", "",
        "| Classe | Précision | Rappel |", "|---|---|---|",
        *[f"| {c} | {_f(mt['precision_par_classe'][c])} | {_f(mt['rappel_par_classe'][c])} |"
          for c in ("non satisfait", "satisfait")],
        "",
        f"Matrice de confusion (lignes = réel, colonnes = prédit) : non satisfait → "
        f"{mat[0][0]} / {mat[0][1]} ; satisfait → {mat[1][0]} / {mat[1][1]}.", "",
        "![Matrice de confusion sur le test](figures/m3_matrice_confusion.png)", "",
        "![Courbe ROC sur le test](figures/m3_roc.png)", "",
        f"Écart test − CV en F1 macro : {mt['f1_macro'] - mc['f1_macro_moy']:+.3f} "
        f"(écart-type entre plis : {_f(mc['f1_macro_std'])}). Avec seulement {mt['n']} lignes de test, "
        "ce score est lui-même incertain.", "",
        TITRES[7], "",
        f"Importance par permutation (baisse de F1 macro, 20 répétitions, calculée sur le jeu "
        f"d'entraînement, n = {n_train}) :", "",
        "| Variable | Importance moyenne | Écart-type |", "|---|---|---|",
        *[f"| `{r['feature']}` | {_f(r['importance_moyenne'])} | {_f(r['ecart_type'])} |"
          for _, r in imp.iterrows()],
        "",
        "![Importance par permutation](figures/m3_importances.png)", "",
    ]
    haut = imp.head(3)
    lignes.append("- Variables dont la permutation dégrade le plus le F1 macro : "
                  + ", ".join(f"`{r['feature']}` ({_f(r['importance_moyenne'])})"
                              for _, r in haut.iterrows()) + ".")
    nulles = imp[imp["importance_moyenne"] <= imp["ecart_type"]]["feature"].tolist()
    if nulles:
        lignes.append("- Importance indistinguable de zéro (≤ écart-type) : "
                      + ", ".join(f"`{v}`" for v in nulles) + ".")
    if coef is not None:
        lignes += ["", f"Coefficients de la régression logistique (variables transformées ; critères "
                   f"standardisés ; les {TOP_COEFFICIENTS} plus grands en valeur absolue) :", "",
                   "| Variable | Coefficient | Odds ratio |", "|---|---|---|",
                   *[f"| `{r['variable']}` | {r['coefficient']:+.3f} | {r['odds_ratio']:.3f} |"
                     for _, r in coef.head(TOP_COEFFICIENTS).iterrows()], "",
                   "Un coefficient positif signifie qu'une valeur plus élevée du critère est "
                   "**associée à** une probabilité plus forte d'être satisfait, toutes choses "
                   "égales par ailleurs dans le modèle ; ce n'est pas une relation causale."]
    lignes += ["", "Lecture : ces importances décrivent le comportement du modèle sur ces "
               "répondants, pas un effet causal.", "",
               TITRES[8], "",
               f"- Petit échantillon (n = {n}) de convenance (e-mail, Teams, contact direct) : "
               "représentativité non établie, pas de généralisation au-delà des répondants.",
               "- Notes ordinales traitées comme numériques (standardisées).",
               "- Neutres (note 3) classés « non satisfait » : choix de modélisation qui "
               "pèse sur la frontière entre classes.",
               "- La validation croisée de `GridSearchCV` sert à la fois à régler et à "
               "estimer : sans validation imbriquée, les scores CV sont légèrement optimistes.",
               "- Seuil de décision fixé à 0.5, non optimisé.",
               f"- Modèle entraîné sur {n_train} lignes (80 %), non ré-entraîné sur l'ensemble.",
               "- Les écarts entre modèles sont du même ordre que l'écart-type entre plis : "
               "le classement n'est pas tranché de façon nette.",
               "- Le retrait de qualite_support coûte environ 0,09 à 0,13 de F1 macro en "
               "validation croisée (voir section sur la sensibilité) ; il est assumé pour "
               "garder un modèle explicable par les autres critères.",
               "- Commentaires libres peu variés : non utilisés comme variables.", ""]
    return "\n".join(lignes)


# ----------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------
def executer(dossier_rapports: Path = DOSSIER_RAPPORTS, dossier_modeles: Path = DOSSIER_MODELES,
             df: pd.DataFrame | None = None) -> dict:
    """Enchaîne toutes les étapes ; renvoie les résultats principaux."""
    dossier_rapports = Path(dossier_rapports)
    dossier_figures = dossier_rapports / "figures"
    df = charger_dataset() if df is None else df
    X, y = charger_xy(df, FEATURES_COMPLET)
    X_train, X_test, y_train, y_test = decouper(X, y)

    # Comparaison et choix : train uniquement.
    resultats = comparaison.comparer_jeux(X_train, y_train)
    controle = comparaison.controle_cible_permutee(X_train, y_train)
    choix = comparaison.choisir(resultats)
    ligne = resultats[(resultats["jeu"] == choix["jeu"])
                      & (resultats["modele"] == choix["modele"])].iloc[0]
    choix["hyperparametres"] = ligne["hyperparametres"]
    pipe = ligne["estimateur"]
    features = choix["features"]
    metriques_cv = {k: float(v) for k, v in ligne.items()
                    if k.endswith(("_moy", "_std"))}

    # Évaluation finale : un seul appel, sur le seul modèle retenu.
    metriques_test = evaluation.metriques_test(pipe, X_test[features], y_test)
    evaluation.figure_matrice_confusion(pipe, X_test[features], y_test,
                                        dossier_figures / evaluation.FIG_MATRICE.name)
    evaluation.figure_roc(pipe, X_test[features], y_test,
                          dossier_figures / evaluation.FIG_ROC.name)

    # Interprétation (jeu d'entraînement : le test n'est plus sollicité).
    imp = evaluation.importances(pipe, X_train[features], y_train)
    evaluation.figure_importances(imp, dossier_figures / evaluation.FIG_IMPORTANCES.name,
                                  n=len(X_train))
    coef = evaluation.coefficients(pipe)
    comparaison.figures(resultats, dossier_figures)

    meta = evaluation.construire_meta(pipe, features, choix, metriques_cv, metriques_test,
                                      len(X_train), len(X_test))
    evaluation.sauvegarder(pipe, meta, dossier_modeles)

    rapport = construire_rapport(
        n=len(df), n_pos=int(df["cible"].sum()), n_train=len(X_train), n_test=len(X_test),
        resultats=resultats, controle=controle, choix=choix, metriques_cv=metriques_cv,
        metriques_test=metriques_test, imp=imp, coef=coef)
    dossier_rapports.mkdir(parents=True, exist_ok=True)
    (dossier_rapports / SORTIE_MD.name).write_text(rapport, encoding="utf-8")
    return {"choix": choix, "metriques_test": metriques_test, "metriques_cv": metriques_cv,
            "resultats": resultats, "controle": controle, "importances": imp}


def main() -> None:
    """Point d'entrée : lance l'entraînement complet et résume le résultat."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    # La baseline (classe majoritaire) ne prédit jamais une classe : précision mal définie, attendu.
    warnings.filterwarnings("ignore", category=UndefinedMetricWarning)
    r = executer()
    mt = r["metriques_test"]
    logger.info("Modèle retenu : %s (%s)", r["choix"]["modele"], r["choix"]["jeu"])
    logger.info("Test : F1 macro %.3f, ROC-AUC %.3f, accuracy %.3f",
                mt["f1_macro"], mt["roc_auc"], mt["accuracy"])
    logger.info("Rapport : %s", SORTIE_MD)


if __name__ == "__main__":
    main()

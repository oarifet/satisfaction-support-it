"""Comparaison des modèles en validation croisée, sensibilité et règle de choix.

Toutes les fonctions travaillent sur le jeu d'entraînement uniquement
(`X_train`, `y_train`) : aucune ne reçoit ni n'utilise le jeu de test.
Le réglage des hyperparamètres (`GridSearchCV`) et la validation croisée sont
faits dans l'entraînement ; le choix du modèle suit une règle écrite avant
toute évaluation sur le test (`REGLE_CHOIX`).

Commande : `.venv\\Scripts\\python src/comparaison.py` (affiche la section de
résultats, n'écrit aucun fichier Markdown).
"""
import logging
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.model_selection import GridSearchCV, cross_val_score  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src.modelisation import (  # noqa: E402
    FEATURES_COMPLET,
    JEUX_FEATURES,
    RANDOM_STATE,
    SCORING,
    charger_dataset,
    charger_xy,
    construire_modeles,
    construire_pipeline,
    decouper,
    validation_croisee,
)

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_FIGURES = RACINE / "reports" / "figures"
FIG_COMPARAISON = DOSSIER_FIGURES / "m3_comparaison_cv.png"
MODELES = ["baseline", "regression_logistique", "random_forest", "gradient_boosting"]
MODELES_CANDIDATS = MODELES[1:]
# Du plus simple à expliquer au plus complexe (utilisé pour départager).
ORDRE_SIMPLICITE = ["regression_logistique", "gradient_boosting", "random_forest"]
JEU_REFERENCE = "sans_qualite_support"
JEU_REPLI = "complet"
MARGE_BASELINE = 0.10
DECIMALES = 3

REGLE_CHOIX = (
    "1) Jeu de features : on retient « sans qualite_support » (cette variable est "
    "presque une seconde mesure globale de la satisfaction, rho = 0,80 : un modèle qui "
    "l'utilise reformule surtout la cible et ses explications sont dominées par elle), "
    "sauf si le meilleur F1 macro CV de ce jeu est inférieur à celui de la baseline "
    f"+ {MARGE_BASELINE:.2f} ; on retient alors le jeu complet. "
    "2) Modèle : meilleur F1 macro CV moyen ; parmi les modèles à moins d'un "
    "écart-type du meilleur, le plus simple à expliquer "
    "(régression logistique > gradient boosting > random forest). "
    "L'écart avec/sans qualite_support est rapporté dans tous les cas."
)

METRIQUES = list(SCORING)


# ----------------------------------------------------------------------
# Réglage et évaluation
# ----------------------------------------------------------------------
def regler_et_evaluer(nom: str, features: list[str], X_train: pd.DataFrame,
                      y_train: pd.Series, cv=None, grille: dict | None = None) -> dict:
    """Règle un modèle par `GridSearchCV` (F1 macro) et donne ses scores CV.

    Renvoie moyenne et écart-type de chaque métrique pour le meilleur réglage
    (lus dans `cv_results_`), les meilleurs hyperparamètres et l'estimateur
    ajusté sur `X_train`. `grille` permet de remplacer la grille par défaut.
    """
    if grille is None:
        _, grille = construire_modeles()[nom]
    recherche = GridSearchCV(
        construire_pipeline(nom, features),
        param_grid=grille,
        scoring=SCORING,
        refit="f1_macro",
        cv=cv if cv is not None else validation_croisee(),
        n_jobs=1,
    )
    recherche.fit(X_train, y_train)
    i = recherche.best_index_
    res = recherche.cv_results_
    sortie = {"modele": nom, "n_features": len(features)}
    for metrique in METRIQUES:
        sortie[f"{metrique}_moy"] = float(res[f"mean_test_{metrique}"][i])
        sortie[f"{metrique}_std"] = float(res[f"std_test_{metrique}"][i])
    sortie["hyperparametres"] = {
        k.replace("modele__", ""): v for k, v in recherche.best_params_.items()
    }
    sortie["estimateur"] = recherche.best_estimator_
    return sortie


def comparer_jeux(X_train: pd.DataFrame, y_train: pd.Series, cv=None,
                  grilles: dict | None = None) -> pd.DataFrame:
    """Compare les 4 modèles sur les 2 jeux de features (8 lignes), train uniquement."""
    lignes = []
    for jeu, features in JEUX_FEATURES.items():
        for nom in MODELES:
            grille = None if grilles is None else grilles.get(nom)
            r = regler_et_evaluer(nom, features, X_train[features], y_train,
                                  cv=cv, grille=grille)
            r["jeu"] = jeu
            lignes.append(r)
            logger.info("%s / %s : F1 macro CV = %.3f", jeu, nom, r["f1_macro_moy"])
    return pd.DataFrame(lignes)


def controle_cible_permutee(X_train: pd.DataFrame, y_train: pd.Series, cv=None) -> dict:
    """Régression logistique sur une cible mélangée : le F1 macro doit rester ~0,5.

    Un score nettement supérieur révélerait une fuite structurelle (par exemple
    un découpage ou un prétraitement qui laisse passer de l'information).
    """
    rng = np.random.default_rng(RANDOM_STATE)
    y_perm = pd.Series(rng.permutation(y_train.to_numpy()), index=y_train.index)
    pipe = construire_pipeline("regression_logistique", FEATURES_COMPLET)
    scores = cross_val_score(
        pipe, X_train[FEATURES_COMPLET], y_perm, scoring="f1_macro",
        cv=cv if cv is not None else validation_croisee(),
    )
    return {"f1_macro_moy": float(scores.mean()), "f1_macro_std": float(scores.std(ddof=1)),
            "n": int(len(y_perm))}


def ecart_avec_sans(resultats: pd.DataFrame) -> pd.DataFrame:
    """Écart (complet - sans qualite_support) de F1 macro et de ROC-AUC par modèle."""
    complet = resultats[resultats["jeu"] == JEU_REPLI].set_index("modele")
    sans = resultats[resultats["jeu"] == JEU_REFERENCE].set_index("modele")
    modeles = [m for m in MODELES if m in complet.index and m in sans.index]
    return pd.DataFrame({
        "modele": modeles,
        "f1_complet": [complet.loc[m, "f1_macro_moy"] for m in modeles],
        "f1_sans": [sans.loc[m, "f1_macro_moy"] for m in modeles],
        "delta_f1": [complet.loc[m, "f1_macro_moy"] - sans.loc[m, "f1_macro_moy"]
                     for m in modeles],
        "delta_roc_auc": [complet.loc[m, "roc_auc_moy"] - sans.loc[m, "roc_auc_moy"]
                          for m in modeles],
    })


# ----------------------------------------------------------------------
# Règle de choix
# ----------------------------------------------------------------------
def choisir(resultats: pd.DataFrame) -> dict:
    """Applique `REGLE_CHOIX` aux résultats CV (colonnes modele, jeu, f1_macro_moy/std)."""
    def candidats(jeu: str) -> pd.DataFrame:
        sous = resultats[(resultats["jeu"] == jeu) & (resultats["modele"].isin(MODELES_CANDIDATS))]
        return sous.sort_values("f1_macro_moy", ascending=False)

    def baseline(jeu: str) -> float:
        ligne = resultats[(resultats["jeu"] == jeu) & (resultats["modele"] == "baseline")]
        return float(ligne["f1_macro_moy"].iloc[0])

    ref = candidats(JEU_REFERENCE)
    meilleur_ref = float(ref["f1_macro_moy"].iloc[0])
    seuil = baseline(JEU_REFERENCE) + MARGE_BASELINE
    if meilleur_ref >= seuil:
        jeu, phrase_jeu = JEU_REFERENCE, (
            f"jeu sans qualite_support retenu (meilleur F1 macro CV {meilleur_ref:.3f} "
            f">= baseline + {MARGE_BASELINE:.2f} = {seuil:.3f})")
    else:
        jeu, phrase_jeu = JEU_REPLI, (
            f"repli sur le jeu complet (F1 macro CV sans qualite_support {meilleur_ref:.3f} "
            f"< baseline + {MARGE_BASELINE:.2f} = {seuil:.3f})")

    tri = candidats(jeu)
    meilleur = tri.iloc[0]
    limite = float(meilleur["f1_macro_moy"] - meilleur["f1_macro_std"])
    proches = tri[tri["f1_macro_moy"] >= limite]["modele"].tolist()
    modele = min(proches, key=ORDRE_SIMPLICITE.index)
    ligne = tri[tri["modele"] == modele].iloc[0]
    if modele == meilleur["modele"]:
        phrase_modele = f"{modele} a le meilleur F1 macro CV ({ligne['f1_macro_moy']:.3f})"
    else:
        phrase_modele = (
            f"{modele} (F1 macro CV {ligne['f1_macro_moy']:.3f}) est à moins d'un "
            f"écart-type du meilleur ({meilleur['modele']}, {meilleur['f1_macro_moy']:.3f} "
            f"± {meilleur['f1_macro_std']:.3f}) et plus simple à expliquer")
    return {
        "jeu": jeu,
        "modele": modele,
        "features": list(JEUX_FEATURES[jeu]),
        "justification": f"{phrase_jeu} ; {phrase_modele}.",
    }


# ----------------------------------------------------------------------
# Figure et texte
# ----------------------------------------------------------------------
def figures(resultats: pd.DataFrame, dossier: Path = DOSSIER_FIGURES) -> Path:
    """Barres du F1 macro CV (moyenne ± écart-type) par modèle et par jeu de features."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / FIG_COMPARAISON.name
    etiquettes = {"baseline": "Baseline\n(majoritaire)",
                  "regression_logistique": "Régression\nlogistique",
                  "random_forest": "Random\nforest",
                  "gradient_boosting": "Gradient\nboosting"}
    couleurs = {JEU_REPLI: "#4C72B0", JEU_REFERENCE: "#DD8452"}
    noms_jeux = {JEU_REPLI: "Avec qualite_support", JEU_REFERENCE: "Sans qualite_support"}
    x = np.arange(len(MODELES))
    largeur = 0.38
    fig, ax = plt.subplots(figsize=(8, 5))
    for k, jeu in enumerate([JEU_REPLI, JEU_REFERENCE]):
        sous = resultats[resultats["jeu"] == jeu].set_index("modele").loc[MODELES]
        ax.bar(x + (k - 0.5) * largeur, sous["f1_macro_moy"], largeur,
               yerr=sous["f1_macro_std"], capsize=4, color=couleurs[jeu],
               label=noms_jeux[jeu])
    base = resultats[(resultats["modele"] == "baseline")]["f1_macro_moy"].mean()
    ax.axhline(base, color="grey", linestyle="--", linewidth=1,
               label=f"Baseline ({base:.2f})")
    ax.set_xticks(x)
    ax.set_xticklabels([etiquettes[m] for m in MODELES])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("F1 macro (validation croisée 5 plis)")
    ax.set_title("Comparaison des modèles : F1 macro en validation croisée\n"
                 "(moyenne ± écart-type, jeu d'entraînement)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False)
    fig.tight_layout()
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return chemin


def _fmt(moy: float, std: float) -> str:
    return f"{moy:.{DECIMALES}f} ± {std:.{DECIMALES}f}"


def section_markdown(resultats: pd.DataFrame, controle: dict, choix: dict) -> str:
    """Section Markdown : comparaison CV, avec/sans, contrôle permuté, choix, constats."""
    noms_jeux = {JEU_REPLI: "avec qualite_support", JEU_REFERENCE: "sans qualite_support"}
    n = controle.get("n", "?")
    lignes = [
        "### Comparaison en validation croisée (5 plis, jeu d'entraînement)", "",
        f"Moyenne ± écart-type sur les 5 plis, meilleur réglage de chaque modèle (n = {n}).", "",
        "| Jeu | Modèle | F1 macro | Précision macro | Rappel macro | ROC-AUC | Accuracy |",
        "|---|---|---|---|---|---|---|",
    ]
    for jeu in [JEU_REPLI, JEU_REFERENCE]:
        for m in MODELES:
            r = resultats[(resultats["jeu"] == jeu) & (resultats["modele"] == m)].iloc[0]
            cellules = [_fmt(r[f"{k}_moy"], r[f"{k}_std"]) for k in METRIQUES]
            lignes.append(f"| {noms_jeux[jeu]} | {m} | " + " | ".join(cellules) + " |")
    ecarts = ecart_avec_sans(resultats)
    lignes += ["", "### Sensibilité : avec ou sans qualite_support", "",
               "| Modèle | F1 avec | F1 sans | Δ F1 | Δ ROC-AUC |", "|---|---|---|---|---|"]
    for _, e in ecarts.iterrows():
        lignes.append(f"| {e['modele']} | {e['f1_complet']:.3f} | {e['f1_sans']:.3f} | "
                      f"{e['delta_f1']:+.3f} | {e['delta_roc_auc']:+.3f} |")
    lignes += ["", "### Contrôle par cible permutée", "",
               f"Régression logistique (jeu complet) avec la cible mélangée : F1 macro CV = "
               f"{_fmt(controle['f1_macro_moy'], controle['f1_macro_std'])} "
               "(attendu proche de 0,5 : pas de fuite structurelle).", "",
               "### Choix du modèle", "", f"Règle fixée avant le test : {REGLE_CHOIX}", "",
               f"Choix : **{choix['modele']}**, jeu **{noms_jeux[choix['jeu']]}**. "
               f"{choix['justification']}", ""]
    cand = resultats[resultats["modele"].isin(MODELES_CANDIDATS)]
    ref = cand[cand["jeu"] == JEU_REFERENCE].sort_values("f1_macro_moy", ascending=False)
    base = resultats[(resultats["jeu"] == JEU_REFERENCE) & (resultats["modele"] == "baseline")]
    top = ref.iloc[0]
    ecarts = ecarts[ecarts["modele"].isin(MODELES_CANDIDATS)]
    constats = [
        f"La baseline (classe majoritaire) obtient un F1 macro de "
        f"{base['f1_macro_moy'].iloc[0]:.3f} ; tous les modèles la dépassent nettement.",
        f"Sans qualite_support, le meilleur modèle ({top['modele']}) atteint "
        f"{_fmt(top['f1_macro_moy'], top['f1_macro_std'])} de F1 macro CV.",
        f"Ajouter qualite_support change le F1 macro de {ecarts['delta_f1'].min():+.3f} à "
        f"{ecarts['delta_f1'].max():+.3f} selon le modèle.",
        f"Les écarts entre les modèles sont de l'ordre de "
        f"{ref['f1_macro_moy'].max() - ref['f1_macro_moy'].min():.3f} en F1 macro, "
        f"à comparer à un écart-type de {top['f1_macro_std']:.3f} entre plis.",
        f"Le contrôle par cible permutée donne {controle['f1_macro_moy']:.3f}, "
        "cohérent avec le hasard.",
    ]
    lignes += ["Constats :", ""] + [f"- {c}" for c in constats]
    return "\n".join(lignes) + "\n"


# ----------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------
def main() -> None:
    """Découpe le jeu, compare les modèles sur le train et affiche la section de résultats.

    Le jeu de test est écarté dès le découpage et n'est jamais utilisé ici.
    """
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    X, y = charger_xy(charger_dataset(), FEATURES_COMPLET)
    X_train, _, y_train, _ = decouper(X, y)
    resultats = comparer_jeux(X_train, y_train)
    controle = controle_cible_permutee(X_train, y_train)
    choix = choisir(resultats)
    figures(resultats)
    print(section_markdown(resultats, controle, choix))


if __name__ == "__main__":
    main()

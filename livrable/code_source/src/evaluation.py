"""Évaluation finale, interprétation et sauvegarde du modèle retenu.

Toutes les fonctions reçoivent un pipeline DÉJÀ ajusté sur le jeu d'entraînement.
Le jeu de test ne sert qu'à évaluer UN SEUL modèle, une seule fois : rien ici
ne compare ni ne choisit des modèles. Aucun ajustement n'est fait dans ce module,
hormis les permutations (qui ne ré-entraînent pas le pipeline).
"""
import json
import logging
import platform
import sys
import warnings
from datetime import date
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
import sklearn  # noqa: E402
from sklearn.inspection import permutation_importance  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    accuracy_score, confusion_matrix, f1_score, precision_score,
    recall_score, roc_auc_score, roc_curve,
)

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src.modelisation import CATEGORIELLES, RANDOM_STATE  # noqa: E402

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_FIGURES = RACINE / "reports" / "figures"
DOSSIER_MODELES = RACINE / "models"
FIG_MATRICE = DOSSIER_FIGURES / "fig_matrice_confusion.png"
FIG_ROC = DOSSIER_FIGURES / "fig_roc.png"
FIG_IMPORTANCES = DOSSIER_FIGURES / "fig_importances.png"
FICHIER_MODELE = "model.joblib"
FICHIER_META = "meta.json"
SEUIL = 0.5
N_REPETITIONS = 20
CLASSES = {0: "non satisfait", 1: "satisfait"}
DEFINITION_CIBLE = "cible = 1 si satisfaction >= 4 (satisfait), 0 si satisfaction <= 3 (non satisfait)"
DPI = 150


# ----------------------------------------------------------------------
# Métriques sur le test
# ----------------------------------------------------------------------
def _probabilites(pipe, X) -> np.ndarray:
    """Probabilité de la classe 1 (satisfait)."""
    return pipe.predict_proba(X)[:, 1]


def metriques_test(pipe, X_test: pd.DataFrame, y_test: pd.Series, seuil: float = SEUIL) -> dict:
    """Métriques du pipeline sur le test (à appeler une seule fois, sur le modèle retenu)."""
    proba = _probabilites(pipe, X_test)
    pred = (proba >= seuil).astype(int)
    prec = precision_score(y_test, pred, average=None, labels=[0, 1], zero_division=0)
    rap = recall_score(y_test, pred, average=None, labels=[0, 1], zero_division=0)
    auc = roc_auc_score(y_test, proba) if len(np.unique(y_test)) == 2 else float("nan")
    return {
        "seuil": float(seuil),
        "n": int(len(y_test)),
        "f1_macro": float(f1_score(y_test, pred, average="macro", zero_division=0)),
        "precision_macro": float(precision_score(y_test, pred, average="macro", zero_division=0)),
        "rappel_macro": float(recall_score(y_test, pred, average="macro", zero_division=0)),
        "precision_par_classe": {CLASSES[i]: float(prec[i]) for i in (0, 1)},
        "rappel_par_classe": {CLASSES[i]: float(rap[i]) for i in (0, 1)},
        "roc_auc": float(auc),
        "accuracy": float(accuracy_score(y_test, pred)),
        "matrice_confusion": confusion_matrix(y_test, pred, labels=[0, 1]).tolist(),
    }


# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------
def figure_matrice_confusion(pipe, X_test, y_test, chemin: Path = FIG_MATRICE,
                             seuil: float = SEUIL) -> Path:
    """Matrice de confusion (effectifs) sur le test."""
    mat = np.array(metriques_test(pipe, X_test, y_test, seuil)["matrice_confusion"])
    etiquettes = [CLASSES[0], CLASSES[1]]
    fig, ax = plt.subplots(figsize=(5.5, 4.8))
    im = ax.imshow(mat, cmap="Blues")
    ax.set_xticks([0, 1], labels=etiquettes)
    ax.set_yticks([0, 1], labels=etiquettes)
    ax.set_xlabel("Classe prédite")
    ax.set_ylabel("Classe réelle")
    ax.set_title(f"Matrice de confusion sur le test (n = {int(mat.sum())})")
    seuil_texte = mat.max() / 2
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(mat[i, j]), ha="center", va="center", fontsize=14,
                    color="white" if mat[i, j] > seuil_texte else "black")
    fig.colorbar(im, ax=ax, label="Effectif")
    return _enregistrer(fig, chemin)


def figure_roc(pipe, X_test, y_test, chemin: Path = FIG_ROC) -> Path:
    """Courbe ROC sur le test, AUC dans la légende, diagonale du hasard."""
    proba = _probabilites(pipe, X_test)
    fpr, tpr, _ = roc_curve(y_test, proba)
    auc = roc_auc_score(y_test, proba)
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.plot(fpr, tpr, color="#1f77b4", lw=2, label=f"Modèle retenu (AUC = {auc:.3f})")
    ax.plot([0, 1], [0, 1], "--", color="gray", label="Hasard (AUC = 0,500)")
    ax.set_xlabel("Taux de faux positifs")
    ax.set_ylabel("Taux de vrais positifs (rappel)")
    ax.set_title(f"Courbe ROC sur le test (n = {len(y_test)})")
    ax.legend(loc="lower right")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    return _enregistrer(fig, chemin)


def figure_importances(imp: pd.DataFrame, chemin: Path = FIG_IMPORTANCES, n: int | None = None) -> Path:
    """Barres horizontales des importances par permutation (± écart-type)."""
    d = imp.sort_values("importance_moyenne")
    fig, ax = plt.subplots(figsize=(7, 0.45 * len(d) + 1.5))
    ax.barh(d["feature"], d["importance_moyenne"], xerr=d["ecart_type"],
            color="#2a9d8f", capsize=3, label="Baisse de F1 macro (moyenne ± écart-type)")
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("Baisse du F1 macro après permutation de la variable")
    ax.set_ylabel("Variable d'origine")
    suffixe = f" (n = {n})" if n is not None else ""
    ax.set_title(f"Importance par permutation, jeu d'entraînement{suffixe}")
    ax.xaxis.set_major_formatter(FuncFormatter(
        lambda v, _: f"{(0.0 if abs(v) < 1e-9 else v):.3f}".replace(".", ",")))
    ax.legend(loc="lower right")
    return _enregistrer(fig, chemin)


def _enregistrer(fig, chemin: Path) -> Path:
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(chemin, dpi=DPI)
    plt.close(fig)
    return chemin


# ----------------------------------------------------------------------
# Interprétation
# ----------------------------------------------------------------------
def importances(pipe, X: pd.DataFrame, y: pd.Series, n_repeats: int = N_REPETITIONS) -> pd.DataFrame:
    """Importance par permutation sur les variables d'origine (scoring F1 macro).

    Une ligne par colonne de X, triée par importance décroissante.
    """
    res = permutation_importance(
        pipe, X, y, scoring="f1_macro", n_repeats=n_repeats, random_state=RANDOM_STATE
    )
    df = pd.DataFrame({
        "feature": list(X.columns),
        "importance_moyenne": res.importances_mean,
        "ecart_type": res.importances_std,
    })
    return df.sort_values("importance_moyenne", ascending=False).reset_index(drop=True)


def coefficients(pipe) -> pd.DataFrame | None:
    """Coefficients du modèle s'il est linéaire (sur variables transformées), sinon None."""
    modele = pipe.named_steps["modele"]
    if not hasattr(modele, "coef_"):
        return None
    noms = pipe.named_steps["prep"].get_feature_names_out()
    coef = np.ravel(modele.coef_)
    df = pd.DataFrame({"variable": list(noms), "coefficient": coef})
    df["odds_ratio"] = np.exp(df["coefficient"])
    return df.reindex(df["coefficient"].abs().sort_values(ascending=False).index).reset_index(drop=True)


# ----------------------------------------------------------------------
# Métadonnées et sauvegarde
# ----------------------------------------------------------------------
def _modalites(pipe) -> dict[str, list[str]]:
    """Modalités connues de chaque catégorielle, lues dans le OneHotEncoder ajusté."""
    prep = pipe.named_steps["prep"]
    if "cat" not in prep.named_transformers_:
        return {}
    cols = list(prep.transformers_[[t[0] for t in prep.transformers_].index("cat")][2])
    enc = prep.named_transformers_["cat"]
    return {c: [str(m) for m in cats] for c, cats in zip(cols, enc.categories_)}


def _json_sur(o):
    """Convertit les types numpy pour la sérialisation JSON."""
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def construire_meta(pipe, features: list[str], choix: dict, metriques_cv: dict,
                    metriques_test: dict, n_train: int, n_test: int) -> dict:
    """Métadonnées complètes pour recharger et utiliser le modèle."""
    estimateur = pipe.named_steps["modele"]
    hyper = choix.get("hyperparametres")
    if hyper is None:
        hyper = {k: v for k, v in estimateur.get_params().items()
                 if isinstance(v, (int, float, str, bool, type(None)))}
    return {
        "features": list(features),
        "modalites": _modalites(pipe),
        "jeu_features": choix.get("jeu"),
        "modele": choix.get("modele"),
        "justification": choix.get("justification"),
        "hyperparametres": hyper,
        "seuil": float(metriques_test.get("seuil", SEUIL)),
        "classes": {str(k): v for k, v in CLASSES.items()},
        "definition_cible": DEFINITION_CIBLE,
        "metriques_cv": metriques_cv,
        "metriques_test": metriques_test,
        "n_train": int(n_train),
        "n_test": int(n_test),
        "random_state": RANDOM_STATE,
        "version_sklearn": sklearn.__version__,
        "version_python": platform.python_version(),
        "date": date.today().isoformat(),
    }


def sauvegarder(pipe, meta: dict, dossier: Path = DOSSIER_MODELES) -> tuple[Path, Path]:
    """Écrit `model.joblib` et `meta.json` (UTF-8, indenté) dans `dossier`."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    chemin_modele = dossier / FICHIER_MODELE
    chemin_meta = dossier / FICHIER_META
    joblib.dump(pipe, chemin_modele)
    chemin_meta.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2, default=_json_sur), encoding="utf-8"
    )
    return chemin_modele, chemin_meta


def charger_modele(dossier: Path = DOSSIER_MODELES):
    """Recharge (pipeline, meta) ; avertit si la version de scikit-learn diffère."""
    dossier = Path(dossier)
    pipe = joblib.load(dossier / FICHIER_MODELE)
    meta = json.loads((dossier / FICHIER_META).read_text(encoding="utf-8"))
    if meta.get("version_sklearn") != sklearn.__version__:
        msg = (f"Version de scikit-learn différente : modèle entraîné avec "
               f"{meta.get('version_sklearn')}, installée {sklearn.__version__}.")
        logger.warning(msg)
        warnings.warn(msg, UserWarning)
    return pipe, meta

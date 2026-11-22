"""Prédiction et explication d'une réponse, sans interface.

Le modèle retenu est une régression logistique. Ses valeurs SHAP linéaires
(interventionnelles) se calculent en formule fermée sur l'espace prétraité :
    phi_j = coef_j * (x_j - ref_j)
où `ref` est la moyenne des colonnes transformées sur le jeu d'entraînement.
Les colonnes one-hot sont sommées par variable d'origine ; l'unité est le
log-odds et `base + somme(contributions) = decision_function(x)` exactement.

Dépendances à l'import : bibliothèque standard, numpy, pandas, joblib et
scikit-learn. matplotlib et src.modelisation ne sont importés que dans `main`.
"""
from __future__ import annotations

import json
import logging
import sys
import warnings
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
FICHIER_REFERENCE = "reference_explication.json"
FICHIER_MODELE = "model.joblib"
FICHIER_META = "meta.json"
CRITERES_NOTES = ["prise_en_charge", "resolution", "communication", "suivi",
                  "salles_reunion", "reseau", "materiel"]
NOTE_MIN, NOTE_MAX, NOTE_DEFAUT = 1, 5, 3
CATEGORIELLES = ["profil", "frequence", "canal"]
LIBELLES = {
    "profil": "Profil",
    "frequence": "Fréquence d'utilisation",
    "canal": "Canal de contact",
    "prise_en_charge": "Prise en charge",
    "resolution": "Temps de résolution",
    "communication": "Communication",
    "suivi": "Suivi du ticket",
    "salles_reunion": "Salles de réunion",
    "reseau": "Réseau",
    "materiel": "Matériel",
}
DPI = 150


def chemin_ressource(relatif: str) -> Path:
    """Chemin d'une ressource : dossier PyInstaller (`_MEIPASS`) ou racine du dépôt."""
    return Path(getattr(sys, "_MEIPASS", RACINE)) / relatif


@dataclass(frozen=True)
class ModeleCharge:
    """Pipeline ajusté, métadonnées, référence d'explication et noms de colonnes."""
    pipe: Pipeline
    meta: dict
    reference: np.ndarray
    colonnes: list[str]


# ----------------------------------------------------------------------
# Chargement
# ----------------------------------------------------------------------
def charger(dossier: Path | None = None) -> ModeleCharge:
    """Charge modèle, métadonnées et référence depuis `dossier` (défaut : models/)."""
    dossier = Path(dossier) if dossier is not None else chemin_ressource("models")
    chemins = {nom: dossier / nom for nom in (FICHIER_MODELE, FICHIER_META, FICHIER_REFERENCE)}
    for nom, chemin in chemins.items():
        if not chemin.is_file():
            raise FileNotFoundError(
                f"Fichier introuvable : {chemin}. Le fichier « {nom} » est nécessaire ; "
                "lancez « python src/train.py » puis « python src/explication.py »."
            )
    pipe = joblib.load(chemins[FICHIER_MODELE])
    meta = json.loads(chemins[FICHIER_META].read_text(encoding="utf-8"))
    ref = json.loads(chemins[FICHIER_REFERENCE].read_text(encoding="utf-8"))
    colonnes = list(ref["colonnes"])
    attendues = [str(c) for c in pipe.named_steps["prep"].get_feature_names_out()]
    if colonnes != attendues:
        raise ValueError(
            "La référence d'explication ne correspond pas au modèle "
            "(colonnes différentes) : régénérez-la avec « python src/explication.py »."
        )
    reference = np.asarray(ref["reference"], dtype=float)
    if reference.shape != (len(colonnes),):
        raise ValueError("Référence d'explication de taille incohérente.")
    if meta.get("version_sklearn") != sklearn.__version__:
        warnings.warn(
            f"Version de scikit-learn différente : modèle entraîné avec "
            f"{meta.get('version_sklearn')}, installée {sklearn.__version__}.",
            UserWarning,
        )
    return ModeleCharge(pipe=pipe, meta=meta, reference=reference, colonnes=colonnes)


# ----------------------------------------------------------------------
# Validation de la saisie
# ----------------------------------------------------------------------
def _note_valide(nom: str, valeur) -> int:
    """Convertit une note en entier 1-5 ou lève ValueError (message FR)."""
    if isinstance(valeur, (bool, np.bool_)):
        raise ValueError(f"La note « {nom} » doit être un entier entre 1 et 5.")
    if isinstance(valeur, str):
        texte = valeur.strip()
        if not texte.lstrip("+-").isdigit():
            raise ValueError(f"La note « {nom} » doit être un entier entre 1 et 5.")
        valeur = int(texte)
    elif isinstance(valeur, (int, np.integer)):
        valeur = int(valeur)
    else:
        raise ValueError(f"La note « {nom} » doit être un entier entre 1 et 5.")
    if not NOTE_MIN <= valeur <= NOTE_MAX:
        raise ValueError(f"La note « {nom} » doit être comprise entre 1 et 5 (reçu : {valeur}).")
    return valeur


def valider_saisie(saisie: dict, meta: dict) -> dict:
    """Vérifie la saisie (clés, modalités, notes) et renvoie un dict normalisé."""
    attendues = list(meta["features"])
    manquantes = [c for c in attendues if c not in saisie]
    en_trop = [c for c in saisie if c not in attendues]
    if manquantes:
        raise ValueError(f"Variable(s) manquante(s) : {', '.join(manquantes)}.")
    if en_trop:
        raise ValueError(f"Variable(s) non reconnue(s) : {', '.join(map(str, en_trop))}.")
    resultat = {}
    for col in attendues:
        valeur = saisie[col]
        if col in meta["modalites"]:
            if valeur not in meta["modalites"][col]:
                raise ValueError(
                    f"Modalité inconnue pour « {col} » : {valeur!r}. "
                    f"Valeurs possibles : {', '.join(meta['modalites'][col])}."
                )
            resultat[col] = valeur
        else:
            resultat[col] = _note_valide(col, valeur)
    return resultat


# ----------------------------------------------------------------------
# Prédiction et explication
# ----------------------------------------------------------------------
def _ligne(modele: ModeleCharge, saisie: dict) -> pd.DataFrame:
    """DataFrame d'une ligne, colonnes dans l'ordre des features du modèle."""
    return pd.DataFrame([saisie], columns=list(modele.meta["features"]))


def predire(modele: ModeleCharge, saisie: dict) -> dict:
    """Probabilité de la classe 1 (satisfait), classe selon le seuil et libellé."""
    proba = float(modele.pipe.predict_proba(_ligne(modele, saisie))[0, 1])
    seuil = float(modele.meta["seuil"])
    classe = int(proba >= seuil)
    return {
        "probabilite": proba,
        "classe": classe,
        "libelle": modele.meta["classes"][str(classe)],
        "seuil": seuil,
    }


def _groupes(prep) -> list[tuple[str, int, int]]:
    """(variable, début, fin) des colonnes transformées, selon le ColumnTransformer."""
    groupes: list[tuple[str, int, int]] = []
    debut = 0
    for _, transfo, colonnes in prep.transformers_:
        if transfo == "drop" or transfo == "passthrough":
            continue
        if hasattr(transfo, "categories_"):
            for col, cats in zip(colonnes, transfo.categories_):
                groupes.append((col, debut, debut + len(cats)))
                debut += len(cats)
        else:
            for col in colonnes:
                groupes.append((col, debut, debut + 1))
                debut += 1
    return groupes


def expliquer(modele: ModeleCharge, saisie: dict) -> dict:
    """Contributions SHAP linéaires exactes par variable d'origine (log-odds)."""
    prep = modele.pipe.named_steps["prep"]
    clf = modele.pipe.named_steps["modele"]
    coef = np.asarray(clf.coef_, dtype=float).ravel()
    x = np.asarray(prep.transform(_ligne(modele, saisie)), dtype=float).ravel()
    phi = coef * (x - modele.reference)
    base = float(clf.intercept_[0] + coef @ modele.reference)
    lignes = []
    for variable, debut, fin in _groupes(prep):
        lignes.append({
            "variable": variable,
            "libelle": LIBELLES.get(variable, variable),
            "valeur": saisie[variable],
            "contribution": float(phi[debut:fin].sum()),
        })
    contribs = pd.DataFrame(lignes, columns=["variable", "libelle", "valeur", "contribution"])
    ordre = contribs["contribution"].abs().sort_values(ascending=False, kind="stable").index
    contribs = contribs.loc[ordre].reset_index(drop=True)
    logit = float(modele.pipe.decision_function(_ligne(modele, saisie))[0])
    return {"base": base, "logit": logit, "contributions": contribs}


def analyser(modele: ModeleCharge, saisie: dict) -> dict:
    """Valide la saisie puis renvoie saisie normalisée, prédiction et explication."""
    saisie = valider_saisie(saisie, modele.meta)
    return {
        "saisie": saisie,
        "prediction": predire(modele, saisie),
        "explication": expliquer(modele, saisie),
    }


def exemple_saisie(meta: dict) -> dict:
    """Saisie type valide : 1re modalité de chaque catégorielle, notes à 3."""
    saisie = {}
    for col in meta["features"]:
        saisie[col] = meta["modalites"][col][0] if col in meta["modalites"] else NOTE_DEFAUT
    return saisie


# ----------------------------------------------------------------------
# Référence (moyenne des colonnes transformées sur le train)
# ----------------------------------------------------------------------
def calculer_reference(pipe: Pipeline, X_train: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    """Moyenne des colonnes prétraitées de `X_train` et noms de colonnes."""
    prep = pipe.named_steps["prep"]
    matrice = np.asarray(prep.transform(X_train), dtype=float)
    return matrice.mean(axis=0), [str(c) for c in prep.get_feature_names_out()]


def _figure_globale(importance: pd.Series, n: int, chemin: Path) -> Path:
    """Barres horizontales de la moyenne des |contribution| par variable."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    serie = importance.sort_values()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh([LIBELLES.get(v, v) for v in serie.index], serie.values, color="#4c78a8")
    ax.set_xlabel("Moyenne des |contributions| (log-odds)")
    ax.set_title(f"Poids moyen de chaque variable dans la prédiction (train, n = {n})")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(chemin, dpi=DPI)
    plt.close(fig)
    return chemin


def main() -> None:
    """Calcule la référence d'explication et la figure des contributions globales."""
    from src.modelisation import charger_dataset, charger_xy, decouper

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    dossier = RACINE / "models"
    pipe = joblib.load(dossier / FICHIER_MODELE)
    meta = json.loads((dossier / FICHIER_META).read_text(encoding="utf-8"))
    X, y = charger_xy(charger_dataset(), meta["features"])
    X_train, _, _, _ = decouper(X, y)
    reference, colonnes = calculer_reference(pipe, X_train)
    chemin_ref = dossier / FICHIER_REFERENCE
    chemin_ref.write_text(
        json.dumps({"colonnes": colonnes, "reference": reference.tolist(),
                    "n_train": int(len(X_train))}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    logger.info("Référence écrite : %s", chemin_ref)

    modele = charger(dossier)
    lignes = [expliquer(modele, r.to_dict())["contributions"].set_index("variable")["contribution"]
              for _, r in X_train.iterrows()]
    importance = pd.DataFrame(lignes).abs().mean()
    figure = _figure_globale(importance, len(X_train),
                             RACINE / "reports" / "figures" / "m4_contributions_globales.png")
    logger.info("Figure écrite : %s", figure)


if __name__ == "__main__":
    main()

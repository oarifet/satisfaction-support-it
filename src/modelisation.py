"""Socle de la modélisation : données, découpage, prétraitement et modèles.

Lit uniquement data/processed/dataset_complet.csv (via `charger_dataset`).
Ce module ne lance aucun entraînement : il fournit les briques communes
(chargement X/y sans fuite, découpage stratifié, pipelines, grilles).

Règles anti-fuite : `X` ne contient que des colonnes de `FEATURES` ;
`satisfaction`, `reutilisation`, `cible` et `commentaire` sont refusées.
Aucun prétraitement n'est ajusté hors d'un `Pipeline`.
"""
import sys
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src.prepare import COLONNES_EXCLUES, CRITERES, FEATURES  # noqa: E402,F401
from src.stats_descriptives import charger_dataset  # noqa: E402,F401

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
RANDOM_STATE = 42
TAILLE_TEST = 0.2
N_PLIS = 5
CIBLE = "cible"
CATEGORIELLES = ["profil", "frequence", "canal"]
FEATURES_COMPLET = list(FEATURES)
FEATURES_SANS_QS = [f for f in FEATURES if f != "qualite_support"]
JEUX_FEATURES = {
    "complet": FEATURES_COMPLET,
    "sans_qualite_support": FEATURES_SANS_QS,
}
SCORING = ["f1_macro", "precision_macro", "recall_macro", "roc_auc", "accuracy"]


# ----------------------------------------------------------------------
# Données
# ----------------------------------------------------------------------
def charger_xy(df: pd.DataFrame, features: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    """Extrait (X, y) du jeu de données ; refuse toute colonne exclue (anti-fuite)."""
    interdites = [f for f in features if f in COLONNES_EXCLUES]
    if interdites:
        raise ValueError(f"Colonnes exclues demandées comme features : {interdites}")
    inconnues = [f for f in features if f not in FEATURES]
    if inconnues:
        raise ValueError(f"Colonnes qui ne sont pas des features : {inconnues}")
    return df[list(features)].copy(), df[CIBLE].astype(int).copy()


def decouper(X: pd.DataFrame, y: pd.Series):
    """Découpage stratifié train/test (graine fixe). À faire une seule fois."""
    return train_test_split(
        X, y, test_size=TAILLE_TEST, stratify=y, random_state=RANDOM_STATE
    )


# ----------------------------------------------------------------------
# Prétraitement et modèles
# ----------------------------------------------------------------------
def construire_preprocesseur(features: list[str]) -> ColumnTransformer:
    """One-hot sur les catégorielles présentes, standardisation sur les critères présents."""
    cat = [f for f in features if f in CATEGORIELLES]
    num = [f for f in features if f in CRITERES]
    transformeurs = []
    if cat:
        transformeurs.append((
            "cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat))
    if num:
        transformeurs.append(("num", StandardScaler(), num))
    return ColumnTransformer(transformeurs, remainder="drop", verbose_feature_names_out=False)


def construire_modeles() -> dict[str, tuple[object, dict]]:
    """Modèles candidats avec leur grille d'hyperparamètres (préfixe `modele__`)."""
    return {
        "baseline": (DummyClassifier(strategy="most_frequent"), {}),
        "regression_logistique": (
            LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
            {"modele__C": [0.01, 0.1, 1, 10]},
        ),
        "random_forest": (
            RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE, n_jobs=1),
            {"modele__max_depth": [None, 5, 10], "modele__min_samples_leaf": [1, 5]},
        ),
        "gradient_boosting": (
            GradientBoostingClassifier(random_state=RANDOM_STATE),
            {
                "modele__n_estimators": [100, 200],
                "modele__learning_rate": [0.05, 0.1],
                "modele__max_depth": [2, 3],
            },
        ),
    }


def construire_pipeline(nom: str, features: list[str]) -> Pipeline:
    """Pipeline complet (prétraitement + modèle) pour le modèle `nom`."""
    modeles = construire_modeles()
    if nom not in modeles:
        raise ValueError(f"Modèle inconnu : {nom}")
    estimateur, _ = modeles[nom]
    return Pipeline([("prep", construire_preprocesseur(features)), ("modele", estimateur)])


def validation_croisee() -> StratifiedKFold:
    """Découpeur de validation croisée stratifié, mélangé, graine fixe."""
    return StratifiedKFold(n_splits=N_PLIS, shuffle=True, random_state=RANDOM_STATE)

"""Tests de la comparaison des modèles (validation croisée, sensibilité, choix)."""
import inspect

import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import StratifiedKFold

from src import comparaison as c
from src import modelisation as m


@pytest.fixture(scope="module")
def train_reel():
    X, y = m.charger_xy(m.charger_dataset(), m.FEATURES_COMPLET)
    X_train, _, y_train, _ = m.decouper(X, y)
    return X_train, y_train


@pytest.fixture(scope="module")
def resultats_reels(train_reel):
    return c.comparer_jeux(*train_reel)


def _res(valeurs):
    """Construit un tableau de résultats : {(jeu, modele): (moy, std)}."""
    return pd.DataFrame([
        {"jeu": j, "modele": mo, "f1_macro_moy": a, "f1_macro_std": s}
        for (j, mo), (a, s) in valeurs.items()
    ])


def _base(sans, complet):
    return {
        ("sans_qualite_support", "baseline"): (0.35, 0.0),
        ("complet", "baseline"): (0.35, 0.0),
        **{("sans_qualite_support", k): v for k, v in sans.items()},
        **{("complet", k): v for k, v in complet.items()},
    }


def test_choisir_retient_sans_qs_et_meilleur_modele():
    sans = {"regression_logistique": (0.70, 0.01), "random_forest": (0.80, 0.01),
            "gradient_boosting": (0.75, 0.01)}
    complet = {k: (0.90, 0.01) for k in sans}
    choix = c.choisir(_res(_base(sans, complet)))
    assert choix["jeu"] == "sans_qualite_support"
    assert choix["modele"] == "random_forest"
    assert "qualite_support" not in choix["features"]
    assert choix["justification"]


def test_choisir_repli_sur_jeu_complet():
    sans = {"regression_logistique": (0.40, 0.02), "random_forest": (0.42, 0.02),
            "gradient_boosting": (0.41, 0.02)}
    complet = {"regression_logistique": (0.90, 0.01), "random_forest": (0.88, 0.01),
               "gradient_boosting": (0.89, 0.01)}
    choix = c.choisir(_res(_base(sans, complet)))
    assert choix["jeu"] == "complet"
    assert "qualite_support" in choix["features"]
    assert choix["modele"] == "regression_logistique"


def test_choisir_departage_au_profit_du_plus_simple():
    sans = {"regression_logistique": (0.79, 0.02), "random_forest": (0.80, 0.02),
            "gradient_boosting": (0.795, 0.02)}
    choix = c.choisir(_res(_base(sans, sans)))
    assert choix["modele"] == "regression_logistique"
    # Hors d'un écart-type : le meilleur l'emporte
    sans["regression_logistique"] = (0.70, 0.02)
    assert c.choisir(_res(_base(sans, sans)))["modele"] == "gradient_boosting"


def test_aucune_signature_ne_prend_le_test():
    for nom, fonction in inspect.getmembers(c, inspect.isfunction):
        if fonction.__module__ != c.__name__:
            continue
        for param in inspect.signature(fonction).parameters:
            assert "test" not in param.lower(), f"{nom}({param})"


def test_comparer_jeux_donnees_reelles(resultats_reels):
    assert len(resultats_reels) == 8
    assert set(resultats_reels["jeu"]) == {"complet", "sans_qualite_support"}
    assert (resultats_reels["f1_macro_std"] >= 0).all()
    assert (resultats_reels["roc_auc_std"] >= 0).all()
    base = resultats_reels[resultats_reels["modele"] == "baseline"]
    assert (base["f1_macro_moy"] <= 0.40).all()


def test_choix_sur_donnees_reelles_et_ecarts(resultats_reels):
    choix = c.choisir(resultats_reels)
    assert choix["modele"] in c.MODELES_CANDIDATS
    assert choix["jeu"] in m.JEUX_FEATURES
    ecarts = c.ecart_avec_sans(resultats_reels)
    assert len(ecarts) == 4
    assert {"delta_f1", "delta_roc_auc"} <= set(ecarts.columns)


def test_controle_cible_permutee(train_reel):
    controle = c.controle_cible_permutee(*train_reel)
    assert controle["f1_macro_moy"] <= 0.60


def test_regler_et_evaluer_petit_jeu():
    rng = np.random.default_rng(0)
    n = 80
    df = pd.DataFrame({
        "profil": rng.choice(["etudiant", "enseignant"], n),
        "frequence": rng.choice(["rare", "souvent"], n),
        "canal": rng.choice(["mail", "tel"], n),
    })
    for crit in m.CRITERES:
        df[crit] = rng.integers(1, 6, n)
    y = pd.Series((df["qualite_support"] + rng.integers(-1, 2, n) >= 3).astype(int))
    cv = StratifiedKFold(3, shuffle=True, random_state=42)
    r = c.regler_et_evaluer("regression_logistique", m.FEATURES_COMPLET, df, y, cv=cv,
                            grille={"modele__C": [0.1, 1]})
    assert 0 <= r["f1_macro_moy"] <= 1 and r["f1_macro_std"] >= 0
    assert "C" in r["hyperparametres"]
    assert hasattr(r["estimateur"], "predict")


def test_figure_et_section(resultats_reels, train_reel, tmp_path):
    chemin = c.figures(resultats_reels, tmp_path)
    assert chemin.exists() and chemin.stat().st_size > 0
    controle = c.controle_cible_permutee(*train_reel)
    texte = c.section_markdown(resultats_reels, controle, c.choisir(resultats_reels))
    assert "±" in texte and "Choix" in texte and "permutée" in texte

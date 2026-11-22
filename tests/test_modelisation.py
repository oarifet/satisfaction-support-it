"""Tests du socle de modélisation."""
import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import StratifiedKFold

from src import modelisation as m
from src.prepare import COLONNES_EXCLUES


@pytest.fixture(scope="module")
def df_reel():
    return m.charger_dataset()


@pytest.fixture()
def mini_df():
    """Petit DataFrame synthétique déterministe (60 lignes)."""
    rng = np.random.default_rng(0)
    n = 60
    df = pd.DataFrame({
        "profil": rng.choice(["etudiant", "enseignant", "admin"], n),
        "frequence": rng.choice(["rare", "souvent"], n),
        "canal": rng.choice(["mail", "tel", "portail"], n),
    })
    for c in m.CRITERES:
        df[c] = rng.integers(1, 6, n)
    df["cible"] = (df["qualite_support"] + rng.integers(-1, 2, n) >= 3).astype(int)
    df.loc[:5, "cible"] = [0, 1, 0, 1, 0, 1]
    return df


def test_charger_xy_refuse_colonnes_exclues(mini_df):
    for col in ["satisfaction", "reutilisation", "cible", "commentaire"]:
        assert col in COLONNES_EXCLUES
        with pytest.raises(ValueError):
            m.charger_xy(mini_df, m.FEATURES_COMPLET + [col])


def test_charger_xy_ok(mini_df):
    X, y = m.charger_xy(mini_df, m.FEATURES_COMPLET)
    assert list(X.columns) == m.FEATURES_COMPLET
    assert "cible" not in X.columns and len(X) == len(y)


def test_features_sans_qs():
    assert len(m.FEATURES_SANS_QS) == 10
    assert "qualite_support" not in m.FEATURES_SANS_QS
    assert set(m.JEUX_FEATURES) == {"complet", "sans_qualite_support"}


def test_split_reel(df_reel):
    X, y = m.charger_xy(df_reel, m.FEATURES_COMPLET)
    X_tr, X_te, y_tr, y_te = m.decouper(X, y)
    assert (len(X_tr), len(X_te)) == (568, 143)
    assert set(X_tr.index).isdisjoint(X_te.index)
    assert abs(y_tr.mean() * 100 - 53.2) <= 2
    assert abs(y_te.mean() * 100 - 53.2) <= 2


def test_split_reproductible(mini_df):
    X, y = m.charger_xy(mini_df, m.FEATURES_COMPLET)
    a = m.decouper(X, y)[1].index
    b = m.decouper(X, y)[1].index
    assert list(a) == list(b)


def test_pipeline_ajuste_et_predit(mini_df):
    X, y = m.charger_xy(mini_df, m.FEATURES_COMPLET)
    pipe = m.construire_pipeline("regression_logistique", m.FEATURES_COMPLET)
    assert isinstance(pipe.steps[0][1], ColumnTransformer)
    assert [n for n, _ in pipe.steps] == ["prep", "modele"]
    pipe.fit(X, y)
    assert pipe.predict(X).shape == (len(X),)
    noms = pipe.named_steps["prep"].get_feature_names_out()
    assert any(n.startswith("profil_") for n in noms) and "qualite_support" in noms


def test_modalite_inconnue_sans_erreur(mini_df):
    X, y = m.charger_xy(mini_df, m.FEATURES_SANS_QS)
    pipe = m.construire_pipeline("random_forest", m.FEATURES_SANS_QS).fit(X, y)
    x = X.iloc[[0]].copy()
    x["profil"] = "profil_jamais_vu"
    proba = pipe.predict_proba(x)[0, 1]
    assert 0 <= proba <= 1


def test_quatre_modeles_declares():
    modeles = m.construire_modeles()
    assert list(modeles) == ["baseline", "regression_logistique",
                             "random_forest", "gradient_boosting"]
    assert modeles["baseline"][1] == {}
    for nom in modeles:
        assert m.construire_pipeline(nom, m.FEATURES_COMPLET) is not None
    with pytest.raises(ValueError):
        m.construire_pipeline("inconnu", m.FEATURES_COMPLET)


def test_validation_croisee():
    cv = m.validation_croisee()
    assert isinstance(cv, StratifiedKFold)
    assert cv.n_splits == m.N_PLIS and cv.shuffle and cv.random_state == 42

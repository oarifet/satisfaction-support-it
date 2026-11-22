"""Tests de src/evaluation.py sur un petit jeu synthétique déterministe."""
import json
import warnings

import numpy as np
import pandas as pd
import pytest

from src import evaluation as ev
from src.modelisation import CRITERES, FEATURES, construire_pipeline, decouper

FEATURES_TEST = list(FEATURES)


@pytest.fixture(scope="module")
def jeu():
    rng = np.random.default_rng(42)
    n = 200
    X = pd.DataFrame({c: rng.integers(1, 6, n) for c in CRITERES})
    X["profil"] = rng.choice(["a", "b", "c"], n)
    X["frequence"] = rng.choice(["rare", "souvent"], n)
    X["canal"] = rng.choice(["mail", "tel"], n)
    X = X[FEATURES_TEST]
    y = pd.Series(((X["communication"] + X["suivi"] + rng.normal(0, 1, n)) >= 6).astype(int))
    return decouper(X, y)


@pytest.fixture(scope="module")
def pipe_ajuste(jeu):
    X_tr, _, y_tr, _ = jeu
    return construire_pipeline("regression_logistique", FEATURES_TEST).fit(X_tr, y_tr)


def test_metriques_bornees_et_matrice(jeu, pipe_ajuste):
    _, X_te, _, y_te = jeu
    m = ev.metriques_test(pipe_ajuste, X_te, y_te)
    for cle in ("f1_macro", "precision_macro", "rappel_macro", "roc_auc", "accuracy"):
        assert 0 <= m[cle] <= 1
    mat = np.array(m["matrice_confusion"])
    assert mat.shape == (2, 2)
    assert mat.sum() == len(y_te)
    assert set(m["precision_par_classe"]) == {"non satisfait", "satisfait"}


def test_aller_retour_sauvegarde(jeu, pipe_ajuste, tmp_path):
    X_tr, X_te, y_tr, y_te = jeu
    m = ev.metriques_test(pipe_ajuste, X_te, y_te)
    meta = ev.construire_meta(pipe_ajuste, FEATURES_TEST, {"jeu": "complet", "modele": "regression_logistique",
                              "justification": "test"}, {"f1_macro": 0.8}, m, len(X_tr), len(X_te))
    ev.sauvegarder(pipe_ajuste, meta, tmp_path)
    pipe2, meta2 = ev.charger_modele(tmp_path)
    ex = X_te.iloc[:1]
    assert pipe2.predict_proba(ex)[0, 1] == pytest.approx(pipe_ajuste.predict_proba(ex)[0, 1])
    brut = json.loads((tmp_path / "meta.json").read_text(encoding="utf-8"))
    for cle in ("features", "seuil", "version_sklearn", "metriques_test", "modalites"):
        assert cle in brut
    assert brut["features"] == FEATURES_TEST
    assert set(brut["modalites"]["profil"]) == {"a", "b", "c"}
    assert meta2["classes"] == {"0": "non satisfait", "1": "satisfait"}


def test_avertissement_version(jeu, pipe_ajuste, tmp_path):
    X_tr, X_te, _, y_te = jeu
    m = ev.metriques_test(pipe_ajuste, X_te, y_te)
    meta = ev.construire_meta(pipe_ajuste, FEATURES_TEST, {}, {}, m, len(X_tr), len(X_te))
    meta["version_sklearn"] = "0.0.0"
    ev.sauvegarder(pipe_ajuste, meta, tmp_path)
    with pytest.warns(UserWarning):
        ev.charger_modele(tmp_path)


def test_importances_une_ligne_par_feature(jeu, pipe_ajuste):
    X_tr, _, y_tr, _ = jeu
    imp = ev.importances(pipe_ajuste, X_tr, y_tr, n_repeats=3)
    assert sorted(imp["feature"]) == sorted(FEATURES_TEST)
    assert (imp["ecart_type"] >= 0).all()
    coef = ev.coefficients(pipe_ajuste)
    assert coef is not None and "coefficient" in coef.columns


def test_coefficients_none_si_non_lineaire(jeu):
    X_tr, _, y_tr, _ = jeu
    rf = construire_pipeline("random_forest", FEATURES_TEST).set_params(modele__n_estimators=10)
    rf.fit(X_tr, y_tr)
    assert ev.coefficients(rf) is None


def test_trois_figures(jeu, pipe_ajuste, tmp_path):
    X_tr, X_te, y_tr, y_te = jeu
    imp = ev.importances(pipe_ajuste, X_tr, y_tr, n_repeats=2)
    chemins = [
        ev.figure_matrice_confusion(pipe_ajuste, X_te, y_te, tmp_path / "fig_matrice_confusion.png"),
        ev.figure_roc(pipe_ajuste, X_te, y_te, tmp_path / "fig_roc.png"),
        ev.figure_importances(imp, tmp_path / "fig_importances.png", n=len(y_tr)),
    ]
    for c in chemins:
        assert c.exists() and c.stat().st_size > 0

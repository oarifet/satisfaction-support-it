"""Tests de l'assemblage de l'entraînement (rapport, fichiers produits, modèle rechargé)."""
import inspect
import re

import numpy as np
import pandas as pd
import pytest

from src import evaluation, train
from src import modelisation as m


@pytest.fixture(scope="module")
def sortie(tmp_path_factory):
    base = tmp_path_factory.mktemp("sortie")
    rapports, modeles = base / "reports", base / "models"
    res = train.executer(rapports, modeles)
    return rapports, modeles, res


def test_rapport_contient_titres_et_figures(sortie):
    rapports, _, _ = sortie
    texte = (rapports / "modelisation.md").read_text(encoding="utf-8")
    for titre in train.TITRES:
        assert titre in texte
    assert "figures/fig_" in texte


def test_figures_et_modele_existent(sortie):
    rapports, modeles, _ = sortie
    texte = (rapports / "modelisation.md").read_text(encoding="utf-8")
    liens = re.findall(r"\]\((figures/fig_[a-z_]+\.png)\)", texte)
    assert len(set(liens)) == 4
    for lien in liens:
        assert (rapports / lien).exists()
    assert (modeles / "model.joblib").exists()
    assert (modeles / "meta.json").exists()


def test_modele_recharge_predit_une_probabilite(sortie):
    _, modeles, _ = sortie
    pipe, meta = evaluation.charger_modele(modeles)
    ligne = {}
    for f in meta["features"]:
        ligne[f] = meta["modalites"][f][0] if f in meta["modalites"] else 3
    p = pipe.predict_proba(pd.DataFrame([ligne]))[0, 1]
    assert 0.0 <= p <= 1.0


def test_choix_conforme_a_la_regle_et_sans_fuite(sortie):
    _, _, res = sortie
    assert res["choix"]["jeu"] == "sans_qualite_support"
    assert "qualite_support" not in res["choix"]["features"]
    assert not set(res["choix"]["features"]) & set(m.COLONNES_EXCLUES)
    assert res["controle"]["f1_macro_moy"] <= 0.60


def test_test_evalue_une_seule_fois():
    source = inspect.getsource(train.executer)
    assert source.count("evaluation.metriques_test(") == 1
    assert "X_test" not in source.split("# Évaluation finale")[0].split("decouper(X, y)")[1]

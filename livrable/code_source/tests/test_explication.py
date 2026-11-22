"""Tests de src/explication.py sur le modèle et la référence livrés."""
import json
import sys

import numpy as np
import pytest

from src import explication as ex

DOSSIER = ex.RACINE / "models"
CRITERES = ex.CRITERES_NOTES


@pytest.fixture(scope="module")
def modele():
    return ex.charger(DOSSIER)


@pytest.fixture(scope="module")
def saisies(modele):
    meta = modele.meta
    rng = np.random.default_rng(0)
    liste = [ex.exemple_saisie(meta)]
    for _ in range(5):
        s = {c: rng.choice(meta["modalites"][c]) for c in meta["modalites"]}
        s = {k: str(v) for k, v in s.items()}
        s.update({c: int(rng.integers(1, 6)) for c in CRITERES})
        liste.append({c: s[c] for c in meta["features"]})
    return liste


def test_additivite_exacte(modele, saisies):
    for s in saisies:
        e = ex.expliquer(modele, s)
        ligne = ex.pd.DataFrame([s], columns=modele.meta["features"])
        logit = modele.pipe.decision_function(ligne)[0]
        assert e["base"] + e["contributions"]["contribution"].sum() == pytest.approx(logit, abs=1e-9)
        assert e["logit"] == pytest.approx(logit, abs=1e-12)


def test_predire_egal_predict_proba(modele, saisies):
    for s in saisies:
        ligne = ex.pd.DataFrame([s], columns=modele.meta["features"])
        p = modele.pipe.predict_proba(ligne)[0, 1]
        r = ex.predire(modele, s)
        assert r["probabilite"] == pytest.approx(p)
        assert r["classe"] == int(p >= modele.meta["seuil"])
        assert r["libelle"] == modele.meta["classes"][str(r["classe"])]


def test_dix_contributions_triees(modele, saisies):
    c = ex.expliquer(modele, saisies[1])["contributions"]
    assert len(c) == 10
    assert sorted(c["variable"]) == sorted(modele.meta["features"])
    assert list(c.columns) == ["variable", "libelle", "valeur", "contribution"]
    assert c["contribution"].abs().is_monotonic_decreasing


def test_contribution_critere_a_la_main(modele, saisies):
    s = saisies[2]
    prep = modele.pipe.named_steps["prep"]
    scaler = prep.named_transformers_["num"]
    clf = modele.pipe.named_steps["modele"]
    c = ex.expliquer(modele, s)["contributions"].set_index("variable")["contribution"]
    for i, crit in enumerate(scaler.feature_names_in_):
        x_std = (s[crit] - scaler.mean_[i]) / scaler.scale_[i]
        j = modele.colonnes.index(crit)
        attendu = clf.coef_[0][j] * (x_std - modele.reference[j])
        assert c[crit] == pytest.approx(attendu, abs=1e-12)


def test_valider_saisie_refus(modele):
    meta = modele.meta
    ok = ex.exemple_saisie(meta)
    assert ex.valider_saisie(ok, meta) == ok
    assert ex.valider_saisie({**ok, "reseau": "4"}, meta)["reseau"] == 4
    for mauvaise in (0, 6, 3.5, True, "7", "abc", None):
        with pytest.raises(ValueError, match="reseau"):
            ex.valider_saisie({**ok, "reseau": mauvaise}, meta)
    with pytest.raises(ValueError, match="profil"):
        ex.valider_saisie({**ok, "profil": "Inconnu"}, meta)
    manquante = {k: v for k, v in ok.items() if k != "suivi"}
    with pytest.raises(ValueError, match="suivi"):
        ex.valider_saisie(manquante, meta)
    with pytest.raises(ValueError, match="qualite_support"):
        ex.valider_saisie({**ok, "qualite_support": 3}, meta)


def test_notes_hautes_plus_satisfaisantes_que_basses(modele):
    haut = {**ex.exemple_saisie(modele.meta), **{c: 5 for c in CRITERES}}
    bas = {**ex.exemple_saisie(modele.meta), **{c: 1 for c in CRITERES}}
    assert ex.predire(modele, haut)["probabilite"] > ex.predire(modele, bas)["probabilite"]


def test_analyser(modele):
    r = ex.analyser(modele, ex.exemple_saisie(modele.meta))
    assert set(r) == {"saisie", "prediction", "explication"}
    assert 0.0 <= r["prediction"]["probabilite"] <= 1.0
    with pytest.raises(ValueError):
        ex.analyser(modele, {})


def test_charger_apres_chdir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert ex.charger().colonnes


def test_charger_fichier_manquant(tmp_path):
    with pytest.raises(FileNotFoundError, match="introuvable"):
        ex.charger(tmp_path)


def test_charger_reference_incoherente(tmp_path):
    for nom in (ex.FICHIER_MODELE, ex.FICHIER_META):
        (tmp_path / nom).write_bytes((DOSSIER / nom).read_bytes())
    ref = json.loads((DOSSIER / ex.FICHIER_REFERENCE).read_text(encoding="utf-8"))
    ref["colonnes"][0] = "autre"
    (tmp_path / ex.FICHIER_REFERENCE).write_text(json.dumps(ref), encoding="utf-8")
    with pytest.raises(ValueError):
        ex.charger(tmp_path)


def test_chemin_ressource_meipass(monkeypatch, tmp_path):
    assert ex.chemin_ressource("models") == ex.RACINE / "models"
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert ex.chemin_ressource("models") == tmp_path / "models"


def test_reference_structure(modele):
    ref = dict(zip(modele.colonnes, modele.reference))
    for crit in CRITERES:
        assert ref[crit] == pytest.approx(0.0, abs=1e-9)
    for col, modalites in modele.meta["modalites"].items():
        bloc = [v for k, v in ref.items() if k.startswith(col + "_")]
        assert len(bloc) == len(modalites)
        assert sum(bloc) == pytest.approx(1.0, abs=1e-9)

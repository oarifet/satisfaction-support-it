"""Tests de la logique de l'application (sans ouvrir de fenêtre)."""
import json
import subprocess
import sys

import pandas as pd
import pytest

from src import app, explication

RACINE = app.RACINE
META = json.loads((RACINE / "models" / "meta.json").read_text(encoding="utf-8"))
REFERENCE_PRESENTE = (RACINE / "models" / explication.FICHIER_REFERENCE).exists()

VARIABLES = META["features"]


def _contribs() -> pd.DataFrame:
    valeurs = [0.9, -0.7, 0.5, -0.3, 0.25, -0.2, 0.15, -0.1, 0.05, -0.02]
    return pd.DataFrame(
        {
            "variable": VARIABLES,
            "libelle": [f"Variable {i}" for i in range(10)],
            "valeur": ["x"] * 10,
            "contribution": valeurs,
        }
    ).sample(frac=1, random_state=0)  # ordre mélangé : la fonction doit trier


def _valeurs_ui(**modif: str) -> dict[str, str]:
    valeurs = {"profil": META["modalites"]["profil"][0], "frequence": "Rarement", "canal": "E-mail"}
    valeurs.update({c: "3" for c in explication.CRITERES_NOTES})
    valeurs.update(modif)
    return valeurs


def test_texte_resultat_contient_pourcentage_et_libelle():
    texte = app.texte_resultat({"probabilite": 0.724, "classe": 1, "libelle": "satisfait", "seuil": 0.5})
    assert "72 %" in texte and "satisfait" in texte
    texte = app.texte_resultat({"probabilite": 0.2, "classe": 0, "libelle": "non satisfait", "seuil": 0.5})
    assert "20 %" in texte and "non satisfait" in texte


def test_figure_contributions_dix_barres_et_couleurs():
    contribs = _contribs()
    fig = app.figure_contributions(contribs)
    barres = fig.axes[0].patches
    assert len(barres) == 10
    for barre in barres:
        attendu = app.COULEUR_POSITIF if barre.get_width() >= 0 else app.COULEUR_NEGATIF
        assert barre.get_facecolor()[:3] == pytest.approx(
            __import__("matplotlib.colors", fromlist=["to_rgb"]).to_rgb(attendu)
        )
    assert fig.axes[0].get_xlabel() == "Contribution (log-odds)"


def test_phrase_facteurs_cite_les_trois_plus_grandes_contributions():
    contribs = _contribs()
    phrase = app.phrase_facteurs(contribs)
    for libelle in ("Variable 0", "Variable 1", "Variable 2"):
        assert libelle in phrase
    assert "Variable 3" not in phrase


def test_lire_saisie_puis_valider_refuse_une_note_7():
    saisie = app.lire_saisie(_valeurs_ui(reseau="7"))
    with pytest.raises(ValueError):
        explication.valider_saisie(saisie, META)


def test_lire_saisie_refuse_texte_non_numerique_et_liste_vide():
    with pytest.raises(ValueError):
        app.lire_saisie(_valeurs_ui(reseau="abc"))
    with pytest.raises(ValueError):
        app.lire_saisie(_valeurs_ui(canal=""))


def test_lire_saisie_valide_est_acceptee():
    saisie = app.lire_saisie(_valeurs_ui())
    assert explication.valider_saisie(saisie, META)["materiel"] == 3


@pytest.mark.skipif(not REFERENCE_PRESENTE, reason="référence d'explication non générée")
def test_main_selftest_renvoie_zero():
    assert app.main(["--selftest"]) == 0


@pytest.mark.skipif(not REFERENCE_PRESENTE, reason="référence d'explication non générée")
def test_selftest_en_sous_processus_sans_fenetre():
    res = subprocess.run(
        [sys.executable, str(RACINE / "src" / "app.py"), "--selftest"],
        capture_output=True, text=True, timeout=120,
    )
    assert res.returncode == 0, res.stderr

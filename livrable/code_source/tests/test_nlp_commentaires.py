"""Tests de src/nlp_commentaires.py (données synthétiques + test fumée sur le CSV)."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import nlp_commentaires as nlp  # noqa: E402


def _mini() -> pd.DataFrame:
    return pd.DataFrame({
        "commentaire": ["Merci, très bon service", "Merci, très bon service",
                        "Le Wi-Fi est instable", "", None, "Suivi insuffisant des tickets"],
        "satisfaction": [5, 5, 2, 3, 4, 2],
        "cible": [1, 1, 0, 0, 1, 0],
    })


def test_normaliser():
    assert nlp.normaliser("Très BIEN, merci !") == "tres bien merci"
    assert nlp.normaliser(None) == ""


def test_themes():
    assert "reseau" in nlp.themes("Le Wi-Fi coupe souvent")
    assert "suivi" in nlp.themes("Pas assez de suivi des demandes")
    assert "salles" in nlp.themes("Les salles manquent d'écrans")
    assert nlp.themes("xyz abc") == []
    assert nlp.themes("") == []


def test_tonalite():
    assert nlp.tonalite("Très bon service, merci") == 1
    assert nlp.tonalite("Réseau instable, trop de coupures") == -1
    assert nlp.tonalite("Le support existe") == 0


def test_diversite():
    d = nlp.diversite(_mini())
    assert d["non_vides"] == 4 and d["distincts"] == 3
    assert d["part_top5"] == 100.0


def test_lien_satisfaction_et_comparaison():
    lien = nlp.lien_satisfaction(_mini())
    assert set(lien["type"]) == {"thème", "tonalité"}
    assert lien[lien["type"] == "tonalité"]["n"].sum() == 4
    cmp_ = nlp.comparaison_avec_sans(_mini())
    assert cmp_["n_avec"] == 4 and cmp_["n_sans"] == 2


def test_mots_frequents():
    mots = nlp.mots_frequents(_mini(), 3)
    assert len(mots) == 3 and "le" not in set(mots["mot"])


def test_fumee_csv_reel(tmp_path):
    from src.stats_descriptives import charger_dataset
    df = charger_dataset()
    colonnes_avant = list(df.columns)
    div = nlp.diversite(df)
    assert div["non_vides"] == 350 and div["distincts"] == 35
    assert nlp.taux_couverture(df) >= 80
    chemins = nlp.figures(df, tmp_path)
    assert all(p.exists() for p in chemins)
    section = nlp.section_markdown(df)
    assert section.startswith("## ") and "35 textes distincts sur 350" in section
    assert "figures/fig_commentaires_themes.png" in section
    for texte in df["commentaire"].dropna().unique():
        assert texte not in section
    assert list(df.columns) == colonnes_avant

import pandas as pd
import pytest

from src import analyse_profils as ap
from src.prepare import CRITERES
from src.stats_descriptives import charger_dataset


@pytest.fixture
def df_synth() -> pd.DataFrame:
    lignes = []
    freqs = ap.ORDRE_FREQUENCE
    for i in range(120):
        sat = 1 + (i * 7) % 5
        ligne = {"profil": ["A", "B", "C"][i % 3], "frequence": freqs[(i // 3) % 4],
                 "canal": ["Portail", "Mail"][i % 2], "satisfaction": sat,
                 "cible": int(sat >= 4)}
        ligne.update({c: 1 + (i + j) % 5 for j, c in enumerate(CRITERES)})
        lignes.append(ligne)
    return pd.DataFrame(lignes)


def test_groupes_somment_au_total(df_synth):
    for col in ap.COLONNES:
        assert ap.satisfaction_par_groupe(df_synth, col)["n"].sum() == len(df_synth)


def test_ordre_frequence(df_synth):
    assert list(ap.satisfaction_par_groupe(df_synth, "frequence").index) == ap.ORDRE_FREQUENCE


def test_kruskal_bornes(df_synth):
    r = ap.test_kruskal(df_synth, "profil")
    assert 0 <= r["p"] <= 1 and 0 <= r["p_bonferroni"] <= 1 and 0 <= r["epsilon2"] <= 1


def test_chi2_bornes(df_synth):
    r = ap.test_chi2(df_synth, "canal")
    assert 0 <= r["p"] <= 1 and 0 <= r["v_cramer"] <= 1
    assert isinstance(r["alerte_effectif_attendu"], bool)


def test_chi2_dependance_parfaite():
    df = pd.DataFrame({"g": ["a"] * 30 + ["b"] * 30, "cible": [1] * 30 + [0] * 30,
                       "satisfaction": [5] * 30 + [1] * 30})
    assert ap.test_chi2(df, "g")["v_cramer"] > 0.95
    assert ap.test_kruskal(df, "g")["epsilon2"] > 0.9


def test_criteres_par_groupe(df_synth):
    res = ap.criteres_par_groupe(df_synth, "profil")
    assert list(res.columns) == CRITERES and len(res) == 3


def test_section_markdown(df_synth):
    md = ap.section_markdown(df_synth)
    assert md.startswith("## ") and "figures/fig_satisfaction_par_groupe.png" in md
    assert "cause" not in md.replace("cause à effet", "")


def test_figures_synthetiques(df_synth, tmp_path):
    chemins = ap.figures(df_synth, tmp_path)
    assert len(chemins) == 2 and all(c.exists() for c in chemins)


def test_fumee_csv_reel(tmp_path):
    df = charger_dataset()
    for col in ap.COLONNES:
        assert ap.satisfaction_par_groupe(df, col)["n"].sum() == 711
        assert 0 <= ap.test_chi2(df, col)["v_cramer"] <= 1
        assert 0 <= ap.test_kruskal(df, col)["epsilon2"] <= 1
    assert all(c.exists() for c in ap.figures(df, tmp_path))

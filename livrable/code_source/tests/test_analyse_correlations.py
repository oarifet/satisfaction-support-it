import numpy as np
import pandas as pd

from src.analyse_correlations import (facteurs_associes, figures, matrice_spearman,
                                      paires_colineaires, section_markdown, vif)
from src.prepare import CRITERES, SORTIE


def _df_synth(n: int = 120) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    base = rng.integers(1, 6, n)
    d = {c: np.clip(base + rng.integers(-1, 2, n), 1, 5) for c in CRITERES}
    d["qualite_support"] = base  # copie exacte de la satisfaction
    d["satisfaction"] = base
    df = pd.DataFrame(d)
    df["cible"] = (df["satisfaction"] >= 4).astype(int)
    return df


def test_matrice_symetrique_diagonale_un():
    m = matrice_spearman(_df_synth())
    assert m.shape == (9, 9)
    assert np.allclose(m.to_numpy(), m.to_numpy().T)
    assert np.allclose(np.diag(m.to_numpy()), 1.0)


def test_colonne_copiee_rho_un_et_paire_detectee():
    df = _df_synth()
    m = matrice_spearman(df)
    assert m.loc["qualite_support", "satisfaction"] == 1.0
    p = paires_colineaires(m)
    assert ((p.variable_1 == "qualite_support") & (p.variable_2 == "satisfaction")).any()


def test_vif_superieur_a_un():
    v = vif(_df_synth())
    assert len(v) == 8 and (v >= 1 - 1e-9).all()


def test_facteurs_associes_trie_8_lignes():
    f = facteurs_associes(_df_synth())
    assert len(f) == 8
    assert f["rho"].is_monotonic_decreasing
    assert f.index[0] == "qualite_support"
    assert (f["p_bonferroni"] <= 1).all() and (f["p_bonferroni"] >= f["p_mw"]).all()
    assert (f["rang_biserial"].abs() <= 1).all()


def test_figures_et_section(tmp_path):
    df = _df_synth()
    chemins = figures(df, tmp_path)
    assert len(chemins) == 2 and all(c.exists() for c in chemins)
    s = section_markdown(df)
    assert s.startswith("## ") and "figures/fig_heatmap_spearman.png" in s
    assert "cause" not in s.lower().replace("n'implique pas une cause", "")


def test_fumee_csv_reel(tmp_path):
    df = pd.read_csv(SORTIE, encoding="utf-8-sig")
    f = facteurs_associes(df)
    assert len(f) == 8
    assert len(figures(df, tmp_path)) == 2
    assert section_markdown(df).startswith("## ")

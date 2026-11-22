import pandas as pd

from src.analyse_descriptive import (
    NOTES,
    distribution_notes,
    figures,
    indicateurs,
    section_markdown,
    tableau_satisfaction_reutilisation,
)
from src.prepare import CRITERES
from src.stats_descriptives import charger_dataset


def _df_synthetique() -> pd.DataFrame:
    n = 20
    data = {c: [(i + k) % 5 + 1 for i in range(n)] for k, c in enumerate(CRITERES)}
    df = pd.DataFrame(data)
    df["satisfaction"] = [(i * 2) % 5 + 1 for i in range(n)]
    df["reutilisation"] = [i % 4 + 1 for i in range(n)]
    df["cible"] = (df["satisfaction"] >= 4).astype(int)
    return df


def test_indicateurs_synthetique():
    ind = indicateurs(_df_synthetique())
    assert len(ind) == 9
    assert (ind["q1"] <= ind["mediane"]).all() and (ind["mediane"] <= ind["q3"]).all()
    assert (ind["pct_ge4"] == 40.0).all()  # notes 4 et 5 sur 5 valeurs équiréparties


def test_distribution_somme_100():
    dist = distribution_notes(_df_synthetique())
    assert list(dist.columns) == NOTES
    assert ((dist.sum(axis=1) - 100).abs() < 0.1).all()


def test_croise_total():
    df = _df_synthetique()
    assert tableau_satisfaction_reutilisation(df).values.sum() == len(df)


def test_reel_et_figures(tmp_path):
    df = charger_dataset()
    assert len(df) == 711
    ind = indicateurs(df)
    assert len(ind) == 9 and (ind["q1"] <= ind["mediane"]).all()
    assert ((distribution_notes(df).sum(axis=1) - 100).abs() < 0.1).all()
    assert tableau_satisfaction_reutilisation(df).values.sum() == 711
    chemins = figures(df, tmp_path)
    assert len(chemins) == 2 and all(p.exists() for p in chemins)
    md = section_markdown(df)
    assert md.startswith("## ") and "figures/fig_distribution_criteres.png" in md
    assert "exclue des features" in md

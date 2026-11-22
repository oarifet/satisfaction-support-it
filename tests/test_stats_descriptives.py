import pandas as pd

from src import prepare as p
from src import stats_descriptives as s


def mini_df() -> pd.DataFrame:
    return pd.DataFrame({
        "profil": ["A", "A", "B", "A"],
        **{c: [1, 2, 3, 4] for c in p.CRITERES},
        "commentaire": ["ok", "ok", None, "autre"],
    })


def test_repartition_effectifs_et_pourcentages():
    rep = s.repartition(mini_df(), "profil")
    assert rep.loc["A", "effectif"] == 3
    assert rep.loc["B", "effectif"] == 1
    assert rep["pourcentage"].sum() == 100.0


def test_repartition_ordre_impose():
    rep = s.repartition(mini_df(), "profil", ["B", "A", "C"])
    assert list(rep.index) == ["B", "A", "C"]
    assert rep.loc["C", "effectif"] == 0


def test_resume_criteres_huit_lignes():
    res = s.resume_criteres(mini_df())
    assert len(res) == 8
    assert res.loc["suivi", "moyenne"] == 2.5


def test_stats_commentaires():
    assert s.stats_commentaires(mini_df()) == {"non_vides": 3, "distincts": 2}

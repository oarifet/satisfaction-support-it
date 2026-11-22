import re

from src import analyse
from src.stats_descriptives import charger_dataset


def test_rapport_contient_sections_et_figures():
    df = charger_dataset()
    md = analyse.construire_rapport(df)
    assert md.count("\n## ") >= 6
    assert "Synthèse et points de prudence" in md and "## Limites" in md
    assert "figures/fig_" in md
    assert "35 textes distincts sur 350" in md


def test_images_referencees_existent(tmp_path):
    df = charger_dataset()
    analyse.generer_figures(df, analyse.DOSSIER_FIGURES)
    md = analyse.construire_rapport(df)
    liens = re.findall(r"!\[[^\]]*\]\((figures/fig_[^)]+\.png)\)", md)
    assert len(liens) >= 7
    for lien in liens:
        assert (analyse.DOSSIER_RAPPORTS / lien).exists(), lien

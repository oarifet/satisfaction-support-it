"""Assemblage du rapport d'analyse M2 (T2.5).

Charge le CSV anonymisé une fois, génère les figures des 4 modules thématiques et
écrit reports/analyse.md. Analyse associative, non causale.

Commande : .venv\\Scripts\\python src/analyse.py
"""
import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src import analyse_correlations, analyse_descriptive, analyse_profils, nlp_commentaires  # noqa: E402
from src.stats_descriptives import charger_dataset  # noqa: E402

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_RAPPORTS = RACINE / "reports"
SORTIE_MD = DOSSIER_RAPPORTS / "analyse.md"
DOSSIER_FIGURES = DOSSIER_RAPPORTS / "figures"
MODULES = [analyse_descriptive, analyse_correlations, analyse_profils, nlp_commentaires]


def _f(x: float, nd: int = 2) -> str:
    """Nombre avec virgule décimale."""
    return f"{x:.{nd}f}".replace(".", ",")


def _p(p: float) -> str:
    """p-value formatée."""
    return "< 0,001" if p < 0.001 else _f(p, 3)


# ----------------------------------------------------------------------
# Sections fixes
# ----------------------------------------------------------------------
def entete(df: pd.DataFrame) -> str:
    """Titre, bandeau de génération et rappel des données."""
    n1 = int(df["cible"].sum())
    n0 = int(len(df) - n1)
    return "\n".join([
        "# Analyse et visualisation — Support IT (DSI)",
        "",
        "> Fichier généré par `src/analyse.py`, ne pas modifier à la main. "
        "Commande : `.venv\\Scripts\\python src/analyse.py`.",
        "",
        "## Rappel des données",
        "",
        f"- **{len(df)} réponses** (`data/processed/dataset_complet.csv`, anonymisé, lu en lecture seule).",
        f"- Cible : `satisfaction ≥ 4` = satisfait ({n1}), `satisfaction ≤ 3` = non satisfait ({n0}).",
        "- Anti-fuite : `satisfaction`, `cible` et `reutilisation` ne sont utilisées ici que comme variables "
        "analysées ; aucune colonne n'est ajoutée au CSV.",
        "- Méthode : corrélations de Spearman, tests non paramétriques, tailles d'effet à côté des p-values, "
        "correction de Bonferroni ; lecture « associé à », jamais causale.",
        "",
    ])


def synthese(df: pd.DataFrame) -> str:
    """Synthèse chiffrée avec points de prudence, recalculée depuis les données."""
    mat = analyse_correlations.matrice_spearman(df)
    rho = float(mat.loc["qualite_support", "satisfaction"])
    fact = analyse_correlations.facteurs_associes(df)
    top = fact.head(3)
    top_txt = ", ".join(
        f"{analyse_correlations._lib(i)} (ρ = {_f(float(r['rho']))})" for i, r in top.iterrows())
    div = nlp_commentaires.diversite(df)
    annot = nlp_commentaires.annoter(df)
    lignes_profils = []
    toutes_ns = True
    for col in analyse_profils.COLONNES:
        k = analyse_profils.test_kruskal(df, col)
        c = analyse_profils.test_chi2(df, col)
        ns = k["p_bonferroni"] >= 0.05 and c["p_bonferroni"] >= 0.05
        toutes_ns &= ns
        lignes_profils.append(
            f"  - {analyse_profils.LIBELLES_COLONNES[col]} : Kruskal-Wallis p ajustée = {_p(k['p_bonferroni'])} "
            f"(ε² = {_f(k['epsilon2'], 3)}) ; χ² p ajustée = {_p(c['p_bonferroni'])} "
            f"(V de Cramér = {_f(c['v_cramer'], 3)}).")
    conclusion_profils = ("aucune différence significative après correction"
                          if toutes_ns else "au moins une différence significative après correction (voir détail)")
    pos = annot.loc[annot["tonalite"] == 1, "cible"]
    neg = annot.loc[annot["tonalite"] == -1, "cible"]
    ton_txt = (f"{_f(pos.mean() * 100, 1)} % de satisfaits pour la tonalité positive (n = {len(pos)}) "
               f"contre {_f(neg.mean() * 100, 1)} % pour la négative (n = {len(neg)})")
    return "\n".join([
        "## Synthèse et points de prudence",
        "",
        f"- Facteurs les plus associés à la satisfaction (ρ de Spearman) : {top_txt}.",
        f"- **Colinéarité / quasi-redondance** : `qualite_support` est très corrélée à `satisfaction` "
        f"(ρ = {_f(rho)} de Spearman) ; sa conservation comme feature sera tranchée en M3 (test avec/sans, T3.5).",
        f"- **Commentaires** : seulement {div['distincts']} textes distincts sur {div['non_vides']} commentaires "
        f"non vides ; la tonalité est quasi parfaitement liée à la satisfaction ({ton_txt}), ce qui reflète surtout la faible diversité des textes : à ne pas surinterpréter.",
        f"- **Profil, fréquence, canal** : {conclusion_profils}.",
        *lignes_profils,
        "- Ces résultats décrivent des associations, pas des causes.",
        "",
    ])


def limites() -> str:
    """Limites, formulées depuis questionnaire/collecte.md."""
    return "\n".join([
        "## Limites",
        "",
        "- **Non causal** : les résultats décrivent des associations observées dans l'échantillon.",
        "- **Variables ordinales** : notes de 1 à 5 ; priorité aux rangs (Spearman, Kruskal-Wallis), "
        "moyennes données à titre indicatif.",
        "- **Tests multiples** : correction de Bonferroni appliquée par famille de tests ; avec n = 711, "
        "l'ampleur de l'effet compte plus que la p-value.",
        "- **Petit groupe** : le canal « Sur place » (41 réponses) est de faible effectif.",
        "- **Commentaires peu variés** : environ 35 textes distincts pour 350 commentaires non vides ; "
        "analyse textuelle limitée.",
        "- **Représentativité non établie** : échantillon de convenance (e-mail, Teams, contact direct, "
        "sans tirage aléatoire), formulaire non transmis à l'ensemble des 1500 collaborateurs, "
        "taux de réponse réel non calculable (voir `questionnaire/collecte.md`).",
        "- **Cible** : les neutres (note 3) sont classés « non satisfait » (choix de modélisation).",
        "",
    ])


# ----------------------------------------------------------------------
# Assemblage
# ----------------------------------------------------------------------
def construire_rapport(df: pd.DataFrame) -> str:
    """Assemble le rapport Markdown complet."""
    parties = [entete(df)]
    parties += [m.section_markdown(df) for m in MODULES]
    parties += [synthese(df), limites()]
    return "\n".join(p.rstrip("\n") + "\n" for p in parties)


def generer_figures(df: pd.DataFrame, dossier: Path = DOSSIER_FIGURES) -> list[Path]:
    """Appelle `figures` de chaque module et renvoie tous les chemins."""
    chemins: list[Path] = []
    for m in MODULES:
        chemins += m.figures(df, dossier)
    return chemins


def main() -> None:
    df = charger_dataset()
    chemins = generer_figures(df)
    SORTIE_MD.write_text(construire_rapport(df), encoding="utf-8")
    print(f"{SORTIE_MD} écrit ; {len(chemins)} figures générées.")


if __name__ == "__main__":
    main()

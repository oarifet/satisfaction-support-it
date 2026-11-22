"""Relations entre critères et facteurs associés à la satisfaction (M2, T2.2).

Lit uniquement data/processed/dataset_complet.csv. N'écrit que 2 figures :
- reports/figures/m2_heatmap_spearman.png
- reports/figures/m2_facteurs_satisfaction.png

Analyse descriptive/associative, non causale. `satisfaction` et `cible` ne sont
utilisées ici que comme variables analysées (jamais comme features).

Commande : .venv\\Scripts\\python src/analyse_correlations.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src.prepare import CRITERES  # noqa: E402
from src.stats_descriptives import charger_dataset  # noqa: E402

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_FIGURES = RACINE / "reports" / "figures"
FIG_HEATMAP = DOSSIER_FIGURES / "m2_heatmap_spearman.png"
FIG_FACTEURS = DOSSIER_FIGURES / "m2_facteurs_satisfaction.png"
SEUIL_COLINEARITE = 0.7
SEUIL_VIF = 5.0
COULEUR = "#2b6cb0"
LIBELLES = {
    "prise_en_charge": "Prise en charge", "resolution": "Résolution",
    "communication": "Communication", "suivi": "Suivi",
    "salles_reunion": "Salles de réunion", "reseau": "Réseau",
    "materiel": "Matériel", "qualite_support": "Qualité du support",
    "satisfaction": "Satisfaction",
}


def _lib(nom: str) -> str:
    return LIBELLES.get(nom, nom)


def fmt_p(p: float) -> str:
    """Formate une p-value (`< 0,001` si très petite)."""
    if p < 0.001:
        return "< 0,001"
    return f"{p:.3f}".replace(".", ",")


def fmt(x: float, nd: int = 2) -> str:
    """Formate un nombre avec virgule décimale."""
    return f"{x:.{nd}f}".replace(".", ",")


# ----------------------------------------------------------------------
# Calculs
# ----------------------------------------------------------------------
def matrice_spearman(df: pd.DataFrame) -> pd.DataFrame:
    """Matrice 9 x 9 des ρ de Spearman (8 critères + satisfaction)."""
    cols = list(CRITERES) + ["satisfaction"]
    return df[cols].corr(method="spearman")


def paires_colineaires(mat: pd.DataFrame, seuil: float = SEUIL_COLINEARITE) -> pd.DataFrame:
    """Paires de variables distinctes avec |ρ| >= seuil, triées par |ρ| décroissant."""
    lignes = []
    noms = list(mat.columns)
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            rho = float(mat.loc[a, b])
            if abs(rho) >= seuil:
                lignes.append({"variable_1": a, "variable_2": b, "rho": rho})
    res = pd.DataFrame(lignes, columns=["variable_1", "variable_2", "rho"])
    if res.empty:
        return res
    return res.reindex(res["rho"].abs().sort_values(ascending=False).index).reset_index(drop=True)


def vif(df: pd.DataFrame, criteres: list[str] = CRITERES) -> pd.Series:
    """VIF de chaque critère : diagonale de l'inverse de la matrice de corrélation (Pearson)."""
    corr = np.corrcoef(df[criteres].to_numpy(dtype=float), rowvar=False)
    inverse = np.linalg.pinv(corr)
    return pd.Series(np.diag(inverse), index=list(criteres), name="vif")


def facteurs_associes(df: pd.DataFrame, criteres: list[str] = CRITERES) -> pd.DataFrame:
    """Association de chaque critère avec la satisfaction, triée par ρ décroissant.

    Colonnes : rho, p_rho, moy_satisfaits, moy_non_satisfaits, U, p_mw,
    rang_biserial (> 0 : notes plus élevées chez les satisfaits), p_bonferroni (x nb de critères).
    """
    sat = df["cible"] == 1
    k = len(criteres)
    lignes = []
    for c in criteres:
        rho, p_rho = stats.spearmanr(df[c], df["satisfaction"])
        x, y = df.loc[sat, c], df.loc[~sat, c]
        u, p_mw = stats.mannwhitneyu(x, y, alternative="two-sided")
        r_rb = 2 * u / (len(x) * len(y)) - 1
        lignes.append({
            "critere": c, "rho": rho, "p_rho": p_rho,
            "moy_satisfaits": x.mean(), "moy_non_satisfaits": y.mean(),
            "U": u, "p_mw": p_mw, "rang_biserial": r_rb,
            "p_bonferroni": min(1.0, p_mw * k),
        })
    res = pd.DataFrame(lignes).set_index("critere")
    return res.sort_values("rho", ascending=False)


# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------
def _fig_heatmap(df: pd.DataFrame, chemin: Path) -> None:
    mat = matrice_spearman(df)
    noms = [_lib(c) for c in mat.columns]
    fig, ax = plt.subplots(figsize=(9, 7.5))
    im = ax.imshow(mat.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(noms)), labels=noms, rotation=45, ha="right")
    ax.set_yticks(range(len(noms)), labels=noms)
    for i in range(len(noms)):
        for j in range(len(noms)):
            v = mat.iloc[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9,
                    color="white" if abs(v) > 0.6 else "black")
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("Corrélation de Spearman (ρ)")
    ax.set_title(f"Corrélations de Spearman entre les critères et la satisfaction (n = {len(df)})")
    fig.tight_layout()
    fig.savefig(chemin, dpi=150)
    plt.close(fig)


def _fig_facteurs(df: pd.DataFrame, chemin: Path) -> None:
    res = facteurs_associes(df).iloc[::-1]  # plus fort en haut
    fig, ax = plt.subplots(figsize=(9, 5.5))
    barres = ax.barh([_lib(c) for c in res.index], res["rho"], color=COULEUR,
                     label="ρ de Spearman avec la satisfaction")
    for b, v in zip(barres, res["rho"]):
        ax.text(v + 0.01, b.get_y() + b.get_height() / 2, fmt(v), va="center", fontsize=9)
    ax.set_xlim(0, min(1.0, float(res["rho"].max()) + 0.12))
    ax.set_xlabel("Corrélation de Spearman (ρ) avec la satisfaction")
    ax.set_ylabel("Critère")
    ax.set_title(f"Critères associés à la satisfaction (n = {len(df)})")
    ax.legend(loc="lower right")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(chemin, dpi=150)
    plt.close(fig)


def figures(df: pd.DataFrame, dossier: Path = DOSSIER_FIGURES) -> list[Path]:
    """Produit les 2 figures de T2.2 dans `dossier` et renvoie leurs chemins."""
    dossier.mkdir(parents=True, exist_ok=True)
    f1 = dossier / FIG_HEATMAP.name
    f2 = dossier / FIG_FACTEURS.name
    _fig_heatmap(df, f1)
    _fig_facteurs(df, f2)
    return [f1, f2]


# ----------------------------------------------------------------------
# Section Markdown
# ----------------------------------------------------------------------
def _tableau_md(entetes: list[str], lignes: list[list[str]]) -> str:
    out = ["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"]
    out += ["| " + " | ".join(l) + " |" for l in lignes]
    return "\n".join(out)


def section_markdown(df: pd.DataFrame) -> str:
    """Section Markdown « Relations entre critères et facteurs associés »."""
    mat = matrice_spearman(df)
    fac = facteurs_associes(df)
    vifs = vif(df).sort_values(ascending=False)
    paires = paires_colineaires(mat)
    n = len(df)

    t_fac = _tableau_md(
        ["Critère", "ρ (Spearman)", "p (ρ)", "Moy. satisfaits", "Moy. non satisfaits",
         "Rang-bisérial", "p Mann-Whitney", "p Bonferroni (×8)"],
        [[_lib(c), fmt(r.rho), fmt_p(r.p_rho), fmt(r.moy_satisfaits), fmt(r.moy_non_satisfaits),
          fmt(r.rang_biserial), fmt_p(r.p_mw), fmt_p(r.p_bonferroni)] for c, r in fac.iterrows()])
    t_vif = _tableau_md(["Critère", "VIF"], [[_lib(c), fmt(v)] for c, v in vifs.items()])
    if paires.empty:
        t_pairs = f"Aucune paire avec |ρ| ≥ {fmt(SEUIL_COLINEARITE, 1)}."
    else:
        t_pairs = _tableau_md(["Variable 1", "Variable 2", "ρ"],
                              [[_lib(r.variable_1), _lib(r.variable_2), fmt(r.rho)]
                               for r in paires.itertuples()])

    meilleur = fac.index[0]
    pires = fac.index[-1]
    qs = "qualite_support"
    rho_qs = float(mat.loc[qs, "satisfaction"])
    entre_criteres = paires[(paires.variable_2 != "satisfaction") & (paires.variable_1 != "satisfaction")]
    vif_max = vifs.index[0]
    nb_sig = int((fac["p_bonferroni"] < 0.05).sum())

    constats = [
        f"**Facteur le plus associé** : {_lib(meilleur)} (ρ = {fmt(fac.loc[meilleur, 'rho'])}, "
        f"rang-bisérial = {fmt(fac.loc[meilleur, 'rang_biserial'])}) ; le moins associé : "
        f"{_lib(pires)} (ρ = {fmt(fac.loc[pires, 'rho'])}).",
        f"**{_lib(qs)} ↔ satisfaction** : ρ = {fmt(rho_qs)} (annoncé ≈ 0,82 en M0). "
        "Une association forte n'implique pas une cause ; cette variable est candidate à une "
        "redondance avec la cible.",
        f"**Colinéarité entre critères** : {len(entre_criteres)} paire(s) avec |ρ| ≥ "
        f"{fmt(SEUIL_COLINEARITE, 1)} ; VIF maximal = {fmt(vifs.iloc[0])} ({_lib(vif_max)}) "
        f"(seuil indicatif {fmt(SEUIL_VIF, 0)}).",
        f"**Tests multiples** : {nb_sig} critère(s) sur {len(fac)} restent significatifs après "
        f"correction de Bonferroni (n = {n} : l'ampleur de l'effet compte plus que p).",
        f"**Renvoi M3** : tester explicitement les modèles avec et sans `{qs}` (tâche T3.5) ; "
        "les associations ci-dessus sont descriptives et non causales.",
    ]
    return "\n".join([
        "## Relations entre critères et facteurs associés à la satisfaction",
        "",
        f"Corrélations de Spearman (variables ordinales 1-5), n = {n}. "
        "`satisfaction` est ici une variable analysée, jamais une variable explicative.",
        "",
        "### Facteurs associés à la satisfaction",
        "",
        t_fac,
        "",
        "Rang-bisérial : comparaison des critères entre satisfaits (≥ 4) et non satisfaits ; "
        "> 0 signifie des notes plus élevées chez les satisfaits.",
        "",
        "![Facteurs associés à la satisfaction](figures/m2_facteurs_satisfaction.png)",
        "",
        "### Corrélations entre critères et colinéarité",
        "",
        "![Heatmap de Spearman](figures/m2_heatmap_spearman.png)",
        "",
        f"Paires avec |ρ| ≥ {fmt(SEUIL_COLINEARITE, 1)} :",
        "",
        t_pairs,
        "",
        "Facteur d'inflation de la variance (VIF) des 8 critères :",
        "",
        t_vif,
        "",
        "### Constats",
        "",
        *[f"- {c}" for c in constats],
        "",
    ])


def main() -> None:
    """Charge le CSV, produit les figures et affiche la section Markdown."""
    df = charger_dataset()
    figures(df)
    print(section_markdown(df))


if __name__ == "__main__":
    main()

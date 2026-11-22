"""Comparaison de la satisfaction selon le profil, la fréquence et le canal (M2, T2.3).

Lit uniquement data/processed/dataset_complet.csv. N'écrit que des figures
(reports/figures/m2_satisfaction_par_groupe.png, m2_criteres_par_profil.png) ;
aucune colonne n'est ajoutée au CSV. Les associations sont descriptives (non causales).

Commande : .venv\\Scripts\\python src/analyse_profils.py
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

from src.analyse_correlations import LIBELLES as LIBELLES_CRITERES  # noqa: E402
from src.prepare import CRITERES  # noqa: E402
from src.stats_descriptives import ORDRE_FREQUENCE, charger_dataset  # noqa: E402

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_FIGURES = RACINE / "reports" / "figures"
FIG_GROUPES = DOSSIER_FIGURES / "m2_satisfaction_par_groupe.png"
FIG_CRITERES_PROFIL = DOSSIER_FIGURES / "m2_criteres_par_profil.png"

COLONNES = ["profil", "frequence", "canal"]
LIBELLES_COLONNES = {"profil": "Profil", "frequence": "Fréquence de recours", "canal": "Canal utilisé"}
ORDRES = {"frequence": ORDRE_FREQUENCE}
NB_TESTS = 3                # correction de Bonferroni : une famille = 3 variables
SEUIL_PETIT_GROUPE = 50     # en dessous : groupe signalé comme petit
COULEUR = "#2b6cb0"
COULEUR_REF = "#c05621"


# ----------------------------------------------------------------------
# Statistiques
# ----------------------------------------------------------------------
def _ordre(df: pd.DataFrame, col: str) -> list:
    """Ordre logique des modalités (fréquence) ou effectif décroissant."""
    if col in ORDRES:
        return [m for m in ORDRES[col] if m in set(df[col])]
    return list(df[col].value_counts().index)


def satisfaction_par_groupe(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Effectif, satisfaction moyenne/médiane et % de satisfaits par modalité de `col`."""
    res = df.groupby(col).agg(
        n=("satisfaction", "size"),
        satisfaction_moyenne=("satisfaction", "mean"),
        satisfaction_mediane=("satisfaction", "median"),
        pct_satisfaits=("cible", lambda s: s.mean() * 100),
    )
    res = res.reindex(_ordre(df, col))
    res["n"] = res["n"].astype(int)
    res[["satisfaction_moyenne", "pct_satisfaits"]] = res[["satisfaction_moyenne", "pct_satisfaits"]].round(2)
    res.index.name = col
    return res


def test_kruskal(df: pd.DataFrame, col: str) -> dict:
    """Kruskal-Wallis de `satisfaction` selon `col` : H, ddl, p, p Bonferroni, ε²."""
    groupes = [g["satisfaction"].to_numpy() for _, g in df.groupby(col)]
    k, n = len(groupes), len(df)
    h, p = stats.kruskal(*groupes)
    eps2 = (h - k + 1) / (n - k) if n > k else 0.0
    return {"variable": col, "H": float(h), "ddl": k - 1, "p": float(p),
            "p_bonferroni": min(1.0, float(p) * NB_TESTS),
            "epsilon2": float(min(1.0, max(0.0, eps2)))}


def test_chi2(df: pd.DataFrame, col: str) -> dict:
    """χ² d'indépendance `cible` × `col` : χ², ddl, p, p Bonferroni, V de Cramér, alerte effectifs."""
    tab = pd.crosstab(df[col], df["cible"])
    chi2, p, ddl, attendus = stats.chi2_contingency(tab)
    n = int(tab.to_numpy().sum())
    dim = min(tab.shape[0] - 1, tab.shape[1] - 1)
    v = float(np.sqrt(chi2 / (n * dim))) if dim > 0 and n > 0 else 0.0
    nb_faibles = int((attendus < 5).sum())
    return {"variable": col, "chi2": float(chi2), "ddl": int(ddl), "p": float(p),
            "p_bonferroni": min(1.0, float(p) * NB_TESTS),
            "v_cramer": float(min(1.0, v)),
            "alerte_effectif_attendu": nb_faibles > 0, "cellules_attendu_inf_5": nb_faibles}


def criteres_par_groupe(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Moyenne des 8 critères pour chaque modalité de `col`."""
    res = df.groupby(col)[CRITERES].mean().reindex(_ordre(df, col)).round(2)
    res.index.name = col
    return res


# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------
def figures(df: pd.DataFrame, dossier: Path = DOSSIER_FIGURES) -> list[Path]:
    """Produit les 2 figures de T2.3 et renvoie leurs chemins."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    n = len(df)
    global_pct = df["cible"].mean() * 100

    # Figure 1 : % de satisfaits par modalité
    fig, axes = plt.subplots(3, 1, figsize=(9, 10))
    for ax, col in zip(axes, COLONNES):
        res = satisfaction_par_groupe(df, col).iloc[::-1]
        barres = ax.barh(res.index.astype(str), res["pct_satisfaits"], color=COULEUR,
                         label="% de satisfaits (note ≥ 4)")
        for barre, (_, l) in zip(barres, res.iterrows()):
            # colonne d'étiquettes fixe, à droite de toutes les barres et de la ligne de référence
            ax.text(72, barre.get_y() + barre.get_height() / 2,
                    f"{l['pct_satisfaits']:.1f} % (n = {int(l['n'])})".replace(".", ","),
                    va="center", fontsize=9)
        ax.axvline(global_pct, color=COULEUR_REF, linestyle="--",
                   label=f"Ensemble : {global_pct:.1f} %".replace(".", ","))
        ax.set_xlim(0, 115)
        ax.set_xticks(range(0, 101, 20))
        ax.set_title(f"Satisfaits selon : {LIBELLES_COLONNES[col].lower()}")
        ax.set_xlabel("Part de répondants satisfaits (%)")
        ax.set_ylabel(LIBELLES_COLONNES[col])
    handles, labels = axes[0].get_legend_handles_labels()
    fig.suptitle(f"Part de satisfaits par groupe (n = {n})", fontsize=13)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.legend(handles, labels, loc="lower center", ncol=2, fontsize=9)
    chemin1 = dossier / FIG_GROUPES.name
    fig.savefig(chemin1, dpi=150)
    plt.close(fig)

    # Figure 2 : heatmap des critères par profil
    moy = criteres_par_groupe(df, "profil")
    effectifs = df["profil"].value_counts()
    fig, ax = plt.subplots(figsize=(11, 5.5))
    im = ax.imshow(moy.to_numpy(), cmap="YlGnBu", aspect="auto")
    ax.set_xticks(range(len(CRITERES)), labels=[LIBELLES_CRITERES.get(c, c) for c in CRITERES], rotation=30, ha="right")
    ax.set_yticks(range(len(moy)), labels=[f"{p} (n = {effectifs[p]})" for p in moy.index])
    seuil = (moy.to_numpy().min() + moy.to_numpy().max()) / 2
    for i in range(moy.shape[0]):
        for j in range(moy.shape[1]):
            v = moy.iat[i, j]
            ax.text(j, i, _f(v), ha="center", va="center", fontsize=9,
                    color="white" if v > seuil else "black")
    barre = fig.colorbar(im, ax=ax)
    barre.set_label("Note moyenne (1 à 5)")
    ax.set_title(f"Note moyenne des critères selon le profil (n = {n})")
    ax.set_xlabel("Critère évalué")
    ax.set_ylabel("Profil")
    fig.tight_layout()
    chemin2 = dossier / FIG_CRITERES_PROFIL.name
    fig.savefig(chemin2, dpi=150)
    plt.close(fig)
    return [chemin1, chemin2]


# ----------------------------------------------------------------------
# Markdown
# ----------------------------------------------------------------------
def _fp(p: float) -> str:
    """Formate une p-value (virgule décimale)."""
    return "< 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")


def _f(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def _qual_effet(valeur: float) -> str:
    """Étiquette indicative de la taille d'effet (seuils usuels pour V et ε²)."""
    return "négligeable" if valeur < 0.1 else "faible" if valeur < 0.3 else "modéré" if valeur < 0.5 else "fort"


def section_markdown(df: pd.DataFrame) -> str:
    """Section Markdown « Comparaison selon profil, fréquence et canal »."""
    n = len(df)
    out = ["## Comparaison selon le profil, la fréquence et le canal", "",
           f"Échantillon : {n} réponses. Tests non paramétriques ; p-values corrigées par Bonferroni "
           f"(×{NB_TESTS}, une famille par type de test). Les tailles d'effet (ε², V de Cramér) "
           "sont données à côté de p.", ""]
    kru, chi = [], []
    for col in COLONNES:
        out += [f"### {LIBELLES_COLONNES[col]}", "",
                "| Modalité | n | Satisfaction moyenne | Médiane | % satisfaits |", "|---|---:|---:|---:|---:|"]
        for mod, l in satisfaction_par_groupe(df, col).iterrows():
            out.append(f"| {mod} | {int(l['n'])} | {_f(l['satisfaction_moyenne'])} | "
                       f"{_f(l['satisfaction_mediane'], 1)} | {_f(l['pct_satisfaits'], 1)} |")
        out.append("")
        kru.append(test_kruskal(df, col))
        chi.append(test_chi2(df, col))

    out += ["### Tests", "",
            "| Variable | Kruskal-Wallis H (ddl) | p | p corrigée | ε² | χ² (ddl) | p | p corrigée | V de Cramér |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, c in zip(kru, chi):
        out.append(f"| {LIBELLES_COLONNES[k['variable']]} | {_f(k['H'])} ({k['ddl']}) | {_fp(k['p'])} | "
                   f"{_fp(k['p_bonferroni'])} | {_f(k['epsilon2'], 3)} | {_f(c['chi2'])} ({c['ddl']}) | "
                   f"{_fp(c['p'])} | {_fp(c['p_bonferroni'])} | {_f(c['v_cramer'], 3)} |")
    alertes = [LIBELLES_COLONNES[c["variable"]] for c in chi if c["alerte_effectif_attendu"]]
    out += ["", "_Kruskal-Wallis : `satisfaction` (1-5) selon la variable ; χ² : `cible` (satisfait ou non) "
            "selon la variable._", ""]
    if alertes:
        out += [f"_Alerte : effectif attendu < 5 dans au moins une cellule du χ² pour : {', '.join(alertes)}._", ""]

    out += ["![Part de satisfaits par groupe](figures/m2_satisfaction_par_groupe.png)", "",
            "### Critères moyens par profil", "",
            "| Profil | " + " | ".join(f"`{c}`" for c in CRITERES) + " |",
            "|---|" + "---:|" * len(CRITERES)]
    for mod, l in criteres_par_groupe(df, "profil").iterrows():
        out.append(f"| {mod} | " + " | ".join(_f(v) for v in l) + " |")
    out += ["", "![Critères moyens par profil](figures/m2_criteres_par_profil.png)", "", "### Constats", ""]

    for col, k, c in zip(COLONNES, kru, chi):
        sg = satisfaction_par_groupe(df, col)
        haut, bas = sg["pct_satisfaits"].idxmax(), sg["pct_satisfaits"].idxmin()
        verdict = "est associée à" if k["p_bonferroni"] < 0.05 else "n'est pas nettement associée à"
        out.append(f"- **{LIBELLES_COLONNES[col]}** : écart de % de satisfaits entre « {haut} » "
                   f"({_f(sg.loc[haut, 'pct_satisfaits'], 1)} %) et « {bas} » "
                   f"({_f(sg.loc[bas, 'pct_satisfaits'], 1)} %) ; la satisfaction {verdict} la variable "
                   f"(H = {_f(k['H'])}, p corrigée {_fp(k['p_bonferroni'])}, ε² = {_f(k['epsilon2'], 3)}, "
                   f"effet {_qual_effet(k['epsilon2'])} ; V de Cramér = {_f(c['v_cramer'], 3)}).")
    petits = [(c, m, int(v)) for c in COLONNES for m, v in df[c].value_counts().items()
              if v < SEUIL_PETIT_GROUPE]
    if petits:
        out.append("- **Limite** : petits groupes (n < " + str(SEUIL_PETIT_GROUPE) + ") à interpréter avec prudence : "
                   + ", ".join(f"« {m} » ({v})" for _, m, v in petits) + ".")
    out.append("- Ces comparaisons sont descriptives : un écart entre groupes est une association, "
               "non une relation de cause à effet.")
    return "\n".join(out) + "\n"


def main() -> None:
    df = charger_dataset()
    figures(df)
    print(section_markdown(df))


if __name__ == "__main__":
    main()

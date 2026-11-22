"""Statistiques descriptives du premier ensemble de réponses (M1).

Lit uniquement data/processed/dataset_complet.csv et génère :
- reports/stats_descriptives.md
- reports/figures/m1_profil_frequence_canal.png
- reports/figures/m1_satisfaction.png

Commande : .venv\\Scripts\\python src/stats_descriptives.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src.prepare import CRITERES, SORTIE  # noqa: E402

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DATASET = SORTIE
RAPPORT = RACINE / "reports" / "stats_descriptives.md"
DOSSIER_FIGURES = RACINE / "reports" / "figures"
FIG_VARIABLES = DOSSIER_FIGURES / "m1_profil_frequence_canal.png"
FIG_SATISFACTION = DOSSIER_FIGURES / "m1_satisfaction.png"

ORDRE_FREQUENCE = ["Rarement", "Environ une fois par mois",
                   "Environ une fois par semaine", "Plusieurs fois par semaine"]
LIBELLES_SATISFACTION = {1: "1 - Très insatisfait", 2: "2 - Insatisfait", 3: "3 - Neutre",
                         4: "4 - Satisfait", 5: "5 - Très satisfait"}
LIBELLES_CIBLE = {0: "0 - Non satisfait (satisfaction ≤ 3)", 1: "1 - Satisfait (satisfaction ≥ 4)"}
COULEUR = "#2b6cb0"
MARQUEUR = "**À COMPLÉTER PAR LE BINÔME**"


def charger_dataset(chemin: Path = DATASET) -> pd.DataFrame:
    """Lit le CSV anonymisé produit par src/prepare.py."""
    return pd.read_csv(chemin, encoding="utf-8-sig")


def repartition(df: pd.DataFrame, col: str, ordre: list | None = None) -> pd.DataFrame:
    """Effectifs et pourcentages d'une colonne, dans l'ordre donné ou par effectif décroissant."""
    effectifs = df[col].value_counts()
    if ordre is not None:
        effectifs = effectifs.reindex(ordre, fill_value=0)
    total = int(effectifs.sum())
    res = pd.DataFrame({"effectif": effectifs.astype(int)})
    res["pourcentage"] = (res["effectif"] / total * 100).round(1) if total else 0.0
    res.index.name = col
    return res


def resume_criteres(df: pd.DataFrame, criteres: list[str] = CRITERES) -> pd.DataFrame:
    """Moyenne, médiane et écart-type de chaque critère noté (une ligne par critère)."""
    res = pd.DataFrame({
        "moyenne": df[criteres].mean().round(2),
        "mediane": df[criteres].median(),
        "ecart_type": df[criteres].std().round(2),
    })
    res.index.name = "critere"
    return res


def stats_commentaires(df: pd.DataFrame) -> dict[str, int]:
    """Nombre de commentaires non vides et de commentaires distincts (comptes seulement)."""
    textes = df["commentaire"].dropna().astype(str).str.strip()
    textes = textes[textes != ""]
    return {"non_vides": int(len(textes)), "distincts": int(textes.nunique())}


def figures(df: pd.DataFrame) -> None:
    """Produit les 2 figures du milestone M1."""
    DOSSIER_FIGURES.mkdir(parents=True, exist_ok=True)
    total = len(df)

    # Figure 1 : profil / fréquence / canal
    fig, axes = plt.subplots(3, 1, figsize=(9, 9))
    specs = [("profil", "Profil des répondants", None),
             ("frequence", "Fréquence de recours au support IT", ORDRE_FREQUENCE),
             ("canal", "Canal le plus utilisé pour contacter le support", None)]
    for ax, (col, titre, ordre) in zip(axes, specs):
        rep = repartition(df, col, ordre)
        rep = rep.iloc[::-1]  # le premier élément en haut
        barres = ax.barh(rep.index, rep["effectif"], color=COULEUR,
                         label=f"Répondants (n = {total})")
        for barre, pct in zip(barres, rep["pourcentage"]):
            ax.text(barre.get_width(), barre.get_y() + barre.get_height() / 2,
                    f" {int(barre.get_width())} ({pct:.1f} %)", va="center", fontsize=9)
        ax.set_title(titre)
        ax.set_xlabel("Nombre de répondants")
        ax.set_ylabel("Modalité")
        ax.set_xlim(0, rep["effectif"].max() * 1.25)
        ax.legend(loc="lower right", fontsize=8)
    fig.suptitle("Profil, fréquence et canal des répondants", fontsize=13)
    fig.tight_layout()
    fig.savefig(FIG_VARIABLES, dpi=150)
    plt.close(fig)

    # Figure 2 : satisfaction 1-5
    rep = repartition(df, "satisfaction", [1, 2, 3, 4, 5])
    fig, ax = plt.subplots(figsize=(8, 5))
    barres = ax.bar([LIBELLES_SATISFACTION[i] for i in rep.index], rep["effectif"],
                    color=COULEUR, label=f"Répondants (n = {total})")
    for barre, pct in zip(barres, rep["pourcentage"]):
        ax.text(barre.get_x() + barre.get_width() / 2, barre.get_height(),
                f"{int(barre.get_height())}\n({pct:.1f} %)", ha="center", va="bottom", fontsize=9)
    ax.set_title("Distribution de la satisfaction globale")
    ax.set_xlabel("Niveau de satisfaction")
    ax.set_ylabel("Nombre de répondants")
    ax.set_ylim(0, rep["effectif"].max() * 1.2)
    ax.legend(loc="upper left")
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    fig.tight_layout()
    fig.savefig(FIG_SATISFACTION, dpi=150)
    plt.close(fig)


def _tableau_md(rep: pd.DataFrame, entete: str, libelles: dict | None = None) -> str:
    """Convertit une répartition en tableau Markdown."""
    lignes = [f"| {entete} | Effectif | % |", "|---|---:|---:|"]
    for modalite, ligne in rep.iterrows():
        nom = libelles.get(modalite, modalite) if libelles else modalite
        lignes.append(f"| {nom} | {int(ligne['effectif'])} | {ligne['pourcentage']:.1f} |")
    return "\n".join(lignes)


def ecrire_rapport(df: pd.DataFrame, chemin: Path = RAPPORT) -> None:
    """Génère le rapport Markdown (aucun commentaire libre n'est recopié)."""
    n = len(df)
    crit = resume_criteres(df)
    com = stats_commentaires(df)
    lignes_crit = ["| Critère | Moyenne | Médiane | Écart-type |", "|---|---:|---:|---:|"]
    for nom, l in crit.iterrows():
        lignes_crit.append(f"| `{nom}` | {l['moyenne']:.2f} | {l['mediane']:.1f} | {l['ecart_type']:.2f} |")

    parties = [
        "# Statistiques descriptives — premier ensemble de réponses (M1)",
        "_Fichier généré par `src/stats_descriptives.py` à partir de `data/processed/dataset_complet.csv` ; "
        "ne pas modifier à la main. Commande : `.venv\\Scripts\\python src/stats_descriptives.py`._",
        "## Taille de l'échantillon",
        f"- Nombre de réponses (après suppression du doublon exact) : **{n}**",
        "- Taux de réponse : 712 réponses pour un effectif de référence de 1500 collaborateurs ; "
        "le formulaire n'ayant pas été transmis à tous, le taux de réponse réel n'est pas calculable "
        "(population effectivement contactée non connue)",
        "## Profil des répondants",
        _tableau_md(repartition(df, "profil"), "Profil"),
        "## Fréquence de recours au support",
        _tableau_md(repartition(df, "frequence", ORDRE_FREQUENCE), "Fréquence"),
        "## Canal le plus utilisé",
        _tableau_md(repartition(df, "canal"), "Canal"),
        "![Profil, fréquence et canal](figures/m1_profil_frequence_canal.png)",
        "## Satisfaction globale",
        _tableau_md(repartition(df, "satisfaction", [1, 2, 3, 4, 5]), "Satisfaction", LIBELLES_SATISFACTION),
        "![Distribution de la satisfaction](figures/m1_satisfaction.png)",
        "## Cible binaire",
        _tableau_md(repartition(df, "cible", [0, 1]), "Cible", LIBELLES_CIBLE),
        "## Critères notés de 1 à 5",
        "\n".join(lignes_crit),
        "_L'analyse détaillée (corrélations, comparaisons par profil) est traitée en M2._",
        "## Commentaires libres",
        f"- Commentaires non vides : **{com['non_vides']}** sur {n}",
        f"- Commentaires distincts : **{com['distincts']}** "
        "(peu de variété : à signaler et à ne pas surinterpréter)",
    ]
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n\n".join(parties) + "\n", encoding="utf-8")


def main() -> None:
    df = charger_dataset()
    figures(df)
    ecrire_rapport(df)
    print(f"Réponses : {len(df)}")
    print(f"Rapport : {RAPPORT}")
    print(f"Figures : {FIG_VARIABLES.name}, {FIG_SATISFACTION.name}")


if __name__ == "__main__":
    main()

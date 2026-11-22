"""Indicateurs et distribution de la satisfaction (M2, T2.1).

Lit uniquement data/processed/dataset_complet.csv. N'écrit aucun fichier .md
ni aucune donnée : seules les figures m2_distribution_criteres.png et
m2_satisfaction_classes.png sont produites.

Anti-fuite : `satisfaction`, `cible` et `reutilisation` sont ici des variables
analysées (descriptif), jamais des features.

Commande : .venv\\Scripts\\python src/analyse_descriptive.py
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

from src.prepare import CRITERES  # noqa: E402
from src.stats_descriptives import (  # noqa: E402
    LIBELLES_SATISFACTION,
    charger_dataset,
)

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_FIGURES = RACINE / "reports" / "figures"
FIG_CRITERES = DOSSIER_FIGURES / "m2_distribution_criteres.png"
FIG_CLASSES = DOSSIER_FIGURES / "m2_satisfaction_classes.png"

NOTES = [1, 2, 3, 4, 5]
# Palette divergente (rouge -> gris -> bleu) pour les notes 1 à 5
COULEURS_NOTES = {1: "#b2182b", 2: "#ef8a62", 3: "#bdbdbd", 4: "#67a9cf", 5: "#2166ac"}
COULEURS_CLASSES = {0: "#d95f02", 1: "#2b6cb0"}
LIBELLES_CLASSES = {0: "Non satisfait (satisfaction ≤ 3)", 1: "Satisfait (satisfaction ≥ 4)"}
LIBELLES_REUTILISATION = {1: "1", 2: "2", 3: "3", 4: "4"}
NOTE_REUTILISATION = ("`reutilisation` est exclue des features (autre mesure de l'attitude, "
                      "pas une cause) : tableau purement descriptif.")


# ----------------------------------------------------------------------
# Calculs
# ----------------------------------------------------------------------
def indicateurs(df: pd.DataFrame) -> pd.DataFrame:
    """Moyenne, médiane, écart-type, min, Q1, Q3, max et % de notes >= 4 (8 critères + satisfaction)."""
    colonnes = list(CRITERES) + ["satisfaction"]
    res = pd.DataFrame({
        "moyenne": df[colonnes].mean(),
        "mediane": df[colonnes].median(),
        "ecart_type": df[colonnes].std(),
        "min": df[colonnes].min(),
        "q1": df[colonnes].quantile(0.25),
        "q3": df[colonnes].quantile(0.75),
        "max": df[colonnes].max(),
        "pct_ge4": (df[colonnes] >= 4).mean() * 100,
    })
    res.index.name = "variable"
    return res.round(2)


def distribution_notes(df: pd.DataFrame) -> pd.DataFrame:
    """Pourcentage de chaque note 1-5 par critère (chaque ligne somme à 100)."""
    lignes = {}
    for col in CRITERES:
        effectifs = df[col].value_counts().reindex(NOTES, fill_value=0)
        lignes[col] = effectifs / effectifs.sum() * 100
    res = pd.DataFrame(lignes).T
    res.columns = NOTES
    res.index.name = "critere"
    return res


def tableau_satisfaction_reutilisation(df: pd.DataFrame) -> pd.DataFrame:
    """Tableau croisé des effectifs satisfaction x réutilisation (descriptif seulement).

    `reutilisation` est exclue des features : ce tableau n'a aucune vocation prédictive.
    """
    tab = pd.crosstab(df["satisfaction"], df["reutilisation"])
    tab = tab.reindex(index=NOTES, fill_value=0)
    tab.index.name = "satisfaction"
    return tab


# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------
def _figure_criteres(df: pd.DataFrame, chemin: Path) -> None:
    dist = distribution_notes(df)
    ordre = (df[CRITERES] >= 4).mean().sort_values(ascending=True).index  # plus haut en haut
    dist = dist.loc[ordre]
    fig, ax = plt.subplots(figsize=(10, 6))
    gauche = pd.Series(0.0, index=dist.index)
    for note in NOTES:
        ax.barh(dist.index, dist[note], left=gauche, color=COULEURS_NOTES[note],
                label=f"Note {note}")
        for crit, val in dist[note].items():
            if val >= 5:
                ax.text(gauche[crit] + val / 2, crit, f"{val:.0f}", ha="center", va="center",
                        fontsize=8, color="white" if note in (1, 5) else "black")
        gauche = gauche + dist[note]
    ax.set_xlim(0, 100)
    ax.set_title(f"Distribution des notes (1 à 5) par critère, triés par % de notes ≥ 4 (n = {len(df)})")
    ax.set_xlabel("Part des répondants (%)")
    ax.set_ylabel("Critère")
    ax.legend(title="Note", ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=9)
    fig.tight_layout()
    fig.savefig(chemin, dpi=150)
    plt.close(fig)


def _figure_classes(df: pd.DataFrame, chemin: Path) -> None:
    total = len(df)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    classe_de_note = {n: int(n >= 4) for n in NOTES}
    deja = set()
    for note in NOTES:
        eff = int((df["satisfaction"] == note).sum())
        classe = classe_de_note[note]
        etiquette = LIBELLES_CLASSES[classe] if classe not in deja else None
        deja.add(classe)
        ax.bar(LIBELLES_SATISFACTION[note], eff, color=COULEURS_CLASSES[classe], label=etiquette)
        ax.text(note - 1, eff, f"{eff}\n({eff / total * 100:.1f} %)", ha="center",
                va="bottom", fontsize=9)
    n1 = int((df["cible"] == 1).sum())
    ax.set_title(f"Satisfaction globale et classe cible (n = {total} ; "
                 f"satisfaits = {n1}, non satisfaits = {total - n1})")
    ax.set_xlabel("Niveau de satisfaction")
    ax.set_ylabel("Nombre de répondants")
    ax.set_ylim(0, df["satisfaction"].value_counts().max() * 1.2)
    ax.legend(title="Classe cible", loc="upper left")
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    fig.tight_layout()
    fig.savefig(chemin, dpi=150)
    plt.close(fig)


def figures(df: pd.DataFrame, dossier: Path = DOSSIER_FIGURES) -> list[Path]:
    """Enregistre les 2 figures de la section et renvoie leurs chemins."""
    dossier.mkdir(parents=True, exist_ok=True)
    chemins = [dossier / FIG_CRITERES.name, dossier / FIG_CLASSES.name]
    _figure_criteres(df, chemins[0])
    _figure_classes(df, chemins[1])
    return chemins


# ----------------------------------------------------------------------
# Markdown
# ----------------------------------------------------------------------
def _md_indicateurs(ind: pd.DataFrame) -> str:
    lignes = ["| Variable | Moyenne | Médiane | Écart-type | Min | Q1 | Q3 | Max | % notes ≥ 4 |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for nom, l in ind.iterrows():
        lignes.append(f"| `{nom}` | {l['moyenne']:.2f} | {l['mediane']:.1f} | {l['ecart_type']:.2f} | "
                      f"{l['min']:.0f} | {l['q1']:.1f} | {l['q3']:.1f} | {l['max']:.0f} | "
                      f"{l['pct_ge4']:.1f} |")
    return "\n".join(lignes)


def _md_distribution(dist: pd.DataFrame) -> str:
    lignes = ["| Critère | " + " | ".join(f"Note {n} (%)" for n in NOTES) + " |",
              "|---|" + "---:|" * len(NOTES)]
    for nom, l in dist.iterrows():
        lignes.append(f"| `{nom}` | " + " | ".join(f"{l[n]:.1f}" for n in NOTES) + " |")
    return "\n".join(lignes)


def _md_croise(tab: pd.DataFrame) -> str:
    cols = list(tab.columns)
    lignes = ["| Satisfaction \\ réutilisation | " + " | ".join(f"{c}" for c in cols) + " | Total |",
              "|---|" + "---:|" * (len(cols) + 1)]
    for note, l in tab.iterrows():
        lignes.append(f"| {LIBELLES_SATISFACTION[note]} | " + " | ".join(str(int(v)) for v in l)
                      + f" | {int(l.sum())} |")
    lignes.append("| Total | " + " | ".join(str(int(v)) for v in tab.sum()) + f" | {int(tab.values.sum())} |")
    return "\n".join(lignes)


def section_markdown(df: pd.DataFrame) -> str:
    """Section Markdown « Indicateurs et distribution de la satisfaction »."""
    n = len(df)
    ind = indicateurs(df)
    dist = distribution_notes(df)
    tab = tableau_satisfaction_reutilisation(df)
    n1 = int((df["cible"] == 1).sum())
    crit = ind.loc[list(CRITERES)]
    haut, bas = crit["pct_ge4"].idxmax(), crit["pct_ge4"].idxmin()
    sat = ind.loc["satisfaction"]
    constats = [
        f"- Satisfaction globale : moyenne {sat['moyenne']:.2f}, médiane {sat['mediane']:.0f}, "
        f"{sat['pct_ge4']:.1f} % de notes ≥ 4 ({n1} satisfaits sur {n}, {n - n1} non satisfaits).",
        f"- Critère le mieux noté (part de notes ≥ 4) : `{haut}` ({crit.loc[haut, 'pct_ge4']:.1f} %, "
        f"moyenne {crit.loc[haut, 'moyenne']:.2f}) ; le moins bien noté : `{bas}` "
        f"({crit.loc[bas, 'pct_ge4']:.1f} %, moyenne {crit.loc[bas, 'moyenne']:.2f}).",
        f"- Les moyennes des 8 critères vont de {crit['moyenne'].min():.2f} à {crit['moyenne'].max():.2f} : "
        "profil plutôt modéré, sans critère nettement dominant.",
        f"- La note 3 (neutre) est la plus fréquente pour {int((dist.idxmax(axis=1) == 3).sum())} critère(s) "
        f"sur {len(CRITERES)} ; seulement {(df['satisfaction'] <= 2).mean() * 100:.1f} % des répondants "
        "attribuent 1 ou 2 à la satisfaction globale.",
        f"- Les {n} répondants se répartissent en {n1} satisfaits ({n1 / n * 100:.1f} %) et "
        f"{n - n1} non satisfaits ({(n - n1) / n * 100:.1f} %) : classes presque équilibrées.",
    ]
    parties = [
        "## Indicateurs et distribution de la satisfaction",
        f"Échantillon : **{n}** réponses. Les notes sont ordinales (1 à 5) ; moyennes et écarts-types "
        "sont donnés à titre indicatif, à lire avec les médianes et quartiles.",
        "### Indicateurs des 8 critères et de la satisfaction",
        _md_indicateurs(ind),
        "### Distribution des notes par critère (%)",
        _md_distribution(dist.loc[crit["pct_ge4"].sort_values(ascending=False).index]),
        "![Distribution des critères](figures/m2_distribution_criteres.png)",
        "### Satisfaction globale et classe cible",
        "![Satisfaction selon la classe cible](figures/m2_satisfaction_classes.png)",
        "### Satisfaction × réutilisation (effectifs)",
        _md_croise(tab),
        f"_{NOTE_REUTILISATION}_",
        "### Constats",
        "\n".join(constats),
    ]
    return "\n\n".join(parties) + "\n"


def main() -> None:
    """Charge le CSV, produit les figures et affiche la section sur la sortie standard."""
    df = charger_dataset()
    figures(df)
    print(section_markdown(df))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()

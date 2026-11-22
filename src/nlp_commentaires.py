"""Analyse des commentaires libres (M2, T2.4).

Méthode volontairement simple : normalisation du texte, thèmes définis à la main
(mots-clés) et tonalité par petit lexique. Bibliothèque standard + pandas + scipy,
aucun modèle ni téléchargement. Thèmes et tonalité sont calculés en mémoire :
rien n'est écrit dans data/ et ils ne doivent jamais devenir des features (M3).

Commande : .venv\\Scripts\\python src/nlp_commentaires.py
"""
import re
import sys
import unicodedata
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import mannwhitneyu  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src.stats_descriptives import charger_dataset  # noqa: E402

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
DOSSIER_FIGURES = RACINE / "reports" / "figures"
FIG_THEMES = DOSSIER_FIGURES / "m2_commentaires_themes.png"
COULEUR = "#2b6cb0"
COULEUR_ACCENT = "#c05621"

MOTS_VIDES = {
    "a", "au", "aux", "avec", "ce", "ces", "dans", "de", "des", "du", "elle", "en", "et",
    "est", "il", "ils", "je", "la", "le", "les", "leur", "lui", "ma", "mais", "me", "meme",
    "mes", "moi", "mon", "ne", "nos", "notre", "nous", "on", "ou", "par", "pas", "pour",
    "qu", "que", "qui", "sa", "se", "ses", "son", "sur", "ta", "te", "tes", "toi", "ton",
    "tu", "un", "une", "vos", "votre", "vous", "c", "d", "j", "l", "m", "n", "s", "t", "y",
    "sont", "sans", "plus", "tout", "tous", "fait", "etre", "avoir", "ca", "peut", "certaines",
    "autres", "quelques", "chaque", "ainsi",
}

# Thèmes définis à la main après lecture des textes distincts. Un mot-clé simple
# correspond au début d'un mot ; un mot-clé à plusieurs mots à une sous-chaîne.
THEMES: dict[str, list[str]] = {
    "delais": ["delai", "rapide", "vite", "lent", "long", "urgent", "temps", "prise en charge"],
    "communication": ["communication", "explication", "clair", "retour", "notification",
                      "ecoute", "courtois", "accueil"],
    "suivi": ["suivi", "mises a jour", "statut", "cloture", "relanc"],
    "reseau": ["wi-fi", "wifi", "wi fi", "vpn", "reseau", "coupure"],
    "materiel": ["materiel", "remplacement", "equipement"],
    "salles": ["salle", "reunion"],
    "portail_documentation": ["portail", "glpi", "faq", "base de connaissances"],
    "disponibilite_contact": ["disponib", "joindre", "telephone", "matinee"],
    "remerciement_positif": ["merci", "bon", "satisf", "qualite", "efficace", "professionnel",
                             "competent", "continuez", "reactif"],
}

LIBELLES_THEMES = {
    "delais": "Délais", "communication": "Communication", "suivi": "Suivi",
    "reseau": "Réseau", "materiel": "Matériel", "salles": "Salles de réunion",
    "portail_documentation": "Portail et documentation",
    "disponibilite_contact": "Disponibilité / contact",
    "remerciement_positif": "Remerciement positif",
}

LEXIQUE_POSITIF = ["bon", "rapide", "rapidement", "vite", "professionnel", "merci", "satisf",
                   "qualite", "efficace", "courtois", "competent", "reactif", "clair",
                   "simple", "continuez", "ecoute", "disponibilite"]
LEXIQUE_NEGATIF = ["manque", "trop", "difficile", "instable", "coupure", "insuffisant",
                   "lent", "lentement", "vieillissant", "varient", "mieux", "ameliorer",
                   "amelioration", "moyennement", "sans plus", "pas de retour", "peu de",
                   "plusieurs fois", "ne sait pas", "mal"]

LIBELLES_TONALITE = {-1: "négative", 0: "neutre / mitigée", 1: "positive"}


# ----------------------------------------------------------------------
# Texte
# ----------------------------------------------------------------------
def normaliser(texte: str) -> str:
    """Minuscules, accents retirés, ponctuation retirée, espaces simplifiés."""
    if not isinstance(texte, str):
        return ""
    decompose = unicodedata.normalize("NFKD", texte.lower())
    sans_accents = "".join(c for c in decompose if not unicodedata.combining(c))
    sans_ponct = re.sub(r"[^a-z0-9\s]", " ", sans_accents.replace("-", "").replace("'", " "))
    return re.sub(r"\s+", " ", sans_ponct).strip()


def _normaliser_mot_cle(mot: str) -> str:
    """Normalise un mot-clé du dictionnaire (conserve le tiret pour le Wi-Fi)."""
    return normaliser(mot)


def _contient(texte_norm: str, mot_cle: str) -> bool:
    """Vrai si le mot-clé apparaît (début de mot, ou sous-chaîne s'il a plusieurs mots)."""
    cle = _normaliser_mot_cle(mot_cle)
    if " " in cle:
        return cle in texte_norm
    return any(tok.startswith(cle) for tok in texte_norm.split())


def themes(texte: str) -> list[str]:
    """Liste des thèmes rattachés à un commentaire (peut être vide)."""
    norm = normaliser(texte)
    if not norm:
        return []
    return [t for t, mots in THEMES.items() if any(_contient(norm, m) for m in mots)]


def tonalite(texte: str) -> int:
    """Tonalité -1 / 0 / +1 par différence entre mots positifs et négatifs."""
    norm = normaliser(texte)
    if not norm:
        return 0
    pos = sum(_contient(norm, m) for m in LEXIQUE_POSITIF)
    neg = sum(_contient(norm, m) for m in LEXIQUE_NEGATIF)
    return int((pos > neg) - (pos < neg))


def _commentaires(df: pd.DataFrame) -> pd.Series:
    """Commentaires non vides (ni NaN ni chaîne blanche)."""
    c = df["commentaire"].dropna().astype(str)
    return c[c.str.strip() != ""]


def mots_frequents(df: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Mots les plus fréquents (hors mots vides) sur tous les commentaires non vides."""
    compte: dict[str, int] = {}
    for texte in _commentaires(df):
        for mot in normaliser(texte).split():
            if mot not in MOTS_VIDES and len(mot) > 2:
                compte[mot] = compte.get(mot, 0) + 1
    res = pd.DataFrame(sorted(compte.items(), key=lambda x: (-x[1], x[0]))[:n],
                       columns=["mot", "occurrences"])
    return res


def diversite(df: pd.DataFrame) -> dict:
    """Non vides, distincts et part couverte par les 5 textes les plus fréquents."""
    c = _commentaires(df)
    non_vides = int(len(c))
    distincts = int(c.nunique())
    top5 = int(c.value_counts().head(5).sum()) if non_vides else 0
    return {"non_vides": non_vides, "distincts": distincts,
            "part_top5": round(top5 / non_vides * 100, 1) if non_vides else 0.0}


# ----------------------------------------------------------------------
# Liens avec la satisfaction
# ----------------------------------------------------------------------
def _resume_groupe(sous: pd.DataFrame) -> dict:
    return {"n": int(len(sous)),
            "satisfaction_moyenne": round(float(sous["satisfaction"].mean()), 2) if len(sous) else float("nan"),
            "pct_satisfaits": round(float(sous["cible"].mean() * 100), 1) if len(sous) else float("nan")}


def annoter(df: pd.DataFrame) -> pd.DataFrame:
    """Copie en mémoire des lignes avec commentaire, enrichie de thèmes et tonalité."""
    sous = df.loc[_commentaires(df).index].copy()
    sous["themes"] = sous["commentaire"].map(themes)
    sous["tonalite"] = sous["commentaire"].map(tonalite)
    return sous


def lien_satisfaction(df: pd.DataFrame) -> pd.DataFrame:
    """n, satisfaction moyenne et % de satisfaits par thème puis par tonalité."""
    sous = annoter(df)
    lignes = []
    for theme in THEMES:
        masque = sous["themes"].map(lambda ts, t=theme: t in ts)
        lignes.append({"type": "thème", "groupe": theme, **_resume_groupe(sous[masque])})
    for val, lib in LIBELLES_TONALITE.items():
        lignes.append({"type": "tonalité", "groupe": lib, **_resume_groupe(sous[sous["tonalite"] == val])})
    return pd.DataFrame(lignes)


def comparaison_avec_sans(df: pd.DataFrame) -> dict:
    """Satisfaction avec / sans commentaire : Mann-Whitney et effet rang-bisérial."""
    a_com = df.index.isin(_commentaires(df).index)
    avec, sans = df.loc[a_com, "satisfaction"], df.loc[~a_com, "satisfaction"]
    if len(avec) == 0 or len(sans) == 0:
        return {"n_avec": int(len(avec)), "n_sans": int(len(sans)), "u": float("nan"),
                "p": float("nan"), "rang_biserial": float("nan"),
                "moyenne_avec": float("nan"), "moyenne_sans": float("nan")}
    u, p = mannwhitneyu(avec, sans, alternative="two-sided")
    rb = 2 * u / (len(avec) * len(sans)) - 1
    return {"n_avec": int(len(avec)), "n_sans": int(len(sans)), "u": float(u), "p": float(p),
            "rang_biserial": round(float(rb), 3),
            "moyenne_avec": round(float(avec.mean()), 2), "moyenne_sans": round(float(sans.mean()), 2)}


def taux_couverture(df: pd.DataFrame) -> float:
    """Part (%) des commentaires non vides rattachés à au moins un thème."""
    c = _commentaires(df)
    if c.empty:
        return 0.0
    return round(float(c.map(lambda t: len(themes(t)) > 0).mean() * 100), 1)


# ----------------------------------------------------------------------
# Figure et section
# ----------------------------------------------------------------------
def figures(df: pd.DataFrame, dossier: Path = DOSSIER_FIGURES) -> list[Path]:
    """Barres : nombre de commentaires par thème, % de satisfaits annoté."""
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / FIG_THEMES.name
    lien = lien_satisfaction(df)
    th = lien[lien["type"] == "thème"].sort_values("n")
    n_total = diversite(df)["non_vides"]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.barh([LIBELLES_THEMES.get(g, g) for g in th["groupe"]], th["n"], color=COULEUR)
    marge = max(th["n"].max(), 1) * 0.02
    for y, (n, pct) in enumerate(zip(th["n"], th["pct_satisfaits"])):
        txt = f"{n} — {pct:.0f} % satisfaits".replace(".", ",") if n else "0"
        ax.text(n + marge, y, txt, va="center", fontsize=9)
    ax.set_xlim(0, max(th["n"].max(), 1) * 1.35)
    ax.set_xlabel("Nombre de commentaires (un commentaire peut avoir plusieurs thèmes)")
    ax.set_ylabel("Thème")
    ax.set_title(f"Commentaires par thème et part de satisfaits (n = {n_total} commentaires, "
                 f"{diversite(df)['distincts']} textes distincts)", fontsize=10)
    fig.tight_layout()
    fig.savefig(chemin, dpi=150)
    plt.close(fig)
    return [chemin]


def _p(p: float) -> str:
    return "< 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")


def _f(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def _tableau(entetes: list[str], lignes: list[list]) -> str:
    sortie = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    sortie += ["| " + " | ".join(str(v) for v in ligne) + " |" for ligne in lignes]
    return "\n".join(sortie)


def section_markdown(df: pd.DataFrame) -> str:
    """Section Markdown « Analyse des commentaires » (sans aucun verbatim)."""
    div = diversite(df)
    lien = lien_satisfaction(df)
    cmp_ = comparaison_avec_sans(df)
    couv = taux_couverture(df)
    mots = mots_frequents(df, 15)
    th = lien[lien["type"] == "thème"]
    to = lien[lien["type"] == "tonalité"]

    md = ["## Analyse des commentaires", ""]
    md.append(f"> **Avertissement : faible diversité.** Les {div['non_vides']} commentaires non vides "
              f"ne contiennent que **{div['distincts']} textes distincts sur {div['non_vides']}** ; "
              f"les 5 textes les plus fréquents couvrent {_f(div['part_top5'], 1)} % des commentaires. "
              "Les comptes par thème reflètent donc surtout la fréquence de quelques phrases répétées : "
              "ils décrivent le jeu de données, pas une opinion générale. Voir `questionnaire/collecte.md` (limites).")
    md.append("")
    md.append("Méthode : thèmes définis à la main (mots-clés) et tonalité par petit lexique, calculés en "
              "mémoire ; aucun modèle. Ces variables ne sont pas écrites dans le dataset et ne seront pas "
              "des features en M3. Aucun commentaire n'est recopié ici.")
    md.append("")
    md.append(f"### Thèmes ({_f(couv, 1)} % des commentaires non vides rattachés à au moins un thème)")
    md.append("")
    md.append(_tableau(["Thème", "n", "Satisfaction moyenne", "% satisfaits"],
                       [[r.groupe, r.n, _f(r.satisfaction_moyenne), _f(r.pct_satisfaits, 1)]
                        for r in th.itertuples()]))
    md.append("")
    md.append("![Commentaires par thème](figures/m2_commentaires_themes.png)")
    md.append("")
    md.append("### Tonalité")
    md.append("")
    md.append(_tableau(["Tonalité", "n", "Satisfaction moyenne", "% satisfaits"],
                       [[r.groupe, r.n, _f(r.satisfaction_moyenne), _f(r.pct_satisfaits, 1)]
                        for r in to.itertuples()]))
    md.append("")
    md.append("### Mots les plus fréquents (hors mots vides)")
    md.append("")
    md.append(_tableau(["Mot", "Occurrences"], [[r.mot, r.occurrences] for r in mots.itertuples()]))
    md.append("")
    md.append("### Avec ou sans commentaire")
    md.append("")
    md.append(_tableau(["Groupe", "n", "Satisfaction moyenne"],
                       [["Avec commentaire", cmp_["n_avec"], _f(cmp_["moyenne_avec"])],
                        ["Sans commentaire", cmp_["n_sans"], _f(cmp_["moyenne_sans"])]]))
    md.append("")
    md.append(f"Mann-Whitney : U = {_f(cmp_['u'], 0)}, p = {_p(cmp_['p'])} ; "
              f"taille d'effet (rang-bisérial) = {_f(cmp_['rang_biserial'], 3)}.")
    md.append("")
    md.append("### Constats")
    md.append("")
    md.append(f"- Diversité : {div['distincts']} textes distincts pour {div['non_vides']} commentaires "
              f"({_f(div['part_top5'], 1)} % pour les 5 plus fréquents).")
    themes_tries = th.sort_values("n", ascending=False)
    top = themes_tries.iloc[0]
    md.append(f"- Thème le plus présent : « {top.groupe} » ({top.n} commentaires, "
              f"{_f(top.pct_satisfaits, 1)} % de satisfaits).")
    pos = to[to["groupe"] == LIBELLES_TONALITE[1]].iloc[0]
    neg = to[to["groupe"] == LIBELLES_TONALITE[-1]].iloc[0]
    md.append(f"- Tonalité positive associée à {_f(pos.pct_satisfaits, 1)} % de satisfaits (n = {pos.n}) "
              f"contre {_f(neg.pct_satisfaits, 1)} % pour la tonalité négative (n = {neg.n}) ; "
              "association descriptive, non causale, à interpréter avec prudence vu la faible diversité des textes.")
    md.append(f"- Rattachement aux thèmes : {_f(couv, 1)} % des commentaires non vides "
              f"({'objectif de 80 % atteint' if couv >= 80 else 'inférieur à l’objectif de 80 %'}).")
    md.append(f"- Répondants avec commentaire : satisfaction moyenne {_f(cmp_['moyenne_avec'])} contre "
              f"{_f(cmp_['moyenne_sans'])} sans (effet rang-bisérial {_f(cmp_['rang_biserial'], 3)}).")
    return "\n".join(md) + "\n"


def main() -> None:
    """Charge le CSV, produit la figure et affiche la section sur la sortie standard."""
    df = charger_dataset()
    figures(df)
    sys.stdout.reconfigure(encoding="utf-8")
    print(section_markdown(df))


if __name__ == "__main__":
    main()

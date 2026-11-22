"""Application de bureau (Tkinter) : prédiction de la satisfaction et explication.

L'utilisateur choisit son profil, sa fréquence de recours et son canal habituel,
note sept critères de 1 à 5, puis obtient la probabilité d'être satisfait et un
graphique des contributions de chaque variable à cette prédiction.

Commandes :
    .venv\\Scripts\\python src/app.py              (ouvre la fenêtre)
    .venv\\Scripts\\python src/app.py --selftest   (contrôle sans fenêtre, code 0 si tout va bien)
"""
import argparse
import logging
import sys
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.patches import Patch

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from src import explication  # noqa: E402

logger = logging.getLogger(__name__)

TITRE_FENETRE = "Satisfaction Support IT — prédiction"
AUTEURS = "ARIFET Oussema et BEN ALI Anis"
MENTION = ("Résultat indicatif — modèle de régression logistique entraîné sur 568 réponses "
           "(échantillon de convenance)")
SEUIL_AFFICHAGE = 0.5
NOTE_MIN, NOTE_MAX, NOTE_DEFAUT = 1, 5, 3
ORDRE_FREQUENCE = [
    "Rarement",
    "Environ une fois par mois",
    "Environ une fois par semaine",
    "Plusieurs fois par semaine",
]
COULEUR_POSITIF = "#2e7d32"
COULEUR_NEGATIF = "#c62828"
LIBELLES_LISTES = {
    "profil": "Profil professionnel",
    "frequence": "Fréquence de recours au support",
    "canal": "Canal habituel de contact",
}
COLONNES_LISTES = list(LIBELLES_LISTES)


def lire_saisie(valeurs: dict[str, str]) -> dict:
    """Convertit les valeurs brutes de l'interface (texte) en saisie typée.

    Les notes sont converties en entiers ; la validation des bornes et des
    modalités est faite ensuite par `explication.valider_saisie`.
    """
    saisie: dict = {}
    for col in COLONNES_LISTES:
        valeur = str(valeurs.get(col, "")).strip()
        if not valeur:
            raise ValueError(f"Veuillez choisir une valeur pour « {LIBELLES_LISTES[col]} ».")
        saisie[col] = valeur
    for crit in explication.CRITERES_NOTES:
        brut = str(valeurs.get(crit, "")).strip()
        try:
            saisie[crit] = int(brut)
        except ValueError:
            libelle = explication.LIBELLES.get(crit, crit)
            raise ValueError(f"La note « {libelle} » doit être un nombre entier de 1 à 5.") from None
    return saisie


def texte_resultat(prediction: dict) -> str:
    """Phrase de résultat : probabilité en pourcentage et libellé prédit."""
    pct = round(100 * float(prediction["probabilite"]))
    return f"Probabilité d'être satisfait : {pct} %\nPrédiction : {prediction['libelle']}"


def phrase_facteurs(contribs: pd.DataFrame, n: int = 3) -> str:
    """Résume les `n` variables ayant le plus contribué à la prédiction (formulation non causale)."""
    tri = contribs.reindex(contribs["contribution"].abs().sort_values(ascending=False).index)
    morceaux = []
    for _, ligne in tri.head(n).iterrows():
        sens = "satisfait" if ligne["contribution"] >= 0 else "non satisfait"
        morceaux.append(f"{ligne['libelle']} (vers « {sens} »)")
    return "Principaux facteurs : " + ", ".join(morceaux) + "."


def figure_contributions(contribs: pd.DataFrame) -> Figure:
    """Barres horizontales des contributions (vert : vers satisfait, rouge : vers non satisfait)."""
    tri = contribs.reindex(contribs["contribution"].abs().sort_values(ascending=False).index)
    valeurs = tri["contribution"].to_numpy(dtype=float)
    couleurs = [COULEUR_POSITIF if v >= 0 else COULEUR_NEGATIF for v in valeurs]
    fig = Figure(figsize=(6.2, 4.6), dpi=100, layout="constrained")
    ax = fig.add_subplot(111)
    ax.barh(list(tri["libelle"]), valeurs, color=couleurs)
    ax.invert_yaxis()  # plus forte contribution en haut
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Contribution (log-odds)")
    ax.set_title("Contribution de chaque variable à la prédiction")
    ax.legend(
        handles=[
            Patch(color=COULEUR_POSITIF, label="Vers « satisfait »"),
            Patch(color=COULEUR_NEGATIF, label="Vers « non satisfait »"),
        ],
        loc="lower right",
        fontsize=8,
    )
    return fig


def _ecrire(message: str, flux) -> None:
    """Écrit sur un flux s'il existe (None en exécutable fenêtré)."""
    if flux is not None:
        try:
            flux.write(message + "\n")
        except Exception:  # noqa: BLE001 - la sortie console ne doit jamais faire échouer le contrôle
            pass


def selftest() -> int:
    """Contrôle sans fenêtre : charge le modèle, prédit un exemple, vérifie la cohérence."""
    try:
        modele = explication.charger()
        resultat = explication.analyser(modele, explication.exemple_saisie(modele.meta))
        proba = resultat["prediction"]["probabilite"]
        expl = resultat["explication"]
        ecart = abs(expl["base"] + expl["contributions"]["contribution"].sum() - expl["logit"])
        if not 0.0 <= proba <= 1.0:
            raise ValueError(f"probabilité hors de [0, 1] : {proba}")
        if ecart > 1e-6:
            raise ValueError(f"contributions non additives (écart {ecart:.2e})")
    except Exception as exc:  # noqa: BLE001 - tout échec doit se traduire par le code 1
        _ecrire(f"Échec du contrôle : {exc}", sys.stderr)
        return 1
    _ecrire(f"Contrôle réussi : probabilité d'être satisfait = {proba:.3f}", sys.stdout)
    return 0


def _lancer_fenetre() -> int:
    """Construit et lance la fenêtre Tkinter."""
    import matplotlib

    matplotlib.use("TkAgg")
    import tkinter as tk
    from tkinter import messagebox, ttk

    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    racine = tk.Tk()
    racine.title(TITRE_FENETRE)

    try:
        modele = explication.charger()
    except (FileNotFoundError, ValueError) as exc:
        racine.withdraw()
        messagebox.showerror("Modèle introuvable", f"Impossible de charger le modèle :\n{exc}")
        racine.destroy()
        return 1

    meta = modele.meta
    cadre = ttk.Frame(racine, padding=10)
    cadre.grid(row=0, column=0, sticky="nsew")
    racine.columnconfigure(0, weight=1)
    racine.rowconfigure(0, weight=1)
    cadre.columnconfigure(1, weight=1)
    cadre.rowconfigure(0, weight=1)

    # --- Colonne gauche : saisie ---
    gauche = ttk.LabelFrame(cadre, text="Votre profil et vos notes", padding=10)
    gauche.grid(row=0, column=0, sticky="ns", padx=(0, 10))

    variables_listes: dict[str, tk.StringVar] = {}
    for i, col in enumerate(COLONNES_LISTES):
        ttk.Label(gauche, text=LIBELLES_LISTES[col]).grid(row=2 * i, column=0, sticky="w")
        modalites = list(meta["modalites"][col])
        if col == "frequence":
            modalites.sort(key=lambda m: ORDRE_FREQUENCE.index(m) if m in ORDRE_FREQUENCE else len(ORDRE_FREQUENCE))
        var = tk.StringVar(value=modalites[0])
        ttk.Combobox(gauche, textvariable=var, values=modalites, state="readonly", width=32).grid(
            row=2 * i + 1, column=0, sticky="ew", pady=(0, 6)
        )
        variables_listes[col] = var

    ttk.Label(gauche, text="Notes de 1 (très faible) à 5 (très élevé)").grid(
        row=6, column=0, sticky="w", pady=(6, 0)
    )
    echelles: dict[str, tk.Scale] = {}
    for j, crit in enumerate(explication.CRITERES_NOTES):
        ligne = ttk.Frame(gauche)
        ligne.grid(row=7 + j, column=0, sticky="ew")
        ligne.columnconfigure(1, weight=1)
        ttk.Label(ligne, text=explication.LIBELLES.get(crit, crit), width=24).grid(row=0, column=0, sticky="w")
        echelle = tk.Scale(
            ligne, from_=NOTE_MIN, to=NOTE_MAX, orient="horizontal", resolution=1, length=140
        )
        echelle.set(NOTE_DEFAUT)
        echelle.grid(row=0, column=1, sticky="ew")
        echelles[crit] = echelle

    # --- Colonne droite : résultat et graphique ---
    droite = ttk.Frame(cadre)
    droite.grid(row=0, column=1, sticky="nsew")
    droite.columnconfigure(0, weight=1)
    droite.rowconfigure(3, weight=1)

    etiquette_proba = ttk.Label(droite, text="Cliquez sur « Prédire » pour obtenir un résultat.", font=("", 12, "bold"))
    etiquette_proba.grid(row=1, column=0, sticky="w")
    etiquette_facteurs = ttk.Label(droite, text="", wraplength=520, justify="left")
    etiquette_facteurs.grid(row=2, column=0, sticky="w", pady=(4, 4))
    zone_graphique = ttk.Frame(droite)
    zone_graphique.grid(row=3, column=0, sticky="nsew")
    zone_graphique.columnconfigure(0, weight=1)
    zone_graphique.rowconfigure(0, weight=1)
    etat = {"canvas": None}

    def afficher_graphique(contribs: pd.DataFrame) -> None:
        if etat["canvas"] is not None:
            etat["canvas"].get_tk_widget().destroy()
        canvas = FigureCanvasTkAgg(figure_contributions(contribs), master=zone_graphique)
        canvas.draw()
        canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        etat["canvas"] = canvas

    def predire() -> None:
        valeurs = {col: var.get() for col, var in variables_listes.items()}
        valeurs.update({crit: str(ech.get()) for crit, ech in echelles.items()})
        try:
            saisie = lire_saisie(valeurs)
            resultat = explication.analyser(modele, saisie)
        except ValueError as exc:
            messagebox.showerror("Saisie invalide", str(exc))
            return
        except Exception as exc:  # noqa: BLE001 - jamais de trace brute pour l'utilisateur
            logger.exception("Erreur inattendue pendant la prédiction")
            messagebox.showerror("Erreur", f"La prédiction a échoué :\n{exc}")
            return
        prediction = resultat["prediction"]
        contribs = resultat["explication"]["contributions"]
        etiquette_proba.config(
            text=texte_resultat(prediction),
            foreground=COULEUR_POSITIF if prediction["classe"] == 1 else COULEUR_NEGATIF,
        )
        etiquette_facteurs.config(text=phrase_facteurs(contribs))
        afficher_graphique(contribs)

    ttk.Button(gauche, text="Prédire", command=predire).grid(row=14, column=0, sticky="ew", pady=(10, 0))
    ttk.Label(droite, text=TITRE_FENETRE, font=("", 13, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 6))
    ttk.Label(cadre, text=f"{MENTION}\nAuteurs : {AUTEURS}", foreground="#555555").grid(
        row=1, column=0, columnspan=2, sticky="w", pady=(8, 0)
    )

    racine.mainloop()
    return 0


def main(argv: list[str] | None = None) -> int:
    """Point d'entrée : `--selftest` ou lancement de la fenêtre."""
    parser = argparse.ArgumentParser(description="Prédiction de la satisfaction du support IT.")
    parser.add_argument("--selftest", action="store_true", help="contrôle sans fenêtre (code 0 si OK)")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    return _lancer_fenetre()


if __name__ == "__main__":
    sys.exit(main())

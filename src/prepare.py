"""Préparation des données : Excel brut -> dataset_complet.csv anonymisé avec cible binaire."""
from pathlib import Path

import pandas as pd

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
RACINE = Path(__file__).resolve().parents[1]
SOURCE = RACINE / "data" / "raw" / "Questionnaire de satisfaction – Support IT (DSI) DATA brute.xlsx"
SORTIE = RACINE / "data" / "processed" / "dataset_complet.csv"

# Position des colonnes utiles dans l'Excel brut -> nom court
COLONNES = {
    2: "profil", 3: "frequence", 4: "canal",
    5: "prise_en_charge", 6: "resolution", 7: "communication", 8: "suivi",
    9: "salles_reunion", 10: "reseau", 11: "materiel", 12: "qualite_support",
    13: "satisfaction", 14: "reutilisation", 15: "commentaire",
}
# Colonnes d'identité (identifiant et nom) supprimées pour l'anonymisation
COLONNES_A_SUPPRIMER = [0, 1]

# Les 8 critères notés de 1 à 5
CRITERES = ["prise_en_charge", "resolution", "communication", "suivi",
            "salles_reunion", "reseau", "materiel", "qualite_support"]

# Intention de réutilisation (échelle de 1 à 4)
MAP_REUTILISATION = {
    "Non, certainement pas": 1, "Probablement pas": 2,
    "Probablement": 3, "Oui, certainement": 4,
}

# Variables explicatives autorisées pour la modélisation
FEATURES = ["profil", "frequence", "canal"] + CRITERES
# Colonnes qui ne doivent jamais servir de features (anti-fuite)
COLONNES_EXCLUES = ["satisfaction", "reutilisation", "cible", "commentaire"]

# Colonnes finales, dans l'ordre du CSV
COLONNES_FINALES = ["profil", "frequence", "canal"] + CRITERES + \
    ["satisfaction", "reutilisation", "commentaire", "cible"]


def charger(chemin: Path = SOURCE) -> pd.DataFrame:
    """Lit le fichier Excel brut (repli sur l'unique .xlsx de data/raw si le nom diffère)."""
    if not chemin.exists():
        candidats = list(chemin.parent.glob("*.xlsx"))
        if len(candidats) != 1:
            raise FileNotFoundError(f"Fichier source introuvable : {chemin}")
        chemin = candidats[0]
    return pd.read_excel(chemin)


def renommer_et_anonymiser(df: pd.DataFrame) -> pd.DataFrame:
    """Renomme les colonnes utiles (par position) et supprime les colonnes d'identité."""
    anciens = df.columns
    mapping = {anciens[i]: nouveau for i, nouveau in COLONNES.items()}
    a_supprimer = [anciens[i] for i in COLONNES_A_SUPPRIMER]
    df = df.rename(columns=mapping).drop(columns=a_supprimer)
    return df[COLONNES_FINALES[:-1]]


def encoder(df: pd.DataFrame) -> pd.DataFrame:
    """Transforme les réponses texte en nombres (« 4 - Satisfait » -> 4, réutilisation -> 1 à 4)."""
    df = df.copy()
    for col in CRITERES + ["satisfaction"]:
        df[col] = df[col].astype(str).str[0].astype(int)
    df["reutilisation"] = df["reutilisation"].map(MAP_REUTILISATION)
    return df


def valider(df: pd.DataFrame) -> pd.DataFrame:
    """Contrôle la qualité des données, lève ValueError en cas d'anomalie,
    et retourne le DataFrame sans doublon exact."""
    for col in CRITERES + ["satisfaction"]:
        if not df[col].between(1, 5).all():
            raise ValueError(f"Valeurs hors de l'échelle 1-5 dans la colonne « {col} »")
    if df["reutilisation"].isna().any():
        raise ValueError("« reutilisation » contient des valeurs non reconnues (NaN après mapping)")
    if not df["reutilisation"].between(1, 4).all():
        raise ValueError("Valeurs hors de l'échelle 1-4 dans la colonne « reutilisation »")
    manquantes = int(df.drop(columns="commentaire").isna().sum().sum())
    if manquantes:
        raise ValueError(f"{manquantes} valeur(s) manquante(s) hors « commentaire »")
    identite = [c for c in df.columns
                if any(m in str(c).lower() for m in ("nom", "mail", "date", "horodateur"))]
    if identite:
        raise ValueError(f"Colonne(s) d'identité restante(s) : {identite}")

    avant = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"Doublons exacts supprimés : {avant - len(df)}")
    return df


def creer_cible(df: pd.DataFrame) -> pd.DataFrame:
    """Cible binaire : 1 si satisfaction >= 4, sinon 0 (les neutres valent 0)."""
    df = df.copy()
    df["cible"] = (df["satisfaction"] >= 4).astype(int)
    return df


def main() -> None:
    df = charger()
    df = renommer_et_anonymiser(df)
    df = encoder(df)
    df = valider(df)
    df = creer_cible(df)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    df[COLONNES_FINALES].to_csv(SORTIE, index=False, encoding="utf-8-sig")
    print(f"Lignes : {len(df)} | Colonnes : {len(COLONNES_FINALES)}")
    print("Répartition de la cible (1 = satisfait) :")
    print(df["cible"].value_counts().to_string())
    print(f"Fichier enregistré : {SORTIE}")


if __name__ == "__main__":
    main()

import pandas as pd
import pytest

from src import prepare as p


def brut_synthetique() -> pd.DataFrame:
    """Petit DataFrame déjà renommé, avec réponses texte."""
    return pd.DataFrame({
        "profil": ["Développeur", "Technicien"],
        "frequence": ["Environ une fois par mois", "Chaque semaine"],
        "canal": ["Portail GLPI", "Téléphone / Teams"],
        **{c: ["4 - Satisfait", "2 - Insatisfait"] for c in p.CRITERES},
        "satisfaction": ["4 - Satisfait", "3 - Neutre"],
        "reutilisation": ["Oui, certainement", "Probablement pas"],
        "commentaire": [None, "ok"],
    })


def encode_synthetique() -> pd.DataFrame:
    return p.encoder(brut_synthetique())


def test_encodage_notes():
    df = encode_synthetique()
    assert df["satisfaction"].tolist() == [4, 3]
    assert df["prise_en_charge"].tolist() == [4, 2]


def test_mapping_reutilisation():
    df = encode_synthetique()
    assert df["reutilisation"].tolist() == [4, 2]


def test_creer_cible():
    df = pd.DataFrame({"satisfaction": [1, 3, 4, 5]})
    assert p.creer_cible(df)["cible"].tolist() == [0, 0, 1, 1]


def test_valider_note_hors_bornes():
    df = encode_synthetique()
    df.loc[0, "resolution"] = 6
    with pytest.raises(ValueError):
        p.valider(df)


def test_valider_reutilisation_non_mappee():
    df = encode_synthetique()
    df.loc[0, "reutilisation"] = float("nan")
    with pytest.raises(ValueError):
        p.valider(df)


def test_valider_supprime_doublon():
    df = encode_synthetique()
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    assert len(p.valider(df)) == 2


# --- Tests sur le CSV produit -------------------------------------------
@pytest.fixture(scope="module")
def csv():
    if not p.SORTIE.exists():
        pytest.skip("CSV absent : lancer src/prepare.py")
    return pd.read_csv(p.SORTIE, encoding="utf-8-sig")


def test_csv_colonnes(csv):
    assert list(csv.columns) == p.COLONNES_FINALES
    assert csv.shape[1] == 15


def test_csv_pas_de_nan_hors_commentaire(csv):
    assert csv.drop(columns="commentaire").isna().sum().sum() == 0


def test_csv_pas_de_doublon(csv):
    assert not csv.duplicated().any()


def test_csv_pas_d_arobase():
    if not p.SORTIE.exists():
        pytest.skip("CSV absent")
    assert "@" not in p.SORTIE.read_text(encoding="utf-8-sig")


def test_csv_cible_coherente(csv):
    assert (csv["cible"] == (csv["satisfaction"] >= 4).astype(int)).all()


def test_anti_fuite():
    assert set(p.FEATURES).isdisjoint(p.COLONNES_EXCLUES)
    for col in ("satisfaction", "reutilisation", "cible"):
        assert col not in p.FEATURES

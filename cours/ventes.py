"""Préparer les données DVF de Marseille et évaluer sur la dernière année."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
DONNEES = RACINE / "#10 - 2eme Projet - Ventes immobilières/df_marseille_dvf.csv"
DATE = "Date mutation"
PRIX = "Valeur fonciere"
SURFACE = "Surface reelle bati"
PIECES = "Nombre pieces principales"
LOTS = "Nombre de lots"
CATEGORIELLES = ["Type local", "Code postal"]
NUMERIQUES = [SURFACE, PIECES, LOTS, "annee", "mois", "jour"]
VARIABLES = NUMERIQUES + CATEGORIELLES
CHAMPS = [
    DATE,
    PRIX,
    SURFACE,
    PIECES,
    LOTS,
    *CATEGORIELLES,
    "Nature mutation",
    "Commune",
]


def lire(chemin=DONNEES):
    """Le fichier du cours utilise la barre verticale et des virgules décimales."""
    return pd.read_csv(
        chemin,
        sep="|",
        low_memory=False,
        # Garder les zéros initiaux et les codes de section comme NA.
        dtype={
            nom: str
            for nom in ("Code postal", "Prefixe de section", "Section", "No plan")
        },
        keep_default_na=False,
        na_values=[""],
    )


def nombre(colonne):
    texte = colonne.astype("string").str.strip().str.replace(",", ".", regex=False)
    return (
        pd.to_numeric(texte, errors="coerce")
        .astype(float)
        .replace([np.inf, -np.inf], np.nan)
    )


def preparer(source, *, retirer_groupes=True):
    """Ne pas confondre deux biens distincts de même prix et de même surface."""
    manquants = set(CHAMPS) - set(source)
    if manquants:
        raise ValueError(f"Colonnes DVF absentes : {', '.join(sorted(manquants))}")
    # Conserver toutes les colonnes pour le dédoublonnage, puis oublier l’adresse.
    parcelle = ["Prefixe de section", "Section", "No plan"]
    champs = CHAMPS + [c for c in parcelle if c in source]
    df = source.drop_duplicates().loc[:, champs].copy()
    df[DATE] = pd.to_datetime(df[DATE], format="%d/%m/%Y", errors="coerce")
    for nom in [PRIX, SURFACE, PIECES, LOTS]:
        df[nom] = nombre(df[nom])
    df["Code postal"] = (
        df["Code postal"]
        .astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
    )
    df["Code postal"] = df["Code postal"].where(
        df["Code postal"].str.fullmatch(r"\d{5}"), "inconnu"
    )
    df.loc[df[LOTS] < 0, LOTS] = np.nan

    masque = (
        df[DATE].notna()
        & df["Nature mutation"].eq("Vente")
        & df["Type local"].isin(["Maison", "Appartement"])
        & df[PRIX].between(0, 10_000_000, inclusive="neither")
        & (df[SURFACE] > 0)
        & df[PIECES].between(1, 20)
    )
    df = df.loc[masque].copy()
    # Une mutation peut porter sur plusieurs logements. Les montants répétés
    # à la même date sur une parcelle sont ambigus, même après dédoublonnage.
    if retirer_groupes and set(parcelle).issubset(df):
        cle = ["Commune", *parcelle, DATE, PRIX]
        connus = df[["Commune", "Section", "No plan"]].notna().all(axis=1)
        ambigus = connus & df.duplicated(cle, keep=False)
        df = df.loc[~ambigus].copy()
    df = df[CHAMPS].copy()
    df["annee"] = df[DATE].dt.year
    df["mois"] = df[DATE].dt.month
    df["jour"] = df[DATE].dt.day
    return df.sort_values(DATE, kind="stable").reset_index(drop=True)


def separer(df):
    if df["annee"].nunique() < 2:
        raise ValueError("Il faut au moins deux années de ventes exploitables.")
    derniere = df["annee"].max()
    return df.loc[df["annee"] < derniere].copy(), df.loc[df["annee"] == derniere].copy()


def foret():
    # L’extraction seule ne charge pas les bibliothèques de modélisation.
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import OneHotEncoder

    transformation = ColumnTransformer(
        [
            (
                "mesures",
                SimpleImputer(strategy="median", keep_empty_features=True),
                NUMERIQUES,
            ),
            ("categories", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
        ]
    )
    return make_pipeline(
        transformation,
        RandomForestRegressor(
            n_estimators=40, max_depth=10, min_samples_leaf=8, random_state=42, n_jobs=1
        ),
    )


def erreurs(observe, predit):
    from sklearn.metrics import mean_absolute_error, root_mean_squared_error

    return {
        "MAE (€)": mean_absolute_error(observe, predit),
        "RMSE (€)": root_mean_squared_error(observe, predit),
    }


def evaluer(apprentissage, test):
    if (
        apprentissage.empty
        or test.empty
        or apprentissage[DATE].max() >= test[DATE].min()
    ):
        raise ValueError(
            "Les ventes de test doivent être postérieures à l’apprentissage."
        )
    modele = foret()
    modele.fit(apprentissage[VARIABLES], apprentissage[PRIX])
    predictions = modele.predict(test[VARIABLES])
    reference = np.full(len(test), apprentissage[PRIX].median())
    scores = pd.DataFrame.from_dict(
        {
            "Médiane d’apprentissage": erreurs(test[PRIX], reference),
            "Forêt aléatoire": erreurs(test[PRIX], predictions),
        },
        orient="index",
    )
    return modele, predictions, scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "fichier",
        nargs="?",
        type=Path,
        default=DONNEES,
        help="fichier DVF local séparé par |",
    )
    args = parser.parse_args()
    try:
        source = lire(args.fichier)
        df = preparer(source)
        apprentissage, test = separer(df)
        _, _, scores = evaluer(apprentissage, test)
    except (OSError, ValueError) as erreur:
        parser.error(str(erreur))
    print(f"{len(df)} lignes gardées sur {len(source)}")
    print(
        f"{len(apprentissage)} pour apprendre et {len(test)} pour tester en {test['annee'].max()}"
    )
    print(scores.round(0).to_string())


if __name__ == "__main__":
    main()

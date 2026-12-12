"""Extraire les lignes de Marseille depuis des fichiers DVF historiques locaux."""

from pathlib import Path

import pandas as pd

COMMUNES = {"MARSEILLE 1ER"} | {f"MARSEILLE {n}EME" for n in range(2, 17)}


def extraire(fichiers, taille_bloc=50_000):
    """Écarter les autres communes bloc par bloc. Seul l’extrait reste en mémoire."""
    resultats = []
    for chemin in fichiers:
        with pd.read_csv(
            Path(chemin), sep="|", dtype=str, chunksize=taille_bloc
        ) as blocs:
            for bloc in blocs:
                if "Commune" not in bloc:
                    raise ValueError("Le fichier DVF doit contenir la colonne Commune.")
                commune = bloc["Commune"].str.strip().str.upper()
                marseille = bloc.loc[commune.isin(COMMUNES)]
                if not marseille.empty:
                    resultats.append(marseille.copy())
    if not resultats:
        raise ValueError(
            "Aucune ligne trouvée pour les seize arrondissements de Marseille."
        )
    return pd.concat(resultats, ignore_index=True)

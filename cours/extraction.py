"""Extraire les lignes de Marseille depuis des fichiers DVF historiques locaux."""

import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd

COMMUNES = {"MARSEILLE 1ER"} | {f"MARSEILLE {n}EME" for n in range(2, 17)}
AUCUNE_LIGNE = "Aucune ligne trouvée pour les seize arrondissements de Marseille."


def _blocs(fichiers, taille_bloc):
    if not isinstance(taille_bloc, int) or taille_bloc < 1:
        raise ValueError("La taille des blocs doit être un entier positif.")
    for chemin in fichiers:
        with pd.read_csv(
            Path(chemin),
            sep="|",
            dtype=str,
            # Préserver le code cadastral NA.
            keep_default_na=False,
            chunksize=taille_bloc,
        ) as blocs:
            for bloc in blocs:
                if "Commune" not in bloc:
                    raise ValueError("Le fichier DVF doit contenir la colonne Commune.")
                commune = bloc["Commune"].str.strip().str.upper()
                masque = commune.isin(COMMUNES)
                marseille = bloc.loc[masque].copy()
                marseille["Commune"] = commune.loc[masque]
                yield marseille


def extraire(fichiers, taille_bloc=50_000):
    """Retourner l’extrait complet en mémoire pour l’exploration du carnet."""
    resultats = [bloc for bloc in _blocs(fichiers, taille_bloc) if not bloc.empty]
    if not resultats:
        raise ValueError(AUCUNE_LIGNE)
    return pd.concat(resultats, ignore_index=True)


def extraire_vers_csv(fichiers, sortie, taille_bloc=50_000, *, champs=()):
    """Écrire par blocs et publier un nouveau CSV complet, sans écrasement."""
    sortie = Path(sortie)
    if sortie.exists() or sortie.is_symlink():
        raise FileExistsError(f"Le fichier de sortie existe déjà — {sortie}")
    sortie.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    colonnes = None
    temporaire = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=sortie.parent,
            prefix=".dvf-",
            delete=False,
        ) as flux:
            temporaire = Path(flux.name)
            for bloc in _blocs(fichiers, taille_bloc):
                if colonnes is None:
                    colonnes = list(bloc)
                    manquants = set(champs) - set(colonnes)
                    if manquants:
                        raise ValueError(
                            "Colonnes DVF absentes — " + ", ".join(sorted(manquants))
                        )
                elif set(bloc) != set(colonnes):
                    raise ValueError(
                        "Les fichiers DVF doivent avoir les mêmes colonnes."
                    )
                if bloc.empty:
                    continue
                bloc.to_csv(
                    flux, sep="|", index=False, header=total == 0, columns=colonnes
                )
                total += len(bloc)
            if not total:
                raise ValueError(AUCUNE_LIGNE)
            flux.flush()
            os.fsync(flux.fileno())
        # Le lien échoue si un autre processus a créé la destination depuis
        # le contrôle initial et préserve le fichier publié en premier.
        os.link(temporaire, sortie)
    finally:
        if temporaire is not None:
            temporaire.unlink(missing_ok=True)
    return total


def main():
    from .ventes import CHAMPS

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichiers", type=Path, nargs="+", help="sources DVF locales")
    parser.add_argument(
        "--sortie", type=Path, required=True, help="nouveau fichier CSV"
    )
    parser.add_argument(
        "--taille-bloc", type=int, default=50_000, help="lignes lues à la fois"
    )
    args = parser.parse_args()
    try:
        total = extraire_vers_csv(
            args.fichiers, args.sortie, args.taille_bloc, champs=CHAMPS
        )
    except (OSError, ValueError) as erreur:
        parser.error(str(erreur))
    print(f"{total} lignes enregistrées dans {args.sortie}")


if __name__ == "__main__":
    main()

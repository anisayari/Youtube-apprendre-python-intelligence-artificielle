import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from cours.extraction import extraire
from cours.ventes import (
    DATE,
    LOTS,
    PIECES,
    PRIX,
    SURFACE,
    VARIABLES,
    evaluer,
    lire,
    preparer,
    separer,
)


def ligne(**champs):
    valeurs = {
        DATE: "17/03/2018",
        PRIX: "123456,78",
        SURFACE: 54,
        PIECES: 3,
        LOTS: 1,
        "Nature mutation": "Vente",
        "Type local": "Appartement",
        "Code postal": "13001.0",
        "Commune": "MARSEILLE 1ER",
        "Prefixe de section": 1,
        "Section": "AB",
        "No plan": 5,
    }
    return {**valeurs, **champs}


class Preparation(unittest.TestCase):
    def test_dates_decimals_and_no_input_mutation(self):
        original = pd.DataFrame([ligne(), ligne(), ligne(**{"No plan": 6})])
        df = preparer(original)
        self.assertEqual(len(df), 2)
        self.assertEqual(original.loc[0, DATE], "17/03/2018")
        self.assertEqual(df.loc[0, ["annee", "mois", "jour"]].tolist(), [2018, 3, 17])
        self.assertAlmostEqual(df.loc[0, PRIX], 123456.78)
        self.assertEqual(df.loc[0, "Code postal"], "13001")
        self.assertNotIn("No plan", df)
        self.assertNotIn(PRIX, VARIABLES)

    def test_repeated_amount_for_same_parcel_is_ambiguous(self):
        source = pd.DataFrame(
            [ligne(), ligne(**{SURFACE: 65}), ligne(**{"No plan": 7})]
        )
        self.assertEqual(len(preparer(source, retirer_groupes=False)), 3)
        self.assertEqual(len(preparer(source)), 1)

    def test_invalid_rows_and_missing_fields(self):
        invalides = [
            {DATE: "31/02/2019"},
            {PRIX: "inf"},
            {PRIX: "-5"},
            {PRIX: "10000000"},
            {SURFACE: 0},
            {PIECES: 21},
            {"Nature mutation": "Echange"},
            {"Type local": "Dépendance"},
        ]
        df = preparer(pd.DataFrame([ligne(**champs) for champs in invalides]))
        self.assertTrue(df.empty)
        with self.assertRaisesRegex(ValueError, "Colonnes DVF"):
            preparer(pd.DataFrame({"n": [2]}))

    def test_future_year_unknown_categories_and_missing_lots(self):
        source = pd.DataFrame(
            [
                ligne(
                    **{
                        DATE: "15/01/2019",
                        PRIX: 300000,
                        "Code postal": "13016",
                        LOTS: np.nan,
                    }
                ),
                ligne(**{PRIX: 100000}),
                ligne(**{DATE: "01/02/2017", PRIX: 200000, LOTS: None}),
            ]
        )
        train, test = separer(preparer(source))
        self.assertEqual(train.annee.tolist(), [2017, 2018])
        self.assertEqual(test.annee.tolist(), [2019])
        modele, predictions, scores = evaluer(train, test)
        noms = list(modele[0].get_feature_names_out())
        self.assertFalse(any("13016" in nom for nom in noms))
        self.assertEqual(scores.iloc[0]["MAE (€)"], 150000)
        self.assertTrue(np.isfinite(predictions).all())
        with self.assertRaises(ValueError):
            evaluer(test, train)
        with self.assertRaises(ValueError):
            separer(test)

    def test_streaming_extraction_excludes_other_communes(self):
        frame = pd.DataFrame(
            [
                ligne(Commune=nom)
                for nom in [
                    "Marseille 1er",
                    "MARSEILLE 16EME ",
                    "MARSEILLE 17EME",
                    "MARSEILLE-EN-BEAUVAISIS",
                    None,
                ]
            ]
        )
        with TemporaryDirectory() as dossier:
            fichier = Path(dossier) / "dvf.txt"
            frame.to_csv(fichier, sep="|", index=False)
            self.assertEqual(len(lire(fichier)), 5)
            self.assertEqual(len(extraire([fichier], taille_bloc=1)), 2)
            with self.assertRaisesRegex(ValueError, "Aucune ligne"):
                extraire([])

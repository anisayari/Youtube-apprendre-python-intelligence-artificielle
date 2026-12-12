import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

import nbformat
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]


class Carnets(unittest.TestCase):
    def verifier_liens(self, chemin, texte):
        for lien in re.findall(r"\]\(([^)]+)\)", texte):
            cible = urlsplit(lien)
            if cible.scheme or not cible.path:
                continue
            fichier = chemin.parent / unquote(cible.path)
            self.assertTrue(fichier.exists(), f"{chemin.name} → {fichier}")

    def test_integrite_et_liens_locaux(self):
        guide = RACINE / "README.md"
        self.verifier_liens(guide, guide.read_text(encoding="utf-8"))
        chapitres = set()
        for chemin in RACINE.glob("#*/*.ipynb"):
            with self.subTest(carnet=chemin.name):
                carnet = nbformat.read(chemin, as_version=4)
                nbformat.validate(carnet)
                if chemin.name == "3_1er_Projet_Construire_un_Test_ADN.ipynb":
                    continue  # Archive Colab, hors parcours local.
                chapitres.add(int(chemin.parent.name.split()[0][1:]))
                for cellule in carnet.cells:
                    if cellule.cell_type == "markdown":
                        self.verifier_liens(chemin, cellule.source)
                    elif cellule.cell_type == "code":
                        compile(cellule.source, chemin.name, "exec")
                        self.assertNotIn("https://", cellule.source)
                        self.assertFalse(
                            any(
                                sortie.output_type == "error"
                                for sortie in cellule.outputs
                            )
                        )
        self.assertEqual(chapitres, set(range(1, 11)))

    def test_donnees_fictives_completes(self):
        df = pd.read_csv(RACINE / "donnees/prets.csv", parse_dates=["mois"])
        self.assertEqual(df.bibliotheque.nunique(), 4)
        self.assertEqual(df.mois.nunique(), 12)
        self.assertEqual(len(df), 48)
        self.assertFalse(df.duplicated(["mois", "bibliotheque"]).any())
        compteurs = df[["sur_place", "a_domicile", "numerique"]]
        self.assertTrue(compteurs.ge(0).all().all())
        self.assertEqual(compteurs.iloc[:4].sum(axis=1).tolist(), [252, 221, 245, 275])

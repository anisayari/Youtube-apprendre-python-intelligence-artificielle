import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

from cours.extraction import extraire, extraire_vers_csv
from cours.ventes import lire


class ExportLocal(unittest.TestCase):
    def setUp(self):
        dossier = TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.racine = Path(dossier.name)
        self.sortie = self.racine / "sorties" / "local.csv"
        self.premier = self.racine / "1.txt"
        self.premier.write_text(
            "Commune|Section|No plan|Note\nAUTRE|AB|1|hors zone\n"
            ' Marseille 1er |NA|0005|"lot | annexe"\n',
            encoding="utf-8",
        )
        self.second = self.racine / "2.txt"
        self.second.write_text(
            'Section|No plan|Note|Commune\nAB|0009|"une\ndeux"|Marseille 16eme\n',
            encoding="utf-8",
        )

    def test_orders_columns_and_preserves_codes_across_chunks(self):
        sources = [self.premier, self.second]
        nombre = extraire_vers_csv(sources, self.sortie, taille_bloc=1)
        self.assertEqual(nombre, 2)
        attendu = extraire(sources, taille_bloc=1)
        resultat = lire(self.sortie)
        pd.testing.assert_frame_equal(resultat, attendu)
        self.assertEqual(
            resultat["Commune"].tolist(), ["MARSEILLE 1ER", "MARSEILLE 16EME"]
        )
        self.assertEqual(resultat["Section"].tolist(), ["NA", "AB"])
        self.assertEqual(resultat["No plan"].tolist(), ["0005", "0009"])
        self.assertEqual(resultat["Note"].tolist(), ["lot | annexe", "une\ndeux"])
        if os.name == "posix":
            self.assertEqual(self.sortie.stat().st_mode & 0o077, 0)

    def test_missing_columns_empty_or_different_sources_publish_nothing(self):
        self.second.write_text("Commune|Section\nAUTRE|XY\n", encoding="utf-8")
        for sources, champs in [
            ([], []),
            ([self.second], []),
            ([self.second], ["No plan"]),
            ([self.premier, self.second], []),
        ]:
            with (
                self.subTest(sources=sources, champs=champs),
                self.assertRaises(ValueError),
            ):
                extraire_vers_csv(sources, self.sortie, champs=champs)
            self.assertEqual(list(self.sortie.parent.iterdir()), [])
        with self.assertRaises(ValueError):
            extraire_vers_csv([self.premier], self.sortie, taille_bloc=0)

    def test_failed_flush_removes_temporary_file_and_allows_retry(self):
        with (
            patch("cours.extraction.os.fsync", side_effect=OSError),
            self.assertRaises(OSError),
        ):
            extraire_vers_csv([self.premier], self.sortie)
        self.assertEqual(list(self.sortie.parent.iterdir()), [])
        self.assertEqual(extraire_vers_csv([self.premier], self.sortie), 1)

    def test_simultaneous_publication_preserves_the_other_export(self):
        link = os.link

        def concurrent(source, destination):
            destination.write_bytes(b"other")
            link(source, destination)

        with (
            patch("cours.extraction.os.link", concurrent),
            self.assertRaises(FileExistsError),
        ):
            extraire_vers_csv([self.premier], self.sortie)
        self.assertEqual(self.sortie.read_bytes(), b"other")
        self.assertEqual(list(self.sortie.parent.iterdir()), [self.sortie])

    def test_cannot_overwrite_input(self):
        original = self.premier.read_bytes()
        with self.assertRaises(FileExistsError):
            extraire_vers_csv([self.premier], self.premier)
        self.assertEqual(self.premier.read_bytes(), original)

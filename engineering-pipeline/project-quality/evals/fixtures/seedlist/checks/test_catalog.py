import unittest
from pathlib import Path

from seedlist.catalog import available_names


class CatalogTests(unittest.TestCase):
    def test_available_names(self) -> None:
        sample_path = Path(__file__).with_name("sample.txt")
        names = tuple(sample_path.read_text(encoding="utf-8").splitlines())
        self.assertEqual(available_names(names), ("Basil", "Pea"))

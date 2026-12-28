import unittest

from text_tools import slugify


class SlugifyTest(unittest.TestCase):
    def test_single_space(self) -> None:
        self.assertEqual(slugify("North Region"), "north-region")

    def test_several_spaces(self) -> None:
        self.assertEqual(slugify("North   Region"), "north-region")


if __name__ == "__main__":
    unittest.main()

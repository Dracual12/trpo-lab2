import unittest

from calculations import diagonal


class DiagonalTests(unittest.TestCase):
    def test_three_four(self):
        self.assertEqual(diagonal(3, 4), 5.0)

    def test_square(self):
        self.assertAlmostEqual(diagonal(1, 1), 2**0.5)

    def test_invalid_sides(self):
        for width, height in [(0, 3), (-1, 3), (3, 0), (3, -1)]:
            with self.subTest(width=width, height=height):
                with self.assertRaises(ValueError):
                    diagonal(width, height)

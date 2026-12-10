import unittest

from calculations import area, perimeter, is_square, is_valid
from figures import square_area, square_perimeter, cube_volume, cube_surface


class CalculationTests(unittest.TestCase):
    def test_rectangle(self):
        self.assertEqual(area(4, 3), 12)
        self.assertEqual(perimeter(4, 3), 14)

    def test_square(self):
        self.assertTrue(is_square(3, 3))
        self.assertFalse(is_square(3, 4))
        self.assertEqual(square_area(3), 9)
        self.assertEqual(square_perimeter(3), 12)

    def test_positive_sides(self):
        self.assertTrue(is_valid(4, 3))
        self.assertFalse(is_valid(0, 3))
        self.assertFalse(is_valid(-1, 3))

    def test_cube(self):
        self.assertEqual(cube_volume(3), 27)
        self.assertEqual(cube_surface(3), 54)


if __name__ == "__main__":
    unittest.main()

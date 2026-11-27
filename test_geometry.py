"""Unit tests for the pure geometry calculation engine (geometry.py)."""

import math
import unittest

import geometry


class TestGeometry(unittest.TestCase):
    def test_cube(self) -> None:
        res = geometry.calc_cube(3.0)
        self.assertAlmostEqual(res.volume, 27.0)
        self.assertAlmostEqual(res.surface_area, 54.0)

    def test_cuboid(self) -> None:
        res = geometry.calc_cuboid(2.0, 3.0, 4.0)
        self.assertAlmostEqual(res.volume, 24.0)
        self.assertAlmostEqual(res.surface_area, 52.0)

    def test_sphere(self) -> None:
        res = geometry.calc_sphere(3.0)
        self.assertAlmostEqual(res.volume, 36.0 * math.pi)
        self.assertAlmostEqual(res.surface_area, 36.0 * math.pi)

    def test_cylinder(self) -> None:
        res = geometry.calc_cylinder(2.0, 5.0)
        self.assertAlmostEqual(res.volume, 20.0 * math.pi)
        self.assertAlmostEqual(res.surface_area, 28.0 * math.pi)

    def test_cone(self) -> None:
        res = geometry.calc_cone(3.0, 4.0)
        self.assertAlmostEqual(res.volume, 12.0 * math.pi)
        self.assertAlmostEqual(res.surface_area, 24.0 * math.pi)

    def test_square_pyramid(self) -> None:
        # Base a=6 -> apothem=3, h=4 -> slant=5, V=48, O=36 + 4*(0.5*6*5)=96
        res = geometry.calc_pyramid(h=4.0, sides=[6.0, 6.0, 6.0, 6.0])
        self.assertAlmostEqual(res.volume, 48.0)
        self.assertAlmostEqual(res.surface_area, 96.0)

    def test_irregular_triangle_pyramid(self) -> None:
        # 3-4-5 right triangle: area = 6, V = 6 * 9 / 3 = 18
        res = geometry.calc_pyramid(h=9.0, sides=[3.0, 4.0, 5.0])
        self.assertAlmostEqual(res.volume, 18.0)
        self.assertGreater(res.surface_area, 6.0)

    def test_right_triangular_prism(self) -> None:
        # Equilateral triangle side 4: area = 4*sqrt(3), h=10
        res = geometry.calc_prism(l=10.0, sides=[4.0, 4.0, 4.0], angle_deg=90.0)
        expected_base = 4.0 * math.sqrt(3.0)
        self.assertAlmostEqual(res.volume, expected_base * 10.0)
        self.assertAlmostEqual(res.surface_area, 2.0 * expected_base + 120.0)

    def test_oblique_prism(self) -> None:
        # Square base 4x4 (area=16), l=10, angle=30° -> height=5, V=80
        res = geometry.calc_prism(l=10.0, sides=[4.0, 4.0, 4.0, 4.0], angle_deg=30.0)
        self.assertAlmostEqual(res.volume, 80.0)
        self.assertGreater(res.surface_area, 32.0)

    def test_volume_to_liters(self) -> None:
        self.assertAlmostEqual(geometry.volume_to_liters(1.0, "dm"), 1.0)
        self.assertAlmostEqual(geometry.volume_to_liters(1000.0, "cm"), 1.0)
        self.assertAlmostEqual(geometry.volume_to_liters(1_000_000.0, "mm"), 1.0)
        self.assertAlmostEqual(geometry.volume_to_liters(1.0, "m"), 1000.0)
        val, unit = geometry.format_capacity(0.25)
        self.assertAlmostEqual(val, 250.0)
        self.assertEqual(unit, "mL")

    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            geometry.calc_cube(0)
        with self.assertRaises(ValueError):
            geometry.calc_sphere(-2)
        with self.assertRaises(ValueError):
            # Fails triangle inequality (1 + 2 <= 5)
            geometry.calc_prism(l=5.0, sides=[1.0, 2.0, 5.0])
        with self.assertRaises(ValueError):
            geometry.calc_prism(l=5.0, sides=[3.0, 3.0, 3.0], angle_deg=0.0)


if __name__ == "__main__":
    unittest.main()

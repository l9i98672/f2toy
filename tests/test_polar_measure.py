"""Tests for the vector-valued radial cost measure on polar curves."""

import math
import unittest

from f2toy import PolarCostMeasure


class TestPolarCostMeasure(unittest.TestCase):
    def test_unit_circle(self):
        measure = PolarCostMeasure(lambda t: 1.0, 0.0, 2 * math.pi)
        self.assertAlmostEqual(measure.point_total(), 1.0, places=10)
        self.assertAlmostEqual(measure.circle_total(), math.pi, places=10)
        self.assertAlmostEqual(
            measure.vector_total()[1], math.pi * measure.vector_total()[0], places=10
        )
        self.assertEqual(measure.vector_density(0.0), (1.0, math.pi))
        self.assertEqual(measure.circle_density(0.0), math.pi)
        self.assertEqual(measure.point_measure(0.0, 0.0), 0.0)
        self.assertEqual(measure.circle_measure(0.0, 0.0), 0.0)
        raw = PolarCostMeasure(
            lambda t: 1.0, 0.0, 2 * math.pi, normalized=False
        )
        self.assertAlmostEqual(raw.point_total(), 2 * math.pi, places=10)
        self.assertAlmostEqual(raw.circle_total(), 2 * math.pi**2, places=10)

    def test_shifted_circle_through_origin(self):
        measure = PolarCostMeasure(
            lambda t: 2 * math.cos(t), -math.pi / 2, math.pi / 2
        )
        self.assertAlmostEqual(measure.point_total(), 4 / math.pi, places=8)
        self.assertAlmostEqual(measure.circle_total(), 4.0, places=8)
        # Additivity on a split interval.
        left = measure.point_measure(-math.pi / 2, 0.0)
        right = measure.point_measure(0.0, math.pi / 2)
        self.assertAlmostEqual(left + right, measure.point_total(), places=8)

    def test_ellipse_focus_at_origin(self):
        a, e = 1.0, 0.6
        b = a * math.sqrt(1 - e * e)
        ell = a * (1 - e * e)
        measure = PolarCostMeasure(
            lambda t: ell / (1 + e * math.cos(t)), 0.0, 2 * math.pi
        )
        self.assertAlmostEqual(measure.point_total(), b, places=8)
        self.assertAlmostEqual(measure.circle_total(), math.pi * b, places=8)
        raw = PolarCostMeasure(
            lambda t: ell / (1 + e * math.cos(t)),
            0.0,
            2 * math.pi,
            normalized=False,
        )
        self.assertAlmostEqual(raw.point_total(), 2 * math.pi * b, places=7)

    def test_cardioid_and_label_size(self):
        cardioid = PolarCostMeasure(
            lambda t: 1 + math.cos(t), 0.0, 2 * math.pi
        )
        self.assertAlmostEqual(cardioid.point_total(), 1.0, places=8)
        self.assertAlmostEqual(cardioid.circle_total(), math.pi, places=8)
        four = PolarCostMeasure(lambda t: 1.0, 0.0, 2 * math.pi, q=4)
        self.assertAlmostEqual(four.point_total(), 2.0, places=10)
        self.assertAlmostEqual(four.circle_total(), 2 * math.pi, places=10)
        no_info = PolarCostMeasure(lambda t: 1.0, 0.0, 2 * math.pi, q=1)
        self.assertEqual(no_info.vector_total(), (0.0, 0.0))

    def test_mean_radius_area_inequality(self):
        # r(theta) = 1 + 0.5 cos(theta): mean radius = 1,
        # area = (1/2) integral r^2 = 9*pi/8.
        curve = PolarCostMeasure(
            lambda t: 1 + 0.5 * math.cos(t), 0.0, 2 * math.pi
        )
        mean_radius = curve.point_total()
        area = 9 * math.pi / 8
        self.assertAlmostEqual(mean_radius, 1.0, places=9)
        self.assertLessEqual(mean_radius**2, area / math.pi + 1e-12)
        # Equality is attained for the unit circle.
        circle = PolarCostMeasure(lambda t: 1.0, 0.0, 2 * math.pi)
        self.assertAlmostEqual(
            circle.point_total() ** 2, math.pi / math.pi, places=10
        )
        self.assertAlmostEqual(
            circle.point_total() ** 2 - 1.0, 0.0, places=10
        )

    def test_truncated_parabola_integral_formula(self):
        delta = 0.1
        parabola = PolarCostMeasure(
            lambda t: 1.0 / (1 + math.cos(t)),
            -math.pi + delta,
            math.pi - delta,
            normalized=False,
            quadrature_n=4096,
        )
        exact = 2.0 / math.tan(delta / 2)
        self.assertAlmostEqual(parabola.point_total(), exact, places=5)
        self.assertGreater(parabola.point_total(), 39.9)

    def test_shifted_circle_average(self):
        a = 1.5
        circle = PolarCostMeasure(
            lambda t: 2 * a * math.cos(t),
            -math.pi / 2,
            math.pi / 2,
        )
        self.assertAlmostEqual(circle.point_total(), 4 * a / math.pi, places=8)
        self.assertAlmostEqual(circle.circle_total(), 4 * a, places=8)
        self.assertAlmostEqual(
            circle.circle_total(), math.pi * circle.point_total(), places=8
        )

    def test_validation(self):
        with self.assertRaises(ValueError):
            PolarCostMeasure(lambda t: 1.0, 0.0, 1.0, q=0)
        with self.assertRaises(ValueError):
            PolarCostMeasure(lambda t: 1.0, 1.0, 1.0)
        with self.assertRaises(ValueError):
            PolarCostMeasure(lambda t: 1.0, 0.0, 1.0, quadrature_n=1)
        measure = PolarCostMeasure(lambda t: 1.0, 0.0, 1.0)
        with self.assertRaises(ValueError):
            measure.radius(-0.1)
        with self.assertRaises(ValueError):
            measure.point_measure(-0.1, 0.5)
        with self.assertRaises(ValueError):
            measure.point_measure(0.5, 0.2)
        negative = PolarCostMeasure(lambda t: -1.0, 0.0, 1.0)
        with self.assertRaises(ValueError):
            negative.point_total()

    def test_truncated_unbounded_branches(self):
        # The full parabola is infinite; truncations should grow.
        def parabola(delta):
            return PolarCostMeasure(
                lambda t: 1 / (1 + math.cos(t)),
                -math.pi + delta,
                math.pi - delta,
            )

        small = parabola(0.2).point_total()
        large = parabola(0.02).point_total()
        self.assertGreater(large, small)

        # Hyperbola branch: r = 1/(1 + 2 cos theta), theta in (-pi/3, pi/3).
        def hyperbola(delta):
            theta0 = math.acos(-0.5)
            return PolarCostMeasure(
                lambda t: 1 / (1 + 2 * math.cos(t)),
                -theta0 + delta,
                theta0 - delta,
            )

        self.assertGreater(
            hyperbola(0.02).point_total(), hyperbola(0.2).point_total()
        )


if __name__ == "__main__":
    unittest.main()

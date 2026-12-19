"""Tests for the vector-valued radial cost measure on polar curves."""

import math
import unittest

from f2toy import PolarCostMeasure


def _legendre_nodes_weights(order):
    """Nodes and weights of Gauss-Legendre quadrature on [-1, 1]."""
    nodes = []
    weights = []
    for k in range(1, order + 1):
        x = math.cos(math.pi * (k - 0.25) / (order + 0.5))
        derivative = 1.0
        for _ in range(100):
            p_prev, p_curr = 1.0, x
            for j in range(2, order + 1):
                p_prev, p_curr = (
                    p_curr,
                    ((2 * j - 1) * x * p_curr - (j - 1) * p_prev) / j,
                )
            derivative = order * (x * p_curr - p_prev) / (x * x - 1.0)
            step = p_curr / derivative
            x -= step
            if abs(step) < 1e-15:
                break
        nodes.append(x)
        weights.append(2.0 / ((1.0 - x * x) * derivative * derivative))
    return nodes, weights


def _composite_gauss_legendre(fn, a, b, panels=16, order=24):
    """Independent high-order integrator used only as a test oracle."""
    nodes, weights = _legendre_nodes_weights(order)
    total = 0.0
    width = (b - a) / panels
    for k in range(panels):
        mid = a + (k + 0.5) * width
        half = 0.5 * width
        for x, w in zip(nodes, weights):
            total += w * fn(mid + half * x)
    return total * 0.5 * width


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


class TestPolarArcLengthMeasure(unittest.TestCase):
    def test_default_measure_matches_angle_mode(self):
        def radial(t):
            return 1.0 + 0.5 * math.cos(t)

        default = PolarCostMeasure(radial, 0.0, 2 * math.pi, normalized=False)
        explicit = PolarCostMeasure(
            radial, 0.0, 2 * math.pi, normalized=False, measure="angle"
        )
        self.assertEqual(default.measure, "angle")
        self.assertEqual(explicit.measure, "angle")
        self.assertEqual(default.point_total(), explicit.point_total())
        self.assertEqual(default.circle_total(), explicit.circle_total())
        self.assertEqual(default.vector_total(), explicit.vector_total())

    def test_angle_mode_uses_only_the_angular_nodes(self):
        calls = []

        def radial(t):
            calls.append(t)
            return 1.0 + 0.25 * t - 0.5 * t * t + 0.125 * t * t * t

        measure = PolarCostMeasure(radial, 0.0, 1.0, quadrature_n=16)
        calls.clear()
        # Simpson is exact for this cubic; 16 intervals use 17 nodes.
        value = measure.point_total()
        self.assertEqual(len(calls), 17)
        self.assertAlmostEqual(value, 95.0 / 96.0, places=13)

    def test_supplied_radial_prime_is_used(self):
        # An intentionally non-geometric prime: r = 1 but r' = 1, so ds = sqrt(2) dtheta.
        measure = PolarCostMeasure(
            lambda t: 1.0,
            0.0,
            2 * math.pi,
            measure="arc_length",
            normalized=False,
            radial_prime=lambda t: 1.0,
        )
        expected = 2 * math.pi * math.sqrt(2.0)
        self.assertAlmostEqual(measure.radial_derivative(0.4), 1.0, places=14)
        self.assertAlmostEqual(measure.arc_length_density(0.4), math.sqrt(2.0), places=14)
        self.assertAlmostEqual(measure.arc_length(), expected, places=10)
        self.assertAlmostEqual(measure.point_total(), expected, places=10)
        self.assertAlmostEqual(
            measure.circle_total(), math.pi * expected, places=10
        )

    def test_unit_circle_arc_length(self):
        def zero_prime(t):
            return 0.0

        for prime in (zero_prime, None):
            measure = PolarCostMeasure(
                lambda t: 1.0,
                0.0,
                2 * math.pi,
                measure="arc_length",
                radial_prime=prime,
            )
            self.assertAlmostEqual(measure.arc_length(), 2 * math.pi, places=11)
            self.assertAlmostEqual(measure.arc_length_density(0.7), 1.0, places=11)
            self.assertAlmostEqual(measure.point_total(), 1.0, places=9)
            self.assertAlmostEqual(measure.circle_total(), math.pi, places=9)
            self.assertAlmostEqual(measure.vector_total()[1], math.pi, places=9)
            # Normalized by the total arc length 2*pi, not by the arc of [a, b].
            self.assertAlmostEqual(
                measure.point_measure(0.0, math.pi / 2), 0.25, places=11
            )
            self.assertAlmostEqual(
                measure.point_measure(math.pi / 2, 2 * math.pi), 0.75, places=11
            )
            self.assertEqual(measure.point_measure(1.0, 1.0), 0.0)
            self.assertEqual(measure.circle_measure(1.0, 1.0), 0.0)
            # The public densities stay angular densities in arc-length mode.
            self.assertEqual(measure.point_density(0.0), 1.0)
            self.assertEqual(measure.circle_density(0.0), math.pi)
            self.assertEqual(measure.vector_density(0.0), (1.0, math.pi))

        raw = PolarCostMeasure(
            lambda t: 1.0,
            0.0,
            2 * math.pi,
            measure="arc_length",
            normalized=False,
        )
        self.assertAlmostEqual(raw.point_total(), 2 * math.pi, places=9)
        self.assertAlmostEqual(raw.circle_total(), 2 * math.pi**2, places=9)
        self.assertAlmostEqual(
            raw.point_measure(0.0, math.pi / 2), math.pi / 2, places=11
        )

    def test_constant_radius_and_boundary_stencils(self):
        radius = 2.5
        for prime in (lambda t: 0.0, None):
            measure = PolarCostMeasure(
                lambda t: radius,
                -1.0,
                3.0,
                measure="arc_length",
                radial_prime=prime,
            )
            length = radius * 4.0
            self.assertAlmostEqual(measure.arc_length(), length, places=9)
            self.assertAlmostEqual(measure.point_total(), radius, places=9)
            self.assertAlmostEqual(measure.circle_total(), math.pi * radius, places=9)
            # Intervals touching both domain endpoints exercise the one-sided stencils.
            self.assertAlmostEqual(
                measure.point_measure(-1.0, -0.999),
                radius * radius * 0.001 / length,
                places=11,
            )
            self.assertAlmostEqual(
                measure.point_measure(2.999, 3.0),
                radius * radius * 0.001 / length,
                places=11,
            )
            raw = PolarCostMeasure(
                lambda t: radius,
                -1.0,
                3.0,
                measure="arc_length",
                normalized=False,
                radial_prime=prime,
            )
            self.assertAlmostEqual(raw.point_total(), radius * length, places=8)
            self.assertAlmostEqual(raw.vector_total()[1], math.pi * radius * length, places=8)

    def test_shifted_circle_arc_length_with_negative_derivative(self):
        a = 1.5

        def radial(t):
            return 2 * a * math.cos(t)

        def prime(t):
            return -2 * a * math.sin(t)

        lo, hi = -math.pi / 2, math.pi / 2
        expected_length = 2 * math.pi * a
        expected_raw_point = 8 * a * a
        for prime_fn in (prime, None):
            raw = PolarCostMeasure(
                radial,
                lo,
                hi,
                measure="arc_length",
                normalized=False,
                radial_prime=prime_fn,
            )
            normalized = PolarCostMeasure(
                radial,
                lo,
                hi,
                measure="arc_length",
                radial_prime=prime_fn,
                q=4,
            )
            self.assertAlmostEqual(raw.arc_length(), expected_length, places=9)
            self.assertAlmostEqual(
                raw.point_total(), expected_raw_point, places=8
            )
            self.assertAlmostEqual(
                raw.circle_total(), math.pi * expected_raw_point, places=8
            )
            self.assertAlmostEqual(
                normalized.arc_length(), expected_length, places=9
            )
            # q = 4 gives bits = 2 and doubles the one-bit values.
            self.assertAlmostEqual(
                normalized.point_total(),
                2 * expected_raw_point / expected_length,
                places=8,
            )
            self.assertAlmostEqual(
                normalized.circle_total(),
                math.pi * 2 * expected_raw_point / expected_length,
                places=8,
            )
            # r' is negative for theta > 0; that is allowed.
            self.assertAlmostEqual(
                raw.radial_derivative(0.4), -2 * a * math.sin(0.4), places=8
            )
            self.assertAlmostEqual(raw.arc_length_density(0.3), 2 * a, places=8)
            left = raw.point_measure(lo, 0.0)
            right = raw.point_measure(0.0, hi)
            self.assertAlmostEqual(left + right, raw.point_total(), places=9)
            self.assertGreater(left, right)  # cos is larger on [-pi/2, 0]

    def test_archimedean_spiral_raw_and_normalized(self):
        top = 2 * math.pi

        def radial(t):
            return t

        def prime(t):
            return 1.0

        length = 0.5 * (top * math.hypot(top, 1.0) + math.asinh(top))
        weighted = ((top * top + 1.0) ** 1.5 - 1.0) / 3.0
        for prime_fn in (prime, None):
            raw = PolarCostMeasure(
                radial,
                0.0,
                top,
                measure="arc_length",
                normalized=False,
                radial_prime=prime_fn,
            )
            normalized = PolarCostMeasure(
                radial,
                0.0,
                top,
                measure="arc_length",
                radial_prime=prime_fn,
            )
            self.assertAlmostEqual(raw.arc_length(), length, places=9)
            self.assertAlmostEqual(normalized.arc_length(), length, places=9)
            self.assertAlmostEqual(raw.point_total(), weighted, places=8)
            self.assertAlmostEqual(
                normalized.point_total(), weighted / length, places=9
            )
            self.assertAlmostEqual(
                normalized.circle_total(), math.pi * weighted / length, places=9
            )
            self.assertAlmostEqual(
                normalized.point_total() * length, raw.point_total(), places=9
            )
            # Raw and normalized measures on a subinterval use the same ds weight;
            # only the divisor L (the full-domain arc length) changes.
            sub_raw = raw.point_measure(0.0, 2.0)
            sub_normalized = normalized.point_measure(0.0, 2.0)
            self.assertAlmostEqual(sub_normalized, sub_raw / length, places=10)
            self.assertNotAlmostEqual(
                sub_normalized,
                sub_raw / normalized.arc_length(0.0, 2.0),
                places=2,
            )
            self.assertAlmostEqual(
                normalized.point_measure(0.0, 2.0)
                + normalized.point_measure(2.0, top),
                normalized.point_total(),
                places=10,
            )
            self.assertAlmostEqual(
                raw.point_measure(0.0, 2.0) + raw.point_measure(2.0, top),
                raw.point_total(),
                places=9,
            )

    def test_cardioid_arc_length(self):
        def radial(t):
            return 1.0 + math.cos(t)

        def prime(t):
            return -math.sin(t)

        for prime_fn in (prime, None):
            raw = PolarCostMeasure(
                radial,
                0.0,
                2 * math.pi,
                measure="arc_length",
                normalized=False,
                radial_prime=prime_fn,
            )
            normalized = PolarCostMeasure(
                radial,
                0.0,
                2 * math.pi,
                measure="arc_length",
                radial_prime=prime_fn,
            )
            # Perimeter 8; integral of r ds is 32/3.
            self.assertAlmostEqual(raw.arc_length(), 8.0, places=8)
            self.assertAlmostEqual(raw.point_total(), 32.0 / 3.0, places=8)
            self.assertAlmostEqual(normalized.point_total(), 4.0 / 3.0, places=8)
            self.assertAlmostEqual(
                normalized.circle_total(), 4.0 * math.pi / 3.0, places=8
            )

    def test_ellipse_against_independent_quadrature(self):
        a, e = 1.0, 0.6
        b = a * math.sqrt(1 - e * e)
        ell = a * (1 - e * e)

        def radial(t):
            return ell / (1 + e * math.cos(t))

        def prime(t):
            return ell * e * math.sin(t) / (1 + e * math.cos(t)) ** 2

        def speed(t):
            return math.hypot(radial(t), prime(t))

        length_ref = _composite_gauss_legendre(speed, 0.0, 2 * math.pi)
        weighted_ref = _composite_gauss_legendre(
            lambda t: radial(t) * speed(t), 0.0, 2 * math.pi
        )
        # Perimeter = 4 a E(e), with E(0.6) ~ 1.418083394448724.
        self.assertAlmostEqual(length_ref, 4 * a * 1.418083394448725, places=8)
        for prime_fn in (prime, None):
            raw = PolarCostMeasure(
                radial,
                0.0,
                2 * math.pi,
                measure="arc_length",
                normalized=False,
                radial_prime=prime_fn,
            )
            normalized = PolarCostMeasure(
                radial,
                0.0,
                2 * math.pi,
                measure="arc_length",
                radial_prime=prime_fn,
            )
            self.assertAlmostEqual(normalized.arc_length(), length_ref, places=8)
            self.assertAlmostEqual(raw.arc_length(), length_ref, places=8)
            self.assertAlmostEqual(raw.point_total(), weighted_ref, places=8)
            self.assertAlmostEqual(
                normalized.point_total(), weighted_ref / length_ref, places=8
            )
            self.assertAlmostEqual(
                normalized.circle_total(),
                math.pi * weighted_ref / length_ref,
                places=8,
            )
            self.assertAlmostEqual(
                raw.circle_total(), math.pi * weighted_ref, places=8
            )
            # Arc-length mean of r on an ellipse equals the semi-major axis a,
            # whereas the angle-normalized value is the semi-minor axis b.
            self.assertAlmostEqual(normalized.point_total(), a, places=8)
            self.assertNotAlmostEqual(normalized.point_total(), b, places=2)
            quarters = [
                normalized.point_measure(k * math.pi / 2, (k + 1) * math.pi / 2)
                for k in range(4)
            ]
            self.assertAlmostEqual(sum(quarters), normalized.point_total(), places=10)

    def test_arc_length_validation(self):
        def radial(t):
            return 1.0

        for bad_measure in ("arc", "length", "ANGLE", "Arc_Length", ""):
            with self.assertRaises(ValueError):
                PolarCostMeasure(radial, 0.0, 1.0, measure=bad_measure)
        with self.assertRaises(ValueError):
            PolarCostMeasure(radial, 0.0, 1.0, measure=None)  # type: ignore[arg-type]

        # radial_prime must be callable, and only belongs to arc-length mode.
        with self.assertRaises(TypeError):
            PolarCostMeasure(
                radial, 0.0, 1.0, measure="arc_length", radial_prime=0.0  # type: ignore[arg-type]
            )
        with self.assertRaises(TypeError):
            PolarCostMeasure(radial, 0.0, 1.0, radial_prime="d/dtheta")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            PolarCostMeasure(radial, 0.0, 1.0, radial_prime=lambda t: 0.0)
        ok = PolarCostMeasure(
            radial, 0.0, 1.0, measure="arc_length", radial_prime=None
        )
        self.assertEqual(ok.measure, "arc_length")
        self.assertIsNone(ok.radial_prime)

        # Non-finite domain endpoints.
        with self.assertRaises(ValueError):
            PolarCostMeasure(radial, float("nan"), 1.0)
        with self.assertRaises(ValueError):
            PolarCostMeasure(radial, 0.0, float("inf"))
        with self.assertRaises(ValueError):
            PolarCostMeasure(radial, float("-inf"), 1.0)

        # Invalid derivatives.
        for bad_prime in (
            lambda t: float("nan"),
            lambda t: float("inf"),
            lambda t: float("-inf"),
        ):
            measure = PolarCostMeasure(
                radial, 0.0, 1.0, measure="arc_length", radial_prime=bad_prime
            )
            with self.assertRaises(ValueError):
                measure.point_total()
            with self.assertRaises(ValueError):
                measure.arc_length()

        # A negative radius is invalid in both modes, including at stencil points.
        negative = PolarCostMeasure(
            lambda t: -1.0, 0.0, 1.0, measure="arc_length"
        )
        with self.assertRaises(ValueError):
            negative.point_total()
        with self.assertRaises(ValueError):
            negative.arc_length_density(0.5)
        negative_angle = PolarCostMeasure(lambda t: -1.0, 0.0, 1.0)
        with self.assertRaises(ValueError):
            negative_angle.point_total()

        measure = PolarCostMeasure(
            radial, 0.0, 1.0, measure="arc_length", normalized=False
        )
        with self.assertRaises(ValueError):
            measure.radius(-0.1)
        with self.assertRaises(ValueError):
            measure.radius(1.1)
        with self.assertRaises(ValueError):
            measure.radius(float("nan"))
        with self.assertRaises(ValueError):
            measure.radial_derivative(-0.1)
        with self.assertRaises(ValueError):
            measure.radial_derivative(1.1)
        with self.assertRaises(ValueError):
            measure.radial_derivative(float("nan"))
        with self.assertRaises(ValueError):
            measure.arc_length_density(-0.1)
        with self.assertRaises(ValueError):
            measure.arc_length_density(1.1)
        with self.assertRaises(ValueError):
            measure.point_measure(-0.1, 0.5)
        with self.assertRaises(ValueError):
            measure.point_measure(0.5, 0.2)
        with self.assertRaises(ValueError):
            measure.point_measure(float("nan"), 0.5)
        with self.assertRaises(ValueError):
            measure.point_measure(0.0, float("inf"))
        with self.assertRaises(ValueError):
            measure.circle_measure(0.5, 1.1)
        with self.assertRaises(ValueError):
            measure.vector_measure(1.0, 0.0)
        with self.assertRaises(ValueError):
            measure.arc_length(0.5, 1.1)
        with self.assertRaises(ValueError):
            measure.arc_length(1.0, 0.0)
        with self.assertRaises(ValueError):
            measure.arc_length(float("nan"), 0.5)

    def test_zero_length_curve(self):
        zero = PolarCostMeasure(
            lambda t: 0.0, 0.0, 2.0, measure="arc_length"
        )
        self.assertEqual(zero.arc_length(), 0.0)
        self.assertEqual(zero.arc_length_density(0.5), 0.0)
        self.assertEqual(zero.radial_derivative(0.5), 0.0)
        # Empty intervals have measure zero even on a zero-length curve.
        self.assertEqual(zero.point_measure(0.5, 0.5), 0.0)
        self.assertEqual(zero.circle_measure(0.5, 0.5), 0.0)
        # A normalized arc-length average is 0/0 and must be rejected.
        with self.assertRaises(ValueError):
            zero.point_total()
        with self.assertRaises(ValueError):
            zero.point_measure(0.0, 2.0)
        raw = PolarCostMeasure(
            lambda t: 0.0,
            0.0,
            2.0,
            measure="arc_length",
            normalized=False,
        )
        self.assertEqual(raw.point_total(), 0.0)
        self.assertEqual(raw.circle_total(), 0.0)
        self.assertEqual(raw.vector_total(), (0.0, 0.0))
        self.assertEqual(raw.arc_length(), 0.0)
        # Angle mode still returns 0 for a zero radius, as before.
        angle = PolarCostMeasure(lambda t: 0.0, 0.0, 2.0)
        self.assertEqual(angle.point_total(), 0.0)


if __name__ == "__main__":
    unittest.main()

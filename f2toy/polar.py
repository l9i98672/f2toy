"""Vector-valued radial cost measure for polar curves.

This is an auxiliary toy construction motivated by the ATG price of two
shared points and of a whole circle:

    p_O(theta) = r(theta) * log2(q)
    p_C(theta) = pi * r(theta) * log2(q)

where ``q`` is the number of values of the shared label.  For one bit,
``q = 2`` and the densities are simply ``r`` and ``pi*r``.

The class defines a *vector-valued measure on the angle interval*:

    mu(E) = (integral_E p_O d nu, integral_E p_C d nu)

with either the angle measure (normalized ``d theta / span`` or raw
``d theta``) or the arc-length measure induced by the polar curve

    ds = sqrt(r(theta)**2 + r'(theta)**2) d theta

(normalized by the total arc length ``L`` of the full domain, or raw
``ds``).  The densities ``p_O`` and ``p_C`` are always angular densities,
per unit ``d theta``; the arc-length weight is applied by the measure
methods.  This is an auxiliary measure, not the original ATG tensor price,
and its two components are proportional.  Radius pushforward and
independent labels at each point/circle are separate modeling choices and
are not implemented here.
"""

from __future__ import annotations

import math
from typing import Callable, Literal

_MEASURES = ("angle", "arc_length")


class PolarCostMeasure:
    """Vector-valued measure for a nonnegative polar radius ``r(theta)``.

    ``measure="angle"`` (the default) integrates against ``d theta``
    (divided by the angle span when ``normalized``) or raw ``d theta``.
    ``measure="arc_length"`` integrates against
    ``ds = sqrt(r**2 + r'**2) d theta`` (divided by the total arc length
    of the full theta domain when ``normalized``) or raw ``ds``.

    ``point_density``, ``circle_density`` and ``vector_density`` remain
    angular densities in both modes.

    In arc-length mode the derivative ``r'(theta)`` comes from
    ``radial_prime`` when supplied.  Otherwise it is approximated by a
    fourth-order finite difference with step ``(theta_max - theta_min) *
    1e-4``, switching to one-sided stencils near the domain endpoints;
    pass an analytic ``radial_prime`` for exact derivatives or for curves
    whose radial function is not smooth enough for finite differences.
    """

    def __init__(
        self,
        radial: Callable[[float], float],
        theta_min: float,
        theta_max: float,
        *,
        q: int = 2,
        normalized: bool = True,
        quadrature_n: int = 1024,
        measure: Literal["angle", "arc_length"] = "angle",
        radial_prime: Callable[[float], float] | None = None,
    ):
        if not isinstance(q, int) or q < 1:
            raise ValueError("q must be a positive integer")
        lo, hi = float(theta_min), float(theta_max)
        if not math.isfinite(lo) or not math.isfinite(hi):
            raise ValueError("theta_min and theta_max must be finite")
        if lo >= hi:
            raise ValueError("theta_min must be smaller than theta_max")
        if quadrature_n < 2:
            raise ValueError("quadrature_n must be >= 2")
        if measure not in _MEASURES:
            raise ValueError("measure must be 'angle' or 'arc_length'")
        if radial_prime is not None and not callable(radial_prime):
            raise TypeError("radial_prime must be callable or None")
        if measure == "angle" and radial_prime is not None:
            raise ValueError("radial_prime requires measure='arc_length'")
        self.radial = radial
        self.theta_min = lo
        self.theta_max = hi
        self.q = q
        self.bits = math.log2(q)
        self.normalized = bool(normalized)
        self.quadrature_n = quadrature_n + (quadrature_n % 2)
        self.measure = measure
        self.radial_prime: Callable[[float], float] | None = radial_prime
        self._prime_step = (hi - lo) * 1e-4
        self._total_arc_length_cache: float | None = None

    def radius(self, theta: float) -> float:
        """Evaluate the radial function and reject invalid radii."""
        if (
            not math.isfinite(theta)
            or theta < self.theta_min
            or theta > self.theta_max
        ):
            raise ValueError("theta is outside the domain")
        value = float(self.radial(theta))
        if not math.isfinite(value) or value < 0:
            raise ValueError("radial function must return finite nonnegative values")
        return value

    def radial_derivative(self, theta: float) -> float:
        """Return ``r'(theta)`` as used by the arc-length weight.

        Uses ``radial_prime`` when one was supplied; otherwise falls back
        to a fourth-order finite difference.  The derivative may be
        negative, but it must be finite.
        """
        if (
            not math.isfinite(theta)
            or theta < self.theta_min
            or theta > self.theta_max
        ):
            raise ValueError("theta is outside the domain")
        prime = self.radial_prime
        if prime is None:
            value = self._numeric_radial_derivative(theta)
        else:
            value = float(prime(theta))
        if not math.isfinite(value):
            raise ValueError("radial derivative must be finite")
        return value

    def _numeric_radial_derivative(self, theta: float) -> float:
        """Fourth-order finite difference for r'(theta), inside the domain."""
        h = self._prime_step
        lo, hi = self.theta_min, self.theta_max
        if theta - 2 * h >= lo and theta + 2 * h <= hi:
            f_m2 = self.radius(theta - 2 * h)
            f_m1 = self.radius(theta - h)
            f_p1 = self.radius(theta + h)
            f_p2 = self.radius(theta + 2 * h)
            return (f_m2 - 8.0 * f_m1 + 8.0 * f_p1 - f_p2) / (12.0 * h)
        if theta + 4 * h <= hi:
            f0 = self.radius(theta)
            f1 = self.radius(theta + h)
            f2 = self.radius(theta + 2 * h)
            f3 = self.radius(theta + 3 * h)
            f4 = self.radius(theta + 4 * h)
            return (
                -25.0 * f0 + 48.0 * f1 - 36.0 * f2 + 16.0 * f3 - 3.0 * f4
            ) / (12.0 * h)
        # Since hi - lo = 10000 * h, theta - 4 * h >= lo holds here.
        f0 = self.radius(theta)
        f1 = self.radius(theta - h)
        f2 = self.radius(theta - 2 * h)
        f3 = self.radius(theta - 3 * h)
        f4 = self.radius(theta - 4 * h)
        return (
            25.0 * f0 - 48.0 * f1 + 36.0 * f2 - 16.0 * f3 + 3.0 * f4
        ) / (12.0 * h)

    def arc_length_density(self, theta: float) -> float:
        """Arc-length weight per unit angle: ``sqrt(r(theta)^2 + r'(theta)^2)``."""
        radius = self.radius(theta)
        derivative = self.radial_derivative(theta)
        value = math.hypot(radius, derivative)
        if not math.isfinite(value):
            raise ValueError("arc-length density must be finite")
        return value

    def point_density(self, theta: float) -> float:
        """Angular point-cost density ``p_O(theta)`` per unit ``d theta``."""
        return self.radius(theta) * self.bits

    def circle_density(self, theta: float) -> float:
        """Angular circle-cost density ``p_C(theta)`` per unit ``d theta``."""
        return math.pi * self.point_density(theta)

    def vector_density(self, theta: float) -> tuple[float, float]:
        """Angular vector density ``(p_O, p_C)`` per unit ``d theta``."""
        point = self.point_density(theta)
        return point, math.pi * point

    def _check_interval(self, a: float, b: float) -> None:
        if not math.isfinite(a) or not math.isfinite(b):
            raise ValueError("integration bounds must be finite")
        if a < self.theta_min or b > self.theta_max:
            raise ValueError("integration interval is outside the theta domain")
        if a > b:
            raise ValueError("integration interval must satisfy a <= b")

    def _simpson(self, fn: Callable[[float], float], a: float, b: float) -> float:
        if a == b:
            return 0.0
        n = self.quadrature_n
        h = (b - a) / n
        total = fn(a) + fn(b)
        for i in range(1, n):
            total += (4 if i % 2 else 2) * fn(a + i * h)
        return total * h / 3.0

    def _total_arc_length(self) -> float:
        if self._total_arc_length_cache is None:
            self._total_arc_length_cache = self._simpson(
                self.arc_length_density, self.theta_min, self.theta_max
            )
        return self._total_arc_length_cache

    def arc_length(self, a: float | None = None, b: float | None = None) -> float:
        """Raw arc length of the polar curve on ``[a, b]``.

        This is a geometric length and is never normalized; it is available
        in both measure modes.
        """
        left = self.theta_min if a is None else a
        right = self.theta_max if b is None else b
        self._check_interval(left, right)
        if left == self.theta_min and right == self.theta_max:
            return self._total_arc_length()
        return self._simpson(self.arc_length_density, left, right)

    def _integrate(self, fn: Callable[[float], float], a: float, b: float) -> float:
        self._check_interval(a, b)
        if a == b:
            return 0.0
        if self.measure == "angle":
            raw = self._simpson(fn, a, b)
        else:

            def weighted(theta: float) -> float:
                return fn(theta) * self.arc_length_density(theta)

            raw = self._simpson(weighted, a, b)
            if not math.isfinite(raw):
                raise ValueError("arc-length integral must be finite")
        if not self.normalized:
            return raw
        if self.measure == "angle":
            return raw / (self.theta_max - self.theta_min)
        total_length = self._total_arc_length()
        if not math.isfinite(total_length):
            raise ValueError("total arc length must be finite for normalization")
        if total_length == 0.0:
            raise ValueError(
                "normalized arc-length measure is undefined for a zero-length curve"
            )
        return raw / total_length

    def point_measure(self, a: float | None = None, b: float | None = None) -> float:
        """Point-to-origin component of the vector measure on ``[a, b]``.

        In arc-length mode this integrates ``p_O`` against raw ``ds``, or
        against ``ds / L`` when ``normalized``; ``L`` is always the total
        arc length of the full ``[theta_min, theta_max]`` domain.
        """
        left = self.theta_min if a is None else a
        right = self.theta_max if b is None else b
        return self._integrate(self.point_density, left, right)

    def circle_measure(self, a: float | None = None, b: float | None = None) -> float:
        """Concentric-circle component of the vector measure on ``[a, b]``."""
        # p_C = pi * p_O pointwise, so one quadrature pass is enough.
        return math.pi * self.point_measure(a, b)

    def vector_measure(
        self, a: float | None = None, b: float | None = None
    ) -> tuple[float, float]:
        """Vector measure ``(point, circle)`` on ``[a, b]``."""
        point = self.point_measure(a, b)
        return point, math.pi * point

    def point_total(self) -> float:
        return self.point_measure()

    def circle_total(self) -> float:
        return self.circle_measure()

    def vector_total(self) -> tuple[float, float]:
        return self.vector_measure()

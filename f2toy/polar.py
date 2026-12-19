"""Vector-valued radial cost measure for polar curves.

This is an auxiliary toy construction motivated by the ATG price of two
shared points and of a whole circle:

    p_O(theta) = r(theta) * log2(q)
    p_C(theta) = pi * r(theta) * log2(q)

where ``q`` is the number of values of the shared label.  For one bit,
``q = 2`` and the densities are simply ``r`` and ``pi*r``.

The class defines a *vector-valued measure on the angle interval*:

    mu(E) = (integral_E p_O d nu, integral_E p_C d nu)

with either the normalized angle measure or raw ``d theta``.  It is an
auxiliary measure, not the original ATG tensor price, and its two components
are proportional.  Arc-length, radius pushforward and independent labels at
each point/circle are separate modeling choices and are not implemented here.
"""

from __future__ import annotations

import math
from typing import Callable


class PolarCostMeasure:
    """Vector-valued measure for a nonnegative polar radius ``r(theta)``."""

    def __init__(
        self,
        radial: Callable[[float], float],
        theta_min: float,
        theta_max: float,
        *,
        q: int = 2,
        normalized: bool = True,
        quadrature_n: int = 4096,
    ):
        if not isinstance(q, int) or q < 1:
            raise ValueError("q must be a positive integer")
        if theta_min >= theta_max:
            raise ValueError("theta_min must be smaller than theta_max")
        if quadrature_n < 2:
            raise ValueError("quadrature_n must be >= 2")
        self.radial = radial
        self.theta_min = float(theta_min)
        self.theta_max = float(theta_max)
        self.q = q
        self.bits = math.log2(q)
        self.normalized = bool(normalized)
        self.quadrature_n = quadrature_n + (quadrature_n % 2)

    def radius(self, theta: float) -> float:
        """Evaluate the radial function and reject invalid radii."""
        if theta < self.theta_min or theta > self.theta_max:
            raise ValueError("theta is outside the domain")
        value = float(self.radial(theta))
        if not math.isfinite(value) or value < 0:
            raise ValueError("radial function must return finite nonnegative values")
        return value

    def point_density(self, theta: float) -> float:
        return self.radius(theta) * self.bits

    def circle_density(self, theta: float) -> float:
        return math.pi * self.point_density(theta)

    def vector_density(self, theta: float) -> tuple[float, float]:
        point = self.point_density(theta)
        return point, math.pi * point

    def _integrate(self, fn: Callable[[float], float], a: float, b: float) -> float:
        if a < self.theta_min or b > self.theta_max:
            raise ValueError("integration interval is outside the theta domain")
        if a > b:
            raise ValueError("integration interval must satisfy a <= b")
        if a == b:
            return 0.0
        n = self.quadrature_n
        h = (b - a) / n
        total = fn(a) + fn(b)
        for i in range(1, n):
            total += (4 if i % 2 else 2) * fn(a + i * h)
        value = total * h / 3.0
        if self.normalized:
            value /= self.theta_max - self.theta_min
        return value

    def point_measure(self, a: float | None = None, b: float | None = None) -> float:
        """Point-to-origin component of the vector measure on [a, b]."""
        left = self.theta_min if a is None else a
        right = self.theta_max if b is None else b
        return self._integrate(self.point_density, left, right)

    def circle_measure(self, a: float | None = None, b: float | None = None) -> float:
        """Concentric-circle component of the vector measure on [a, b]."""
        left = self.theta_min if a is None else a
        right = self.theta_max if b is None else b
        return self._integrate(self.circle_density, left, right)

    def vector_measure(
        self, a: float | None = None, b: float | None = None
    ) -> tuple[float, float]:
        """Vector measure ``(point, circle)`` on [a, b]."""
        return self.point_measure(a, b), self.circle_measure(a, b)

    def point_total(self) -> float:
        return self.point_measure()

    def circle_total(self) -> float:
        return self.circle_measure()

    def vector_total(self) -> tuple[float, float]:
        return self.vector_measure()

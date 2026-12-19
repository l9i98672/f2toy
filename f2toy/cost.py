"""Convex-hull cost layer.

For a set S of parties placed at points in R^2 and a shared label taking
values in a finite set A, the cost is

    price(S, A) = 1/2 * perimeter(conv(S_points)) * log_2 |A|.

For binary labels, |A| = 2^bits, so the factor log_2 |A| is just ``bits``.
"""

from __future__ import annotations

import math
from collections.abc import Hashable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull(points: Iterable[tuple[float, float]]) -> list[tuple[float, float]]:
    """Andrew monotone chain; returns hull vertices in counter-clockwise order."""
    pts = sorted(set(points))
    if len(pts) <= 1:
        return pts
    lower: list[tuple[float, float]] = []
    for p in pts:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[tuple[float, float]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def perimeter(points: Iterable[tuple[float, float]]) -> float:
    """Perimeter of the convex hull; 0 for <= 1 point, 2*dist for two points."""
    hull = convex_hull(points)
    if len(hull) <= 1:
        return 0.0
    total = 0.0
    for i, p in enumerate(hull):
        q = hull[(i + 1) % len(hull)]
        total += math.hypot(q[0] - p[0], q[1] - p[1])
    return total


def price_values(points: Iterable[tuple[float, float]], num_values: int) -> float:
    """Price of a shared label with ``num_values`` possible values."""
    if num_values <= 0:
        raise ValueError("num_values must be positive")
    return 0.5 * perimeter(points) * math.log2(num_values)


def price_bits(points: Iterable[tuple[float, float]], bits: float) -> float:
    """Price of a shared label whose value set has 2^bits elements."""
    if bits < 0:
        raise ValueError("bits must be non-negative")
    return 0.5 * perimeter(points) * bits


@dataclass
class PriceModel:
    """A layout on the plane plus helpers to price access structures."""

    layout: Mapping[Any, tuple[float, float]]

    def points(self, parties: Iterable[Hashable]) -> list[tuple[float, float]]:
        return [self.layout[p] for p in parties]

    def price(
        self,
        parties: Iterable[Hashable],
        bits: float | None = None,
        values: int | None = None,
    ) -> float:
        """Price a label shared by ``parties``.

        Give exactly one of ``bits`` (value set size 2^bits) or ``values``
        (size of the value set).  With neither, a binary label is assumed.
        """
        if bits is not None and values is not None:
            raise ValueError("give at most one of bits and values")
        pts = self.points(parties)
        if values is not None:
            return price_values(pts, values)
        return price_bits(pts, 1 if bits is None else bits)

    def shared(self, parties: Iterable[Hashable], bits: float = 1) -> float:
        return self.price(parties, bits=bits)

    def total(self, access: dict[Hashable, Iterable[Hashable]], bits: float = 1) -> float:
        """Sum over labels/bits, each shared among the given party set."""
        return sum(self.shared(ps, bits) for ps in access.values())

    def per_bit_total(self, access: dict[Hashable, Iterable[Hashable]]) -> float:
        """Sum of per-bit labels (each one binary) over the access structure."""
        return sum(self.shared(ps, 1) for ps in access.values())

    def total_mixed(
        self,
        access: dict[Hashable, tuple[Iterable[Hashable], float | None, int | None]],
    ) -> float:
        """Price labels with individual widths.

        ``access`` maps a label name to ``(parties, bits, values)`` where
        exactly one of ``bits`` and ``values`` is not None.
        """
        total = 0.0
        for label, entry in access.items():
            if len(entry) != 3:
                raise ValueError(f"bad entry for label {label!r}")
            parties, bits, values = entry
            if (bits is None) == (values is None):
                raise ValueError(
                    f"label {label!r}: give exactly one of bits and values"
                )
            total += self.price(parties, bits=bits, values=values)
        return total


def regular_hexagon(side: float = 1.0) -> dict[str, tuple[float, float]]:
    """Vertices of a regular hexagon, counter-clockwise, named p0..p5."""
    radius = side
    return {
        f"p{k}": (
            radius * math.cos(math.pi * k / 3.0),
            radius * math.sin(math.pi * k / 3.0),
        )
        for k in range(6)
    }


def equilateral_triangle(side: float = 1.0) -> dict[str, tuple[float, float]]:
    """Equilateral triangle of side ``side``, with p0 at the origin."""
    h = side * math.sqrt(3.0) / 2.0
    return {"p0": (0.0, 0.0), "p1": (side, 0.0), "p2": (side / 2.0, h)}


def collinear(count: int, step: float = 1.0) -> dict[str, tuple[float, float]]:
    """``count`` points at (0,0), (step,0), ..."""
    return {f"p{k}": (k * step, 0.0) for k in range(count)}

"""Finite arithmetic-tensor-geometry (ATG) toy helpers.

The real ATG theory studies wire costs for approximating tensors at several
places, with a small Euclidean error and a second error divisible by a power
of two.  This module is deliberately much smaller: it provides exact finite
wire costs on a planar layout, dilation, and a brute-force *perturbation
envelope* that lets one inspect how a layout error changes the cost.

The envelope is a finite experiment, not a proof of any asymptotic ATG
theorem.  It is useful for checking finite examples and for keeping the toy's
cost model aligned with the half-perimeter rule.
"""

from __future__ import annotations

import math
from collections.abc import Hashable, Mapping
from itertools import product

from .cost import perimeter, price_bits, price_values
from .tensor_graph import SharedIndex

Point = tuple[float, float]


def wire_length(points) -> float:
    """Half the convex-hull perimeter (0 for one point, distance for two)."""
    return 0.5 * perimeter(points)


def wire_cost(points, *, values: int | None = None, bits: float | None = None) -> float:
    """ATG-style wire cost for a finite set of values or a given bit width."""
    if values is not None and bits is not None:
        raise ValueError("give only one of values and bits")
    if values is not None:
        return price_values(points, values)
    return price_bits(points, 1.0 if bits is None else bits)


def wire_network_cost(layout: Mapping[Hashable, Point], indices: Mapping[Hashable, SharedIndex]) -> float:
    """Sum of half-perimeter wire costs over a finite shared-index network."""
    return math.fsum(
        price_bits([layout[party] for party in spec.parties], spec.bits)
        for spec in indices.values()
    )


def dilate_layout(layout: Mapping[Hashable, Point], factor: float) -> dict[Hashable, Point]:
    """Scale every point by a finite nonnegative factor (ATG dilation)."""
    if not math.isfinite(factor) or factor < 0:
        raise ValueError("factor must be a finite nonnegative number")
    return {
        name: (float(point[0]) * factor, float(point[1]) * factor)
        for name, point in layout.items()
    }


def _integer_shifts(radius: int) -> set[tuple[int, int]]:
    if isinstance(radius, bool) or not isinstance(radius, int) or radius < 0:
        raise ValueError("radius must be a nonnegative integer")
    return {
        (dx, dy)
        for dx in range(-radius, radius + 1)
        for dy in range(-radius, radius + 1)
        if dx * dx + dy * dy <= radius * radius
    }


def finite_error_envelope(
    layout: Mapping[Hashable, Point],
    indices: Mapping[Hashable, SharedIndex],
    *,
    small_radius: int = 1,
    q: int = 1,
    dyadic_steps: int = 1,
) -> tuple[float, float]:
    """Min/max wire cost over finite small and 2-adic perturbations.

    Each vertex is shifted by either a small integer vector (Euclidean norm
    at most ``small_radius``) or a vector whose coordinates are multiples of
    ``2**q`` with coefficients in ``[-dyadic_steps, dyadic_steps]``.  This is
    a crude finite discretisation of the two error types; it is an experiment,
    not a proof that the asymptotic ATG bound holds.
    """
    if isinstance(q, bool) or not isinstance(q, int) or q < 0:
        raise ValueError("q must be a nonnegative integer")
    if isinstance(dyadic_steps, bool) or not isinstance(dyadic_steps, int) or dyadic_steps < 0:
        raise ValueError("dyadic_steps must be a nonnegative integer")
    shifts = _integer_shifts(small_radius)
    step = 1 << q
    shifts |= {
        (dx * step, dy * step)
        for dx in range(-dyadic_steps, dyadic_steps + 1)
        for dy in range(-dyadic_steps, dyadic_steps + 1)
    }
    names = list(layout)
    if len(names) > 4 or len(shifts) ** len(names) > 200_000:
        raise ValueError("finite error envelope is limited to small layouts")
    lo = math.inf
    hi = -math.inf
    for choice in product(sorted(shifts), repeat=len(names)):
        moved = {
            name: (float(layout[name][0]) + dx, float(layout[name][1]) + dy)
            for name, (dx, dy) in zip(names, choice)
        }
        cost = wire_network_cost(moved, indices)
        lo = min(lo, cost)
        hi = max(hi, cost)
    if not names:
        return 0.0, 0.0
    return lo, hi

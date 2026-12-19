"""Layouts with three or more fixed anchors: exact special cases and bounds.

The two-anchor and diameter-one results of :mod:`f2toy.layout` reduce to
min-cuts.  With three or more fixed anchors the remaining problem is a convex
geometric optimisation.  This module collects what can be stated and checked
rigorously for the same toy price functional

    price(e) = 1/2 * perimeter(conv{p_v : v in parties(e)}) * bits_e.

Closed forms implemented here:

* three fixed anchors and one free vertex joined to them by unit-weight
  two-party indices: the Fermat-Weber value
  ``min_x sum_i |x - a_i|`` (vertex case when an angle is at least 120
  degrees, including collinear anchors);
* four fixed anchors in strictly convex position joined to one free vertex:
  the diagonals pair up and the minimum is the sum of the two diagonal
  lengths.

General rigorous statements:

* ``anchor_hull_lower_bound``: for any graph and any set of fixed anchors,
  replacing every index by the convex hull of just its anchor participants
  gives a lower bound which is attained exactly when the free points do not
  enlarge those hulls;
* the total price is convex in the positions of all free vertices (proved in
  ``docs/math/layout-multianchor.md``); a global minimiser always exists;
* for one free vertex the minimiser lies in the convex hull of the anchors.

``numeric_single_free_min_price`` is a deterministic nested ternary-search
toy for one free vertex.  Its output is the price of a concrete layout (an
upper bound on the true minimum), not an analytic global certificate.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Hashable, Iterable, Sequence

from .cost import convex_hull, price_bits
from .tensor_graph import Point, TensorGraph

__all__ = [
    "anchor_hull_lower_bound",
    "four_anchor_star_min_price",
    "four_anchor_star_minimizer",
    "numeric_single_free_min_price",
    "three_anchor_star_min_price",
    "three_anchor_star_minimizer",
]


def _checked_point(value: Sequence[float], name: str) -> Point:
    if len(value) != 2:
        raise ValueError(f"{name} must have two coordinates")
    x, y = float(value[0]), float(value[1])
    if not (math.isfinite(x) and math.isfinite(y)):
        raise ValueError(f"{name} coordinates must be finite")
    return x, y


def _checked_bits(bits: float) -> float:
    width = float(bits)
    if not math.isfinite(width) or width < 0:
        raise ValueError("bits must be a finite nonnegative number")
    return width


def _checked_anchors(anchors: Sequence[Point], count: int) -> tuple[Point, ...]:
    if len(anchors) != count:
        raise ValueError(f"expected exactly {count} anchor points")
    points = tuple(
        _checked_point(point, f"anchor {index}") for index, point in enumerate(anchors)
    )
    if len(set(points)) != count:
        raise ValueError("anchor points must be pairwise distinct")
    return points


def _triangle_sides_and_area(
    points: Sequence[Point],
) -> tuple[float, float, float, float]:
    """Return sides ``a, b, c`` opposite ``points[0], points[1], points[2]``."""
    first, second, third = points
    a = math.dist(second, third)
    b = math.dist(third, first)
    c = math.dist(first, second)
    double_area = abs(
        (second[0] - first[0]) * (third[1] - first[1])
        - (second[1] - first[1]) * (third[0] - first[0])
    )
    return a, b, c, 0.5 * double_area


def _has_wide_angle(a: float, b: float, c: float) -> bool:
    """Whether the largest angle is at least 120 degrees (tolerance-aware)."""
    small, middle, largest = sorted((a, b, c))
    squared_largest = largest * largest
    threshold = small * small + middle * middle + small * middle
    return squared_largest >= threshold - 1e-12 * max(
        squared_largest, threshold
    )


def three_anchor_star_min_price(
    anchors: Sequence[Point], *, bits: float = 1.0
) -> float:
    """Exact minimum of ``bits * sum_i |x - a_i|`` over ``x`` in the plane.

    ``anchors`` are three pairwise distinct planar points and ``x`` is one
    free vertex joined to each anchor by a two-party index of width ``bits``.

    If some angle of the anchor triangle is at least 120 degrees (collinear
    anchors included), the minimum is attained at the vertex of that angle
    and equals the sum of its two adjacent side lengths.  Otherwise it is
    attained at the Fermat point, where the three segments to the anchors
    meet at 120 degrees, and equals

        sqrt((a^2 + b^2 + c^2 + 4*sqrt(3)*Area) / 2).
    """
    width = _checked_bits(bits)
    a, b, c, area = _triangle_sides_and_area(_checked_anchors(anchors, 3))
    if width == 0.0:
        return 0.0
    small, middle, _largest = sorted((a, b, c))
    if _has_wide_angle(a, b, c):
        value = small + middle
    else:
        value = math.sqrt(
            (a * a + b * b + c * c + 4.0 * math.sqrt(3.0) * area) / 2.0
        )
    return width * value


def three_anchor_star_minimizer(anchors: Sequence[Point]) -> Point:
    """Return the Fermat-Weber minimiser of ``sum_i |x - a_i|``.

    For an anchor triangle with an angle of at least 120 degrees (including
    three collinear anchors) the minimiser is the vertex of that angle.
    Otherwise it is the unique Fermat point inside the triangle; it is
    returned using barycentric coordinates proportional to
    ``a / sin(A + 60 deg)``, and similarly for the other two vertices.
    """
    points = _checked_anchors(anchors, 3)
    a, b, c, area = _triangle_sides_and_area(points)
    small, middle, largest = sorted((a, b, c))
    if _has_wide_angle(a, b, c):
        if a == largest:
            return points[0]
        if b == largest:
            return points[1]
        return points[2]

    def sine_cosine_times_two(
        opposite: float, left: float, right: float
    ) -> tuple[float, float]:
        sine = 2.0 * area / (left * right)
        cosine = (left * left + right * right - opposite * opposite) / (
            2.0 * left * right
        )
        return sine, cosine

    sin_a, cos_a = sine_cosine_times_two(a, b, c)
    sin_b, cos_b = sine_cosine_times_two(b, c, a)
    sin_c, cos_c = sine_cosine_times_two(c, a, b)
    half = 0.5
    root_three_over_two = math.sqrt(3.0) / 2.0
    weight_a = a / (half * sin_a + root_three_over_two * cos_a)
    weight_b = b / (half * sin_b + root_three_over_two * cos_b)
    weight_c = c / (half * sin_c + root_three_over_two * cos_c)
    total = weight_a + weight_b + weight_c
    return (
        (
            weight_a * points[0][0]
            + weight_b * points[1][0]
            + weight_c * points[2][0]
        )
        / total,
        (
            weight_a * points[0][1]
            + weight_b * points[1][1]
            + weight_c * points[2][1]
        )
        / total,
    )


def _convex_quadrilateral(anchors: Sequence[Point]) -> tuple[Point, ...]:
    points = _checked_anchors(anchors, 4)
    hull = convex_hull(points)
    if len(hull) != 4:
        raise ValueError(
            "the four anchors must be in strictly convex position "
            "(all four on their convex hull, no three collinear)"
        )
    return tuple(hull)


def four_anchor_star_min_price(
    anchors: Sequence[Point], *, bits: float = 1.0
) -> float:
    """Exact minimum of ``bits * sum_i |x - a_i|`` for a convex quadrilateral.

    The four anchors must be the vertices of a strictly convex quadrilateral.
    Pair the anchors by the two diagonals: for every ``x`` the triangle
    inequality gives ``|x - a| + |x - c| >= |a - c|`` and similarly for the
    other diagonal, and the intersection of the diagonals attains both
    bounds simultaneously.  The minimum is therefore ``bits`` times the sum
    of the two diagonal lengths.  Non-convex or degenerate quadruples raise
    ``ValueError``.
    """
    width = _checked_bits(bits)
    hull = _convex_quadrilateral(anchors)
    diagonals = math.dist(hull[0], hull[2]) + math.dist(hull[1], hull[3])
    return width * diagonals


def four_anchor_star_minimizer(anchors: Sequence[Point]) -> Point:
    """Return the intersection of the diagonals of a convex quadrilateral."""
    hull = _convex_quadrilateral(anchors)
    first, second, third, fourth = hull
    # The diagonals are first->third and second->fourth in cyclic hull order.
    direction_first = (third[0] - first[0], third[1] - first[1])
    direction_second = (fourth[0] - second[0], fourth[1] - second[1])
    denominator = (
        direction_first[0] * direction_second[1]
        - direction_first[1] * direction_second[0]
    )
    offset = (second[0] - first[0], second[1] - first[1])
    parameter = (
        offset[0] * direction_second[1] - offset[1] * direction_second[0]
    ) / denominator
    return (
        first[0] + parameter * direction_first[0],
        first[1] + parameter * direction_first[1],
    )


def anchor_hull_lower_bound(
    graph: TensorGraph, fixed: Iterable[Hashable]
) -> float:
    """Lower bound on the price with the vertices in ``fixed`` held in place.

    Each fixed vertex keeps its coordinate from ``graph.layout``; the other
    vertices may move freely.  For an index ``e`` let ``A_e`` be its fixed
    parties.  Since ``conv(p(A_e))`` is contained in the convex hull of all
    parties of ``e``, the layout price is at least

        sum_e (1/2) * perimeter(conv{p_a : a in A_e}) * bits_e.

    Terms with fewer than two fixed parties are zero.  The bound is attained
    whenever the free points do not enlarge any of these anchor hulls (for
    instance when every free vertex of a positive-bit index lies in the
    convex hull of that index's fixed parties, and indices without fixed
    parties have all their free parties collapsed to one point).
    """
    fixed_set = frozenset(fixed)
    for vertex in fixed_set:
        if vertex not in graph.layout:
            raise KeyError(vertex)
    contributions: list[float] = []
    for spec in graph.indices.values():
        anchor_points = [
            graph.layout[party]
            for party in spec.parties
            if party in fixed_set
        ]
        if len(anchor_points) >= 2:
            contributions.append(price_bits(anchor_points, spec.bits))
    return math.fsum(contributions)


def _ternary_minimise(
    function: Callable[[float], float],
    lower: float,
    upper: float,
    iterations: int,
) -> float:
    """Approximate minimiser of a convex 1-D function by ternary search."""
    if upper <= lower:
        return lower
    for _ in range(iterations):
        first = (2.0 * lower + upper) / 3.0
        second = (lower + 2.0 * upper) / 3.0
        if function(first) <= function(second):
            upper = second
        else:
            lower = first
    return 0.5 * (lower + upper)


def numeric_single_free_min_price(
    graph: TensorGraph,
    free: Hashable,
    *,
    iterations: int = 60,
) -> tuple[float, Point]:
    """Approximate minimum price when only ``free`` may move.

    Every other vertex is held at its coordinate in ``graph.layout``.  The
    price is convex in the free coordinate and a minimiser lies in the
    convex hull of the other vertices, so a nested ternary search over their
    bounding box is used.  Returns ``(price, point)`` for a concrete layout:
    ``price`` is an upper bound on the true minimum.  This is a deterministic
    numerical toy, not an analytic global certificate; ``iterations`` controls
    the resolution and no rigorous error bound is claimed.
    """
    if free not in graph.layout:
        raise KeyError(free)
    if iterations <= 0:
        raise ValueError("iterations must be positive")
    anchor_points = [
        point for vertex, point in graph.layout.items() if vertex != free
    ]
    if not anchor_points:
        return graph.total_price(), graph.layout[free]

    xs = [point[0] for point in anchor_points]
    ys = [point[1] for point in anchor_points]
    x_lower, x_upper = min(xs), max(xs)
    y_lower, y_upper = min(ys), max(ys)

    terms = [
        (spec.parties, spec.bits) for spec in graph.indices.values()
    ]
    mutable_layout: dict[Hashable, Point] = dict(graph.layout)

    def value_at(x: float, y: float) -> float:
        mutable_layout[free] = (x, y)
        return math.fsum(
            price_bits((mutable_layout[party] for party in parties), bits)
            for parties, bits in terms
        )

    def best_y(x: float) -> float:
        def value_y(y: float) -> float:
            return value_at(x, y)

        return _ternary_minimise(value_y, y_lower, y_upper, iterations)

    def value_x(x: float) -> float:
        return value_at(x, best_y(x))

    best_x = _ternary_minimise(value_x, x_lower, x_upper, iterations)
    best_y_coordinate = best_y(best_x)
    return value_at(best_x, best_y_coordinate), (best_x, best_y_coordinate)

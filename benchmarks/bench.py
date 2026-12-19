#!/usr/bin/env python3
"""Standard-library microbenchmarks for f2toy.

Usage (from the repository root):

    python benchmarks/bench.py
    python benchmarks/bench.py --repeat 7 --json benchmarks/baseline.json
    python benchmarks/bench.py --repeat 7 --sanitize-paths --json benchmarks/baseline.json
    python benchmarks/bench.py --filter gf2

The script imports ``f2toy`` from this checkout (no installation needed) and
only uses the standard library: ``timeit`` with ``time.perf_counter``.  Every
case calls the public API on fixed, representative inputs.  The reported
per-operation times are *relative baselines* for this checkout, not a
performance guarantee.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import platform
import statistics
import sys
import timeit
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import f2toy  # noqa: E402
from f2toy import (  # noqa: E402
    GF2Field,
    LaurentPeriodRing,
    PolarCostMeasure,
    Reference,
    SelfReferenceGraph,
    SharedIndex,
    TensorGraph,
    TruncatedBdRPlus,
    UnitGroup,
    Value,
    anchor_hull_lower_bound,
    anchored_hypergraph_min_cut,
    anchored_min_cut,
    conj_expr,
    connected_price_multiset,
    const,
    cut_capacity,
    cut_capacity_spectrum,
    four_anchor_star_min_price,
    four_anchor_star_minimizer,
    global_min_cut,
    induced_price,
    induced_price_multiset,
    induced_price_profile,
    kleene_fixed_point,
    minimum_diameter_price,
    neg_expr,
    numeric_single_free_min_price,
    price_multiset,
    subset_price_multiset,
    three_anchor_star_min_price,
    three_anchor_star_minimizer,
    var,
)

GF_DEGREE = 6
BDR_PRECISION = 8
UNIT_MODULUS = 60
EXPECTED_UNIT_CHARACTERS = 16
POLAR_ELLIPSE_E = 0.6
LAYOUT_MIN_CUT_EXPECTED = 5.0
HYPERGRAPH_ANCHORED_CUT_EXPECTED = 2.0
HYPERGRAPH_GLOBAL_CUT_EXPECTED = 2.0

# Anchor triangles for three_anchor_star_min_price: an equilateral triangle
# (Fermat point at the centroid), a scalene acute triangle (Fermat point from
# barycentric weights) and a triangle with a 120-degree angle at the origin
# (wide-angle vertex case).
ANCHOR_EQUILATERAL = ((0.0, 0.0), (1.0, 0.0), (0.5, math.sqrt(3.0) / 2.0))
ANCHOR_SCALENE = ((0.0, 0.0), (1.0, 0.0), (0.2, 0.7))
ANCHOR_WIDE = ((0.0, 0.0), (1.0, 0.0), (-0.5, math.sqrt(3.0) / 2.0))
# Strictly convex quadrilateral for four_anchor_star_min_price; the minimum is
# the sum of the two diagonal lengths.
ANCHOR_QUAD = ((0.0, 0.0), (2.0, 0.0), (1.5, 1.0), (0.0, 2.0))
# Fixed anchors for make_hull_bound_graph(); the remaining two vertices are free.
HULL_FIXED_ANCHORS = ("a", "b", "c")
# A three-vertex subset of the layout graph used by the price_profile cases.
PROFILE_SUBSET = ("s", "a", "b")

# A tiny mixed truth system:
# a -> TRUE, b -> a, c -> a AND b, liar -> NOT liar, teller -> teller.
# Starting from all-UNKNOWN, passes 1..3 change a, b, c respectively and pass 4
# confirms stability, so the solver reports 3 iterative steps.
TRUTH_DEFINITIONS: dict[str, tuple] = {
    "a": const(True),
    "b": var("a"),
    "c": conj_expr(var("a"), var("b")),
    "liar": neg_expr(var("liar")),
    "teller": var("teller"),
}
TRUTH_EXPECTED_ENV = {
    "a": Value.TRUE,
    "b": Value.TRUE,
    "c": Value.TRUE,
    "liar": Value.UNKNOWN,
    "teller": Value.UNKNOWN,
}
TRUTH_EXPECTED_STEPS = 3


@dataclass(frozen=True)
class Benchmark:
    """One timed workload.

    ``ops_per_call`` is the number of public-API operations performed by one
    invocation of the timed callable, so timings can be reported per operation.
    """

    name: str
    group: str
    primary: bool
    workload: str
    unit: str
    ops_per_call: int
    make: Callable[[], Callable[[], Any]]


# ---------------------------------------------------------------------------
# Fixture builders and timed workloads
# ---------------------------------------------------------------------------


def _gf2_mul_case() -> Callable[[], Any]:
    field = GF2Field(GF_DEGREE)
    pairs = [(a, b) for a in range(field.size) for b in range(field.size)]

    def run():
        return [field.mul(a, b) for a, b in pairs]

    return run


def _gf2_inv_warm_case() -> Callable[[], Any]:
    field = GF2Field(GF_DEGREE)
    for a in range(1, field.size):  # populate the on-demand inverse cache
        field.inv(a)
    nonzero = list(range(1, field.size))

    def run():
        return [field.inv(a) for a in nonzero]

    return run


def _gf2_inv_cold_case() -> Callable[[], Any]:
    field = GF2Field(GF_DEGREE)
    nonzero = list(range(1, field.size))

    def run():
        # Diagnostic only: clear the instance cache so every call
        # re-exercises the uncached exponentiation path.  Update this if the
        # cache attribute in f2toy.field.GF2Field is renamed.
        field._inv_cache.clear()
        return [field.inv(a) for a in nonzero]

    return run


def _bdr_data():
    ring = TruncatedBdRPlus(BDR_PRECISION)
    a = ring.element(
        [Fraction(i + 1, i + 2) for i in range(BDR_PRECISION)]
    )
    b = ring.element(
        [
            Fraction((-1) ** i * (i + 2), 2 * i + 3)
            for i in range(BDR_PRECISION)
        ]
    )
    return ring, a, b


def _bdr_mul_case() -> Callable[[], Any]:
    ring, a, b = _bdr_data()
    return lambda: ring.mul(a, b)


def _bdr_inverse_case() -> Callable[[], Any]:
    ring, a, _ = _bdr_data()
    return lambda: ring.inverse(a)


def _laurent_data():
    ring = LaurentPeriodRing()  # p = 2
    a = ring.element(
        {
            -3: Fraction(2, 3),
            -1: Fraction(-1, 2),
            0: Fraction(5),
            2: Fraction(3, 4),
            4: Fraction(-7, 5),
        }
    )
    b = ring.element(
        {
            -2: Fraction(1, 3),
            0: Fraction(-4, 5),
            1: Fraction(6, 7),
            3: Fraction(2, 9),
            5: Fraction(-3, 2),
        }
    )
    return ring, a, b


def _laurent_mul_case() -> Callable[[], Any]:
    ring, a, b = _laurent_data()
    return lambda: ring.mul(a, b)


def _laurent_sign_action_case() -> Callable[[], Any]:
    ring, a, _ = _laurent_data()
    return lambda: ring.sign_action(a)


def _unitgroup_chars_cold_case() -> Callable[[], Any]:
    return lambda: UnitGroup(UNIT_MODULUS).characters()


def _unitgroup_chars_cached_case() -> Callable[[], Any]:
    group = UnitGroup(UNIT_MODULUS)
    group.characters()  # fill the lazy cache once, outside the timer
    return group.characters


def make_reference_graph() -> SelfReferenceGraph:
    """Ten-node cycle with two forward chords plus a two-node acyclic tail.

    All edges are positive, so the degree is finite.  The simple cycles are:
    the ring itself, the ring with C0->C3, the ring with C5->C8, and the ring
    with both chords; the maximum weight is 55/3.
    """
    ring_names = [f"C{i}" for i in range(10)]
    nodes = ring_names + ["T0", "T1"]
    edges: dict[str, list[Reference]] = {}
    for i, source in enumerate(ring_names):
        target = ring_names[(i + 1) % len(ring_names)]
        edges[source] = [Reference(target, Fraction(i + 1, 3))]
    edges["C0"].append(Reference("C3", Fraction(2)))
    edges["C5"].append(Reference("C8", Fraction(1, 2)))
    edges["T0"] = [Reference("C0", Fraction(1))]
    edges["T1"] = [Reference("T0", Fraction(1))]
    return SelfReferenceGraph(nodes, edges)


def _selfref_build_case() -> Callable[[], Any]:
    return make_reference_graph


def _selfref_degree_cold_case() -> Callable[[], Any]:
    def run():
        return make_reference_graph().degree()

    return run


def _selfref_degree_cached_case() -> Callable[[], Any]:
    graph = make_reference_graph()
    graph.degree()  # fill the instance cache once, outside the timer
    return graph.degree


def _truth_fixed_point_case() -> Callable[[], Any]:
    def run():
        return kleene_fixed_point(TRUTH_DEFINITIONS)

    return run


def _polar_unit_point_case() -> Callable[[], Any]:
    """Unit circle, 1 bit: normalized point total (1024-panel Simpson)."""
    measure = PolarCostMeasure(lambda theta: 1.0, 0.0, 2 * math.pi)
    return measure.point_total


def _polar_ellipse_vector_case() -> Callable[[], Any]:
    """Ellipse with e=0.6 and a=1: one quadrature pass for (point, circle)."""
    e = POLAR_ELLIPSE_E
    semi_latus = 1.0 - e * e  # b^2 / a with a = 1
    measure = PolarCostMeasure(
        lambda theta: semi_latus / (1.0 + e * math.cos(theta)),
        0.0,
        2 * math.pi,
    )
    return measure.vector_total


def _polar_arc_length_unit_measure() -> PolarCostMeasure:
    """Unit circle, 1 bit: arc-length measure with the analytic r' = 0."""
    return PolarCostMeasure(
        lambda theta: 1.0,
        0.0,
        2 * math.pi,
        measure="arc_length",
        radial_prime=lambda theta: 0.0,
    )


def _polar_arc_length_ellipse_measure(*, analytic_prime: bool) -> PolarCostMeasure:
    """Ellipse with e=0.6, a=1 (so b=0.8), 1 bit, under the arc-length measure.

    ``r(theta) = (1 - e^2) / (1 + e cos theta)`` has the analytic derivative
    ``r'(theta) = (1 - e^2) e sin theta / (1 + e cos theta)^2``.  With
    ``analytic_prime=False`` the measure falls back to its fourth-order
    finite-difference derivative (five radius evaluations per density sample).
    """
    e = POLAR_ELLIPSE_E
    semi_latus = 1.0 - e * e  # b^2 / a with a = 1

    def radial(theta: float) -> float:
        return semi_latus / (1.0 + e * math.cos(theta))

    if not analytic_prime:
        return PolarCostMeasure(radial, 0.0, 2 * math.pi, measure="arc_length")

    def radial_prime(theta: float) -> float:
        denominator = 1.0 + e * math.cos(theta)
        return semi_latus * e * math.sin(theta) / (denominator * denominator)

    return PolarCostMeasure(
        radial,
        0.0,
        2 * math.pi,
        measure="arc_length",
        radial_prime=radial_prime,
    )


def _polar_arc_length_point_total_case() -> Callable[[], Any]:
    """Unit circle, arc-length mode: normalized point_total() on a warm measure."""
    measure = _polar_arc_length_unit_measure()
    measure.point_total()  # fill the total-arc-length cache once, outside the timer
    return measure.point_total


def _polar_arc_length_vector_total_case() -> Callable[[], Any]:
    """Ellipse, arc-length mode, analytic derivative: warm vector_total()."""
    measure = _polar_arc_length_ellipse_measure(analytic_prime=True)
    measure.vector_total()  # fill the total-arc-length cache once, outside the timer
    return measure.vector_total


def _polar_arc_length_vector_cold_case() -> Callable[[], Any]:
    """Ellipse, arc-length mode, analytic derivative: fresh measure per call."""

    def run():
        measure = _polar_arc_length_ellipse_measure(analytic_prime=True)
        return measure.vector_total()

    return run


def _polar_arc_length_numeric_cold_case() -> Callable[[], Any]:
    """Ellipse, arc-length mode, default finite-difference derivative, fresh measure."""

    def run():
        measure = _polar_arc_length_ellipse_measure(analytic_prime=False)
        return measure.vector_total()

    return run


def make_tensor_graph() -> TensorGraph:
    """Eight-vertex, twelve-index graph mixing binary, hyper- and singleton indices.

    Ten two-party indices (including one parallel pair) sit on unit grid edges,
    one three-party index is a right triangle of perimeter 2 + sqrt(2), and one
    singleton index has price zero.  The expected total is 12.5 + sqrt(2)/2.
    """
    layout = {
        "v0": (0.0, 0.0),
        "v1": (1.0, 0.0),
        "v2": (2.0, 0.0),
        "v3": (0.0, 1.0),
        "v4": (1.0, 1.0),
        "v5": (2.0, 1.0),
        "v6": (3.0, 0.0),
        "v7": (3.0, 1.0),
    }
    indices = {
        "e01": SharedIndex(("v0", "v1")),
        "e01b": SharedIndex(("v0", "v1"), bits=0.5),
        "e12": SharedIndex(("v1", "v2"), bits=2.0),
        "e03": SharedIndex(("v0", "v3")),
        "e14": SharedIndex(("v1", "v4"), bits=2.0),
        "e25": SharedIndex(("v2", "v5")),
        "e34": SharedIndex(("v3", "v4")),
        "e45": SharedIndex(("v4", "v5")),
        "e26": SharedIndex(("v2", "v6")),
        "e57": SharedIndex(("v5", "v7")),
        "tri": SharedIndex(("v0", "v1", "v4"), bits=1.0),
        "solo": SharedIndex(("v6",), bits=4.0),
    }
    return TensorGraph(layout, indices)


def _tensorgraph_build_case() -> Callable[[], Any]:
    return make_tensor_graph


def _tensorgraph_total_price_case() -> Callable[[], Any]:
    graph = make_tensor_graph()
    return graph.total_price


def _tensorgraph_degseq_cold_case() -> Callable[[], Any]:
    def run():
        return make_tensor_graph().degree_sequence()

    return run


def _tensorgraph_degseq_cached_case() -> Callable[[], Any]:
    graph = make_tensor_graph()
    graph.degree_sequence()  # fill the structural caches once, outside the timer
    return graph.degree_sequence


def _tensorgraph_move_vertex_case() -> Callable[[], Any]:
    graph = make_tensor_graph()
    points = ((1.0, 0.0), (1.0, 2.0))
    state = [0]

    def run():
        state[0] ^= 1
        graph.move_vertex("v1", points[state[0]])
        return graph.total_price()

    return run


def make_layout_graph() -> TensorGraph:
    """Six-vertex weighted graph whose minimum s-t cut is 5 (cut {s} or {s,a,b,c,d})."""
    layout = {
        "s": (0.0, 0.0),
        "a": (1.0, 0.0),
        "b": (0.0, 1.0),
        "c": (1.0, 1.0),
        "d": (2.0, 1.0),
        "t": (2.0, 0.0),
    }
    indices = {
        "sa": SharedIndex(("s", "a"), bits=3.0),
        "sb": SharedIndex(("s", "b"), bits=2.0),
        "ab": SharedIndex(("a", "b"), bits=1.0),
        "ac": SharedIndex(("a", "c"), bits=2.0),
        "ad": SharedIndex(("a", "d"), bits=1.0),
        "bc": SharedIndex(("b", "c"), bits=1.0),
        "bd": SharedIndex(("b", "d"), bits=3.0),
        "cd": SharedIndex(("c", "d"), bits=1.0),
        "ct": SharedIndex(("c", "t"), bits=3.0),
        "dt": SharedIndex(("d", "t"), bits=2.0),
    }
    return TensorGraph(layout, indices)


def _layout_anchored_min_cut_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    return lambda: anchored_min_cut(graph, "s", "t")


def make_hypergraph_layout() -> TensorGraph:
    """Five-vertex mixed hypergraph: 2- and 3-party indices, singleton, zero bits.

    Vertices ``a``-``e`` sit on a line.  Indices: ``abc`` (1.5 bits), ``cde``
    (2.0), ``ae`` (1.0), ``bd`` (0.5), ``ed`` (3.0), singleton ``single``
    (5.0, never crosses a cut) and the zero-bit ``ace``.  The anchored
    ``a``-``b`` cut is 2.0 (source side ``{a, c, d, e}``), the global minimum
    cut is also 2.0 (``{b}`` against the rest), so the minimum diameter-1
    price is 2.0.
    """
    vertices = ("a", "b", "c", "d", "e")
    return TensorGraph(
        layout={vertex: (float(i), 0.0) for i, vertex in enumerate(vertices)},
        indices={
            "abc": SharedIndex(("a", "b", "c"), bits=1.5),
            "cde": SharedIndex(("c", "d", "e"), bits=2.0),
            "ae": SharedIndex(("a", "e"), bits=1.0),
            "bd": SharedIndex(("b", "d"), bits=0.5),
            "ed": SharedIndex(("e", "d"), bits=3.0),
            "single": SharedIndex(("a",), bits=5.0),
            "zero": SharedIndex(("a", "c", "e"), bits=0.0),
        },
    )


def _layout_anchored_hypergraph_min_cut_case() -> Callable[[], Any]:
    graph = make_hypergraph_layout()
    return lambda: anchored_hypergraph_min_cut(graph, "a", "b")


def _layout_global_min_cut_case() -> Callable[[], Any]:
    graph = make_hypergraph_layout()
    return lambda: global_min_cut(graph)


def _layout_minimum_diameter_price_case() -> Callable[[], Any]:
    graph = make_hypergraph_layout()
    return lambda: minimum_diameter_price(graph)


def make_hull_bound_graph() -> TensorGraph:
    """Five-vertex mixed graph for the anchor-hull lower-bound benchmark.

    ``a=(0,0)``, ``b=(2,0)``, ``c=(0,2)`` are the fixed anchors used by the
    benchmark; ``d=(2,2)`` and ``x=(1,1)`` are free.  The ten indices mix plain
    edges, three-party hyperedges, a singleton and a zero-width index.
    """
    layout = {
        "a": (0.0, 0.0),
        "b": (2.0, 0.0),
        "c": (0.0, 2.0),
        "d": (2.0, 2.0),
        "x": (1.0, 1.0),
    }
    indices = {
        "ab": SharedIndex(("a", "b"), bits=1.0),
        "ac": SharedIndex(("a", "c"), bits=1.0),
        "bc": SharedIndex(("b", "c"), bits=0.5),
        "abc": SharedIndex(("a", "b", "c"), bits=1.5),
        "acx": SharedIndex(("a", "c", "x"), bits=1.0),
        "ax": SharedIndex(("a", "x"), bits=1.0),
        "bx": SharedIndex(("b", "x"), bits=0.5),
        "xd": SharedIndex(("x", "d"), bits=1.0),
        "solo": SharedIndex(("b",), bits=4.0),
        "zero": SharedIndex(("a", "c", "x"), bits=0.0),
    }
    return TensorGraph(layout, indices)


def make_anchor_star_graph() -> TensorGraph:
    """Four-vertex star: equilateral anchors ``a, b, c`` joined to a free ``x``."""
    return TensorGraph(
        layout={
            "a": ANCHOR_EQUILATERAL[0],
            "b": ANCHOR_EQUILATERAL[1],
            "c": ANCHOR_EQUILATERAL[2],
            "x": (0.2, 0.3),
        },
        indices={
            "ax": SharedIndex(("a", "x")),
            "bx": SharedIndex(("b", "x")),
            "cx": SharedIndex(("c", "x")),
        },
    )


def _anchor_three_star_equilateral_case() -> Callable[[], Any]:
    anchors = ANCHOR_EQUILATERAL
    return lambda: three_anchor_star_min_price(anchors)


def _anchor_three_star_scalene_case() -> Callable[[], Any]:
    anchors = ANCHOR_SCALENE
    return lambda: three_anchor_star_min_price(anchors)


def _anchor_three_star_wide_case() -> Callable[[], Any]:
    anchors = ANCHOR_WIDE
    return lambda: three_anchor_star_min_price(anchors)


def _anchor_three_star_minimizer_case() -> Callable[[], Any]:
    anchors = ANCHOR_SCALENE
    return lambda: three_anchor_star_minimizer(anchors)


def _anchor_four_star_min_price_case() -> Callable[[], Any]:
    anchors = ANCHOR_QUAD
    return lambda: four_anchor_star_min_price(anchors)


def _anchor_four_star_minimizer_case() -> Callable[[], Any]:
    anchors = ANCHOR_QUAD
    return lambda: four_anchor_star_minimizer(anchors)


def _anchor_hull_lower_bound_case() -> Callable[[], Any]:
    graph = make_hull_bound_graph()
    fixed = HULL_FIXED_ANCHORS
    return lambda: anchor_hull_lower_bound(graph, fixed)


def _anchor_numeric_single_free_case() -> Callable[[], Any]:
    graph = make_anchor_star_graph()
    return lambda: numeric_single_free_min_price(graph, "x")


def _profile_price_multiset_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    return lambda: price_multiset(graph)


def _profile_subset_price_multiset_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    return lambda: subset_price_multiset(graph)


def _profile_cut_capacity_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    side = PROFILE_SUBSET
    return lambda: cut_capacity(graph, side)


def _profile_cut_capacity_spectrum_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    return lambda: cut_capacity_spectrum(graph)


def _profile_induced_price_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    subset = PROFILE_SUBSET
    return lambda: induced_price(graph, subset)


def _profile_induced_price_profile_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    return lambda: induced_price_profile(graph)


def _profile_induced_price_multiset_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    return lambda: induced_price_multiset(graph)


def _profile_connected_price_multiset_case() -> Callable[[], Any]:
    graph = make_layout_graph()
    return lambda: connected_price_multiset(graph)


def build_cases() -> list[Benchmark]:
    specs = [
        (
            "gf2field6_mul",
            "GF2Field(6)",
            True,
            "f.mul(a, b) over all 64 x 64 ordered pairs, one call per pair",
            "one mul",
            64 * 64,
            _gf2_mul_case,
        ),
        (
            "gf2field6_inv_warm",
            "GF2Field(6)",
            True,
            "f.inv(a) over the 63 nonzero elements, inverse cache already populated",
            "one inv (cache hit)",
            63,
            _gf2_inv_warm_case,
        ),
        (
            "gf2field6_inv_cold",
            "GF2Field(6)",
            False,
            "f.inv(a) over the 63 nonzero elements after clearing the inverse cache",
            "one inv (cache miss)",
            63,
            _gf2_inv_cold_case,
        ),
        (
            "bdr8_mul",
            "TruncatedBdRPlus(8)",
            True,
            "ring.mul(a, b) on two dense 8-coefficient elements with Fraction entries",
            "one mul",
            1,
            _bdr_mul_case,
        ),
        (
            "bdr8_inverse",
            "TruncatedBdRPlus(8)",
            True,
            "ring.inverse(a) on a dense 8-coefficient element with nonzero constant term",
            "one inverse",
            1,
            _bdr_inverse_case,
        ),
        (
            "laurent_mul",
            "LaurentPeriodRing()",
            True,
            "ring.mul(a, b) on two 5-term Laurent polynomials over Fraction",
            "one mul",
            1,
            _laurent_mul_case,
        ),
        (
            "laurent_sign_action",
            "LaurentPeriodRing()",
            True,
            "ring.sign_action(a) on one 5-term Laurent polynomial",
            "one sign_action",
            1,
            _laurent_sign_action_case,
        ),
        (
            "unitgroup60_characters",
            "UnitGroup(60)",
            True,
            "UnitGroup(60).characters(): fresh construction plus all 16 characters",
            "one cold build+characters call",
            1,
            _unitgroup_chars_cold_case,
        ),
        (
            "unitgroup60_characters_cached",
            "UnitGroup(60)",
            False,
            "group.characters(): lazy cache hit on a prebuilt group (returns a list copy)",
            "one cached characters call",
            1,
            _unitgroup_chars_cached_case,
        ),
        (
            "selfref_degree_cold",
            "SelfReferenceGraph",
            True,
            "make_reference_graph().degree(): graph construction plus uncached degree",
            "one build+degree call",
            1,
            _selfref_degree_cold_case,
        ),
        (
            "selfref_build",
            "SelfReferenceGraph",
            False,
            "make_reference_graph(): graph construction alone (12 nodes, 13 edges)",
            "one graph construction",
            1,
            _selfref_build_case,
        ),
        (
            "selfref_degree_cached",
            "SelfReferenceGraph",
            False,
            "graph.degree() on a prebuilt graph whose caches are already warm",
            "one cached degree call",
            1,
            _selfref_degree_cached_case,
        ),
        (
            "truth_kleene_fixed_point",
            "TruthSystem",
            True,
            "kleene_fixed_point(definitions) on a 5-variable mixed system (3 iterations)",
            "one fixed-point solve",
            1,
            _truth_fixed_point_case,
        ),
        (
            "polar_point_total",
            "PolarCostMeasure",
            True,
            "unit-circle 1-bit measure: normalized point_total() with 1024-panel Simpson",
            "one point_total call",
            1,
            _polar_unit_point_case,
        ),
        (
            "polar_vector_total",
            "PolarCostMeasure",
            True,
            "ellipse (e=0.6, a=1) 1-bit measure: vector_total() on the full angle range",
            "one vector_total call",
            1,
            _polar_ellipse_vector_case,
        ),
        (
            "polar_arc_length_point_total",
            "PolarCostMeasure(measure='arc_length')",
            True,
            "unit-circle 1-bit measure, arc-length mode, analytic r'=0: warmed normalized point_total() (weighted 1024-panel Simpson)",
            "one point_total call",
            1,
            _polar_arc_length_point_total_case,
        ),
        (
            "polar_arc_length_vector_total",
            "PolarCostMeasure(measure='arc_length')",
            True,
            "ellipse (e=0.6, a=1) 1-bit measure, arc-length mode, analytic r': warmed normalized vector_total()",
            "one vector_total call",
            1,
            _polar_arc_length_vector_total_case,
        ),
        (
            "polar_arc_length_vector_cold",
            "PolarCostMeasure(measure='arc_length')",
            False,
            "ellipse (e=0.6, a=1), arc-length mode, analytic r': fresh measure per call, so vector_total() also fills the total-arc-length cache",
            "one cold build+vector_total call",
            1,
            _polar_arc_length_vector_cold_case,
        ),
        (
            "polar_arc_length_numeric_cold",
            "PolarCostMeasure(measure='arc_length')",
            False,
            "ellipse (e=0.6, a=1), arc-length mode, no radial_prime: fresh measure per call, fourth-order finite-difference derivative plus cache fill",
            "one cold build+vector_total call (numeric derivative)",
            1,
            _polar_arc_length_numeric_cold_case,
        ),
        (
            "tensorgraph_build",
            "TensorGraph",
            False,
            "TensorGraph(layout, indices): 8 vertices, 12 indices; per-index prices computed at construction",
            "one graph construction",
            1,
            _tensorgraph_build_case,
        ),
        (
            "tensorgraph_total_price",
            "TensorGraph",
            False,
            "graph.total_price() on a prebuilt 8-vertex, 12-index graph",
            "one cached total_price call",
            1,
            _tensorgraph_total_price_case,
        ),
        (
            "tensorgraph_degseq_cold",
            "TensorGraph",
            True,
            "make_tensor_graph().degree_sequence(): construction plus first structural query",
            "one build+degree_sequence call",
            1,
            _tensorgraph_degseq_cold_case,
        ),
        (
            "tensorgraph_degseq_cached",
            "TensorGraph",
            False,
            "graph.degree_sequence() on a prebuilt graph whose structural caches are warm",
            "one cached degree_sequence call",
            1,
            _tensorgraph_degseq_cached_case,
        ),
        (
            "tensorgraph_move_vertex",
            "TensorGraph",
            True,
            "graph.move_vertex('v1', point): alternating positions, 5 incident indices repriced incrementally",
            "one move_vertex call",
            1,
            _tensorgraph_move_vertex_case,
        ),
        (
            "layout_anchored_min_cut",
            "anchored_min_cut",
            True,
            "anchored_min_cut(graph, 's', 't'): 6 vertices, 10 weighted edges, min cut 5 (Edmonds-Karp)",
            "one anchored_min_cut call",
            1,
            _layout_anchored_min_cut_case,
        ),
        (
            "layout_anchored_hypergraph_min_cut",
            "anchored_hypergraph_min_cut",
            True,
            "anchored_hypergraph_min_cut(graph, 'a', 'b'): 5 vertices, 7 indices (two 3-party, three 2-party, one singleton, one zero-bit), min cut 2.0 via node-splitting gadget",
            "one anchored_hypergraph_min_cut call",
            1,
            _layout_anchored_hypergraph_min_cut_case,
        ),
        (
            "layout_global_min_cut",
            "global_min_cut",
            True,
            "global_min_cut(graph) on the same 5-vertex mixed hypergraph: 4 anchored hypergraph max-flow solves, global min cut 2.0",
            "one global_min_cut call",
            1,
            _layout_global_min_cut_case,
        ),
        (
            "layout_minimum_diameter_price",
            "minimum_diameter_price",
            True,
            "minimum_diameter_price(graph) on the same 5-vertex mixed hypergraph: wraps global_min_cut, diameter-1 minimum price 2.0",
            "one minimum_diameter_price call",
            1,
            _layout_minimum_diameter_price_case,
        ),
        (
            "anchor_three_star_equilateral",
            "three_anchor_star_min_price",
            True,
            "three_anchor_star_min_price(anchors): equilateral triangle of side 1, Fermat-point branch; exact minimum sqrt(3)",
            "one three_anchor_star_min_price call",
            1,
            _anchor_three_star_equilateral_case,
        ),
        (
            "anchor_three_star_scalene",
            "three_anchor_star_min_price",
            True,
            "three_anchor_star_min_price(anchors): scalene acute triangle (0,0)-(1,0)-(0.2,0.7), Fermat-point branch",
            "one three_anchor_star_min_price call",
            1,
            _anchor_three_star_scalene_case,
        ),
        (
            "anchor_three_star_wide",
            "three_anchor_star_min_price",
            False,
            "three_anchor_star_min_price(anchors): 120-degree angle at the origin, wide-angle vertex branch; exact minimum 2.0",
            "one three_anchor_star_min_price call",
            1,
            _anchor_three_star_wide_case,
        ),
        (
            "anchor_three_star_minimizer",
            "three_anchor_star_minimizer",
            False,
            "three_anchor_star_minimizer(anchors): scalene acute triangle, Fermat point from barycentric weights",
            "one three_anchor_star_minimizer call",
            1,
            _anchor_three_star_minimizer_case,
        ),
        (
            "anchor_four_star_min_price",
            "four_anchor_star_min_price",
            True,
            "four_anchor_star_min_price(anchors): irregular convex quadrilateral (0,0)-(2,0)-(1.5,1)-(0,2); minimum is the sum of its two diagonals",
            "one four_anchor_star_min_price call",
            1,
            _anchor_four_star_min_price_case,
        ),
        (
            "anchor_four_star_minimizer",
            "four_anchor_star_minimizer",
            False,
            "four_anchor_star_minimizer(anchors): same convex quadrilateral, convex-hull ordering plus diagonal intersection",
            "one four_anchor_star_minimizer call",
            1,
            _anchor_four_star_minimizer_case,
        ),
        (
            "anchor_hull_lower_bound",
            "anchor_hull_lower_bound",
            True,
            "anchor_hull_lower_bound(graph, ['a','b','c']): 5-vertex, 10-index mixed graph; anchors a,b,c fixed and x,d free",
            "one anchor_hull_lower_bound call",
            1,
            _anchor_hull_lower_bound_case,
        ),
        (
            "anchor_numeric_single_free",
            "numeric_single_free_min_price",
            False,
            "numeric_single_free_min_price(star, 'x') on an equilateral 3-anchor star: default 60x60 nested ternary search",
            "one numeric_single_free_min_price call (default iterations)",
            1,
            _anchor_numeric_single_free_case,
        ),
        (
            "profile_price_multiset",
            "price_multiset",
            True,
            "price_multiset(graph): sorted per-index prices of the 6-vertex, 10-edge weighted layout graph",
            "one price_multiset call",
            1,
            _profile_price_multiset_case,
        ),
        (
            "profile_subset_price_multiset",
            "subset_price_multiset",
            False,
            "subset_price_multiset(graph): total prices of all 2**10 = 1024 index subsets of the same 6-vertex graph",
            "one subset_price_multiset call",
            1,
            _profile_subset_price_multiset_case,
        ),
        (
            "profile_cut_capacity",
            "cut_capacity",
            False,
            "cut_capacity(graph, ['s','a','b']): capacity of one nontrivial cut of the 6-vertex layout graph (7.0)",
            "one cut_capacity call",
            1,
            _profile_cut_capacity_case,
        ),
        (
            "profile_cut_capacity_spectrum",
            "cut_capacity_spectrum",
            True,
            "cut_capacity_spectrum(graph): all 2**5 - 1 = 31 unordered nontrivial cuts of the 6-vertex layout graph",
            "one cut_capacity_spectrum call",
            1,
            _profile_cut_capacity_spectrum_case,
        ),
        (
            "profile_induced_price",
            "induced_price",
            False,
            "induced_price(graph, ['s','a','b']): total price of the induced subgraph on three vertices (5 + sqrt(2))",
            "one induced_price call",
            1,
            _profile_induced_price_case,
        ),
        (
            "profile_induced_price_profile",
            "induced_price_profile",
            True,
            "induced_price_profile(graph): labelled S -> induced price for all 2**6 = 64 vertex subsets of the 6-vertex graph",
            "one induced_price_profile call",
            1,
            _profile_induced_price_profile_case,
        ),
        (
            "profile_induced_price_multiset",
            "induced_price_multiset",
            False,
            "induced_price_multiset(graph): sorted induced prices over all 2**6 = 64 vertex subsets",
            "one induced_price_multiset call",
            1,
            _profile_induced_price_multiset_case,
        ),
        (
            "profile_connected_price_multiset",
            "connected_price_multiset",
            False,
            "connected_price_multiset(graph): induced prices of the 50 nonempty connected vertex subsets (of 63) of the 6-vertex graph",
            "one connected_price_multiset call",
            1,
            _profile_connected_price_multiset_case,
        ),
    ]
    return [Benchmark(*spec) for spec in specs]


# ---------------------------------------------------------------------------
# Correctness guards: make sure the fixtures really exercise what we claim
# ---------------------------------------------------------------------------


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _cut_capacity(graph: TensorGraph, side: frozenset[str]) -> float:
    """Total bits of indices with at least one party on each side of a cut."""
    return sum(
        spec.bits
        for spec in graph.indices.values()
        if any(party in side for party in spec.parties)
        and not all(party in side for party in spec.parties)
    )


def _anchor_hull_price(points: list[tuple[float, float]], bits: float) -> float:
    """Independent closed-form price of an anchor hull with two or three points."""
    if len(points) < 2 or bits == 0.0:
        return 0.0
    if len(points) == 2:
        return math.dist(points[0], points[1]) * bits
    perimeter = (
        math.dist(points[0], points[1])
        + math.dist(points[1], points[2])
        + math.dist(points[2], points[0])
    )
    return 0.5 * perimeter * bits


def sanity_checks() -> dict[str, Any]:
    """Validate every benchmark fixture before any timing starts."""
    field = GF2Field(GF_DEGREE)
    _require(field.size == 64, "GF2Field(6) should have 64 elements")
    for a in range(1, field.size):
        _require(
            field.mul(a, field.inv(a)) == 1,
            f"GF(64) inverse identity failed for {a}",
        )

    ring, a, b = _bdr_data()
    _require(
        len(a.coeffs) == len(b.coeffs) == BDR_PRECISION,
        "dense fixture has wrong length",
    )
    _require(a.coeffs[0] != 0, "BdR inverse fixture needs a nonzero constant term")
    _require(ring.mul(a, ring.inverse(a)) == ring.one, "BdR inverse check failed")

    laurent, la, lb = _laurent_data()
    _require(
        len(la.terms) == 5 and len(lb.terms) == 5,
        "Laurent fixtures need 5 terms each",
    )
    _require(
        laurent.sign_action(laurent.sign_action(la)) == la,
        "Laurent sign_action must be an involution",
    )
    _require(
        laurent.mul(laurent.t, laurent.t_inv) == laurent.one,
        "t * t^-1 should be 1 in the Laurent ring",
    )

    group = UnitGroup(UNIT_MODULUS)
    chars = group.characters()
    _require(group.order == EXPECTED_UNIT_CHARACTERS, "U(60) should have order 16")
    _require(len(chars) == EXPECTED_UNIT_CHARACTERS, "expected 16 characters mod 60")
    _require(chars[0].is_principal(), "first character should be principal")

    graph = make_reference_graph()
    cycles = graph.cycles()
    _require(len(cycles) == 4, f"expected 4 simple cycles, found {len(cycles)}")
    _require(graph.degree() == Fraction(55, 3), "unexpected self-reference degree")

    env, steps = kleene_fixed_point(TRUTH_DEFINITIONS)
    _require(env == TRUTH_EXPECTED_ENV, f"unexpected truth fixed point: {env}")
    _require(steps == TRUTH_EXPECTED_STEPS, f"expected 3 iterations, got {steps}")

    unit_polar = PolarCostMeasure(lambda theta: 1.0, 0.0, 2 * math.pi)
    unit_point = unit_polar.point_total()
    unit_vector = unit_polar.vector_total()
    _require(
        math.isclose(unit_point, 1.0, rel_tol=1e-9, abs_tol=1e-9),
        f"unit-circle point_total should be 1, got {unit_point}",
    )
    _require(
        math.isclose(unit_vector[1], math.pi, rel_tol=1e-9, abs_tol=1e-9),
        f"unit-circle circle total should be pi, got {unit_vector[1]}",
    )

    e = POLAR_ELLIPSE_E
    semi_latus = 1.0 - e * e
    ellipse = PolarCostMeasure(
        lambda theta: semi_latus / (1.0 + e * math.cos(theta)),
        0.0,
        2 * math.pi,
    )
    ellipse_point = ellipse.point_total()
    ellipse_vector = ellipse.vector_total()
    expected_minor = math.sqrt(1.0 - e * e)
    _require(
        math.isclose(ellipse_point, expected_minor, rel_tol=1e-9, abs_tol=1e-9),
        f"ellipse point_total should be the semi-minor axis {expected_minor}, got {ellipse_point}",
    )
    _require(
        math.isclose(ellipse_vector[0], ellipse_point, rel_tol=1e-12, abs_tol=1e-12)
        and math.isclose(
            ellipse_vector[1], math.pi * ellipse_point, rel_tol=1e-9, abs_tol=1e-9
        ),
        f"ellipse vector_total should be proportional to (1, pi), got {ellipse_vector}",
    )

    unit_arc = _polar_arc_length_unit_measure()
    unit_arc_point = unit_arc.point_total()
    unit_arc_vector = unit_arc.vector_total()
    unit_arc_length = unit_arc.arc_length()
    _require(
        math.isclose(unit_arc_point, 1.0, rel_tol=1e-9, abs_tol=1e-9),
        f"unit-circle arc-length point_total should be 1, got {unit_arc_point}",
    )
    _require(
        math.isclose(unit_arc_vector[1], math.pi, rel_tol=1e-9, abs_tol=1e-9),
        f"unit-circle arc-length circle total should be pi, got {unit_arc_vector}",
    )
    _require(
        math.isclose(unit_arc_length, 2.0 * math.pi, rel_tol=1e-9, abs_tol=1e-9),
        f"unit-circle arc_length should be 2*pi, got {unit_arc_length}",
    )

    ellipse_arc = _polar_arc_length_ellipse_measure(analytic_prime=True)
    ellipse_arc_vector = ellipse_arc.vector_total()
    ellipse_arc_length = ellipse_arc.arc_length()
    _require(
        math.isclose(ellipse_arc_vector[0], 1.0, rel_tol=1e-9, abs_tol=1e-9)
        and math.isclose(ellipse_arc_vector[1], math.pi, rel_tol=1e-9, abs_tol=1e-9),
        "normalized arc-length ellipse vector_total should be (1, pi), "
        f"got {ellipse_arc_vector}",
    )
    # Independent perimeter check: parametrize the ellipse with semi-axes
    # a=1 and b=sqrt(1-e^2), then integrate ds = sqrt(a^2 sin^2 t + b^2 cos^2 t) dt.
    panels = 4096
    step = 2.0 * math.pi / panels
    perimeter = 0.0
    for index in range(panels + 1):
        angle = index * step
        weight = 1.0 if index in (0, panels) else (4.0 if index % 2 else 2.0)
        perimeter += weight * math.sqrt(
            1.0 - e * e * math.cos(angle) * math.cos(angle)
        )
    perimeter *= step / 3.0
    _require(
        math.isclose(ellipse_arc_length, perimeter, rel_tol=1e-8, abs_tol=1e-8),
        f"ellipse arc_length should be its perimeter {perimeter}, got {ellipse_arc_length}",
    )
    ellipse_arc_numeric = _polar_arc_length_ellipse_measure(analytic_prime=False)
    ellipse_arc_numeric_vector = ellipse_arc_numeric.vector_total()
    _require(
        math.isclose(
            ellipse_arc_numeric_vector[0],
            ellipse_arc_vector[0],
            rel_tol=1e-6,
            abs_tol=1e-6,
        ),
        "finite-difference and analytic arc-length vector_total must agree: "
        f"{ellipse_arc_numeric_vector} vs {ellipse_arc_vector}",
    )

    tensor_graph = make_tensor_graph()
    expected_total = 11.5 + 1.0 + math.sqrt(2.0) / 2.0
    _require(len(tensor_graph.layout) == 8, "tensor graph fixture should have 8 vertices")
    _require(
        len(tensor_graph.indices) == 12,
        "tensor graph fixture should have 12 indices",
    )
    _require(
        math.isclose(
            tensor_graph.total_price(), expected_total, rel_tol=1e-12, abs_tol=1e-12
        ),
        f"unexpected TensorGraph total price: {tensor_graph.total_price()}",
    )
    _require(
        tensor_graph.degree_sequence() == (1, 1, 2, 2, 3, 3, 3, 3),
        f"unexpected TensorGraph degree sequence: {tensor_graph.degree_sequence()}",
    )
    _require(
        tensor_graph.adjacency()["v0"] == frozenset({"v1", "v3"}),
        "parallel indices must collapse to one adjacency entry",
    )
    _require(
        len(tensor_graph.binary_edges()) == 10
        and len(tensor_graph.hyperedges()) == 12,
        "TensorGraph should keep 10 binary indices and 12 total indices",
    )
    moved = make_tensor_graph()
    unchanged_price = moved.index_price("e26")
    moved.move_vertex("v1", (1.0, 2.0))
    rebuilt = TensorGraph(dict(moved.layout), moved.indices)
    _require(
        moved.index_price("e26") == unchanged_price,
        "move_vertex must not touch non-incident index prices",
    )
    _require(
        math.isclose(
            moved.total_price(), rebuilt.total_price(), rel_tol=1e-12, abs_tol=1e-12
        ),
        "move_vertex incremental total disagrees with a fresh TensorGraph",
    )

    layout_graph = make_layout_graph()
    cut_value, source_side = anchored_min_cut(layout_graph, "s", "t")
    _require(
        math.isclose(cut_value, LAYOUT_MIN_CUT_EXPECTED, rel_tol=1e-9, abs_tol=1e-9),
        f"unexpected anchored min cut value: {cut_value}",
    )
    _require(
        "s" in source_side and "t" not in source_side,
        "anchored_min_cut must return a source side separating s and t",
    )
    cut_by_side = sum(
        spec.bits
        for spec in layout_graph.indices.values()
        if len(spec.parties) == 2
        and (spec.parties[0] in source_side) != (spec.parties[1] in source_side)
    )
    _require(
        math.isclose(cut_by_side, cut_value, rel_tol=1e-9, abs_tol=1e-9),
        "source side does not realize the reported cut value",
    )
    collapsed = TensorGraph(
        {
            vertex: ((0.0, 0.0) if vertex in source_side else (1.0, 0.0))
            for vertex in layout_graph.layout
        },
        layout_graph.indices,
    )
    _require(
        math.isclose(
            collapsed.total_price(), cut_value, rel_tol=1e-9, abs_tol=1e-9
        ),
        "collapsed two-anchor layout does not realize the min-cut value",
    )

    hypergraph = make_hypergraph_layout()
    vertices = list(hypergraph.layout)
    _require(
        len(vertices) == 5 and len(hypergraph.indices) == 7,
        "hypergraph fixture should have 5 vertices and 7 indices",
    )
    hyper_anchor_value, hyper_anchor_side = anchored_hypergraph_min_cut(
        hypergraph, "a", "b"
    )
    hyper_anchor_brute = min(
        _cut_capacity(hypergraph, frozenset(chosen))
        for count in range(1, len(vertices))
        for chosen in itertools.combinations(vertices, count)
        if "a" in chosen and "b" not in chosen
    )
    _require(
        math.isclose(
            hyper_anchor_value,
            HYPERGRAPH_ANCHORED_CUT_EXPECTED,
            rel_tol=1e-9,
            abs_tol=1e-9,
        )
        and math.isclose(
            hyper_anchor_value, hyper_anchor_brute, rel_tol=1e-9, abs_tol=1e-9
        ),
        f"anchored hypergraph cut should be 2.0, got {hyper_anchor_value} "
        f"(brute force {hyper_anchor_brute})",
    )
    _require(
        "a" in hyper_anchor_side and "b" not in hyper_anchor_side,
        "anchored_hypergraph_min_cut must separate a from b",
    )
    _require(
        math.isclose(
            _cut_capacity(hypergraph, hyper_anchor_side),
            hyper_anchor_value,
            rel_tol=1e-9,
            abs_tol=1e-9,
        ),
        "anchored hypergraph source side does not realize the reported cut",
    )

    global_value, global_side = global_min_cut(hypergraph)
    global_brute = min(
        _cut_capacity(hypergraph, frozenset(chosen))
        for count in range(1, len(vertices))
        for chosen in itertools.combinations(vertices, count)
    )
    _require(
        math.isclose(
            global_value, HYPERGRAPH_GLOBAL_CUT_EXPECTED, rel_tol=1e-9, abs_tol=1e-9
        )
        and math.isclose(global_value, global_brute, rel_tol=1e-9, abs_tol=1e-9),
        f"global hypergraph cut should be 2.0, got {global_value} "
        f"(brute force {global_brute})",
    )
    _require(
        vertices[0] in global_side and 0 < len(global_side) < len(vertices),
        "global_min_cut side must be a nontrivial side containing the first vertex",
    )
    _require(
        math.isclose(
            _cut_capacity(hypergraph, global_side),
            global_value,
            rel_tol=1e-9,
            abs_tol=1e-9,
        ),
        "global_min_cut side does not realize the reported cut",
    )
    diameter_value = minimum_diameter_price(hypergraph)
    _require(
        math.isclose(
            diameter_value,
            HYPERGRAPH_GLOBAL_CUT_EXPECTED,
            rel_tol=1e-9,
            abs_tol=1e-9,
        ),
        f"minimum diameter-1 price should be 2.0, got {diameter_value}",
    )
    collapsed_hypergraph = TensorGraph(
        {
            vertex: ((0.0, 0.0) if vertex in global_side else (1.0, 0.0))
            for vertex in vertices
        },
        hypergraph.indices,
    )
    collapsed_diameter = max(
        math.dist(point, other)
        for point in collapsed_hypergraph.layout.values()
        for other in collapsed_hypergraph.layout.values()
    )
    _require(
        math.isclose(collapsed_diameter, 1.0, rel_tol=1e-12, abs_tol=1e-12)
        and math.isclose(
            collapsed_hypergraph.total_price(),
            diameter_value,
            rel_tol=1e-9,
            abs_tol=1e-9,
        ),
        "collapsed hypergraph layout does not realize the diameter-1 minimum",
    )

    # --- layout_anchors: three/four-anchor stars and the anchor-hull bound ---
    eq_value = three_anchor_star_min_price(ANCHOR_EQUILATERAL)
    _require(
        math.isclose(eq_value, math.sqrt(3.0), rel_tol=1e-12, abs_tol=1e-12),
        f"equilateral three-anchor star should be sqrt(3), got {eq_value}",
    )
    scalene_a = math.dist(ANCHOR_SCALENE[1], ANCHOR_SCALENE[2])
    scalene_b = math.dist(ANCHOR_SCALENE[2], ANCHOR_SCALENE[0])
    scalene_c = math.dist(ANCHOR_SCALENE[0], ANCHOR_SCALENE[1])
    scalene_area = 0.5 * abs(
        (ANCHOR_SCALENE[1][0] - ANCHOR_SCALENE[0][0])
        * (ANCHOR_SCALENE[2][1] - ANCHOR_SCALENE[0][1])
        - (ANCHOR_SCALENE[1][1] - ANCHOR_SCALENE[0][1])
        * (ANCHOR_SCALENE[2][0] - ANCHOR_SCALENE[0][0])
    )
    scalene_expected = math.sqrt(
        (
            scalene_a**2
            + scalene_b**2
            + scalene_c**2
            + 4.0 * math.sqrt(3.0) * scalene_area
        )
        / 2.0
    )
    scalene_value = three_anchor_star_min_price(ANCHOR_SCALENE)
    _require(
        math.isclose(scalene_value, scalene_expected, rel_tol=1e-12, abs_tol=1e-12),
        f"scalene three-anchor star should be {scalene_expected}, got {scalene_value}",
    )
    scalene_point = three_anchor_star_minimizer(ANCHOR_SCALENE)
    _require(
        math.isclose(
            sum(math.dist(scalene_point, anchor) for anchor in ANCHOR_SCALENE),
            scalene_value,
            rel_tol=1e-9,
            abs_tol=1e-9,
        ),
        "three_anchor_star_minimizer does not realise three_anchor_star_min_price",
    )
    wide_value = three_anchor_star_min_price(ANCHOR_WIDE)
    _require(
        wide_value == 2.0
        and three_anchor_star_minimizer(ANCHOR_WIDE) == ANCHOR_WIDE[0],
        "a 120-degree three-anchor star should be 2.0 at the origin vertex, "
        f"got {wide_value}",
    )
    quad_expected = math.dist(ANCHOR_QUAD[0], ANCHOR_QUAD[2]) + math.dist(
        ANCHOR_QUAD[1], ANCHOR_QUAD[3]
    )
    quad_value = four_anchor_star_min_price(ANCHOR_QUAD)
    _require(
        math.isclose(quad_value, quad_expected, rel_tol=1e-12, abs_tol=1e-12),
        "four-anchor quadrilateral star should be the diagonal sum "
        f"{quad_expected}, got {quad_value}",
    )
    _require(
        math.isclose(
            four_anchor_star_min_price(tuple(reversed(ANCHOR_QUAD))),
            quad_value,
            rel_tol=1e-12,
            abs_tol=1e-12,
        ),
        "four_anchor_star_min_price should not depend on the order of the anchors",
    )
    quad_point = four_anchor_star_minimizer(ANCHOR_QUAD)
    _require(
        math.isclose(
            sum(math.dist(quad_point, anchor) for anchor in ANCHOR_QUAD),
            quad_value,
            rel_tol=1e-9,
            abs_tol=1e-9,
        ),
        "four_anchor_star_minimizer does not realise four_anchor_star_min_price",
    )
    star_graph = make_anchor_star_graph()
    numeric_value, numeric_point = numeric_single_free_min_price(star_graph, "x")
    _require(
        math.isclose(
            numeric_value,
            sum(math.dist(numeric_point, anchor) for anchor in ANCHOR_EQUILATERAL),
            rel_tol=1e-12,
            abs_tol=1e-12,
        ),
        "numeric_single_free_min_price returned a value not attained by its point",
    )
    _require(
        numeric_value >= eq_value - 1e-9
        and math.isclose(numeric_value, eq_value, rel_tol=1e-6, abs_tol=1e-6),
        "numeric single-free minimum should approximate sqrt(3) from above, "
        f"got {numeric_value}",
    )
    hull_graph = make_hull_bound_graph()
    hull_value = anchor_hull_lower_bound(hull_graph, HULL_FIXED_ANCHORS)
    hull_fixed_set = frozenset(HULL_FIXED_ANCHORS)
    hull_expected = math.fsum(
        _anchor_hull_price(
            [
                hull_graph.layout[party]
                for party in spec.parties
                if party in hull_fixed_set
            ],
            spec.bits,
        )
        for spec in hull_graph.indices.values()
    )
    _require(
        math.isclose(hull_value, hull_expected, rel_tol=1e-12, abs_tol=1e-12),
        f"anchor_hull_lower_bound should be {hull_expected}, got {hull_value}",
    )
    hull_all_fixed = anchor_hull_lower_bound(hull_graph, tuple(hull_graph.layout))
    _require(
        math.isclose(
            hull_all_fixed,
            hull_graph.total_price(),
            rel_tol=1e-12,
            abs_tol=1e-12,
        ),
        "fixing every vertex must make anchor_hull_lower_bound equal the total price",
    )
    _require(
        hull_value <= hull_graph.total_price() + 1e-12,
        "anchor_hull_lower_bound must not exceed the price of the current layout",
    )
    _require(
        anchor_hull_lower_bound(hull_graph, ()) == 0.0,
        "anchor_hull_lower_bound with no fixed vertices should be 0.0",
    )

    # --- price_profile on the 6-vertex, 10-edge weighted layout graph ---
    profile_graph = make_layout_graph()
    profile_vertices = list(profile_graph.layout)
    profile_total = profile_graph.total_price()
    profile_expected_total = 17.0 + 5.0 * math.sqrt(2.0)
    _require(
        len(profile_graph.layout) == 6
        and len(profile_graph.indices) == 10
        and all(len(spec.parties) == 2 for spec in profile_graph.indices.values()),
        "price-profile fixture should have 6 vertices and 10 two-party indices",
    )
    _require(
        math.isclose(
            profile_total,
            profile_expected_total,
            rel_tol=1e-12,
            abs_tol=1e-12,
        ),
        f"layout fixture total price should be 17 + 5*sqrt(2), got {profile_total}",
    )
    index_prices = price_multiset(profile_graph)
    _require(
        len(index_prices) == 10
        and index_prices == tuple(sorted(index_prices))
        and index_prices == tuple(sorted(profile_graph.prices().values())),
        "price_multiset should be the sorted per-index prices of the fixture",
    )
    _require(
        math.isclose(sum(index_prices), profile_total, rel_tol=1e-12, abs_tol=1e-12),
        "price_multiset should sum to the total price",
    )
    subset_prices = subset_price_multiset(profile_graph)
    independent_subset_prices = tuple(
        sorted(
            math.fsum(chosen)
            for size in range(len(index_prices) + 1)
            for chosen in itertools.combinations(index_prices, size)
        )
    )
    _require(
        len(subset_prices) == 2**10 == 1024
        and len(independent_subset_prices) == len(subset_prices)
        and all(
            math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12)
            for actual, expected in zip(subset_prices, independent_subset_prices)
        ),
        "subset_price_multiset does not match all subset sums of the price multiset",
    )
    _require(
        subset_prices[0] == 0.0
        and math.isclose(
            subset_prices[-1], profile_total, rel_tol=1e-12, abs_tol=1e-12
        )
        and math.isclose(
            math.fsum(subset_prices),
            2 ** (len(index_prices) - 1) * profile_total,
            rel_tol=1e-12,
            abs_tol=1e-9,
        ),
        "subset_price_multiset extremes/sum do not match the subset-sum identities",
    )
    cut_value = cut_capacity(profile_graph, PROFILE_SUBSET)
    _require(
        math.isclose(cut_value, 7.0, rel_tol=1e-12, abs_tol=1e-12)
        and math.isclose(
            cut_value,
            _cut_capacity(profile_graph, frozenset(PROFILE_SUBSET)),
            rel_tol=1e-12,
            abs_tol=1e-12,
        ),
        f"cut_capacity on ['s','a','b'] should be 7.0, got {cut_value}",
    )
    spectrum = cut_capacity_spectrum(profile_graph)
    profile_root = profile_vertices[0]
    independent_spectrum = tuple(
        sorted(
            _cut_capacity(profile_graph, frozenset((profile_root, *chosen)))
            for size in range(len(profile_vertices))
            for chosen in itertools.combinations(profile_vertices[1:], size)
            if size != len(profile_vertices) - 1
        )
    )
    total_bit_weight = math.fsum(spec.bits for spec in profile_graph.indices.values())
    global_cut_value, _global_cut_side = global_min_cut(profile_graph)
    _require(
        len(spectrum) == 2 ** (len(profile_vertices) - 1) - 1 == 31
        and spectrum == tuple(sorted(spectrum))
        and spectrum == independent_spectrum,
        "cut_capacity_spectrum does not match brute-force cut enumeration",
    )
    _require(
        spectrum[0] == 5.0
        and math.isclose(spectrum[0], global_cut_value, rel_tol=1e-12, abs_tol=1e-12)
        and spectrum[-1] == 17.0
        and math.isclose(
            math.fsum(spectrum),
            2 ** (len(profile_vertices) - 2) * total_bit_weight,
            rel_tol=1e-12,
            abs_tol=1e-12,
        ),
        "unexpected cut-capacity spectrum extremes/sum: "
        f"{spectrum[0]}..{spectrum[-1]}",
    )
    moved_profile_graph = TensorGraph(
        {vertex: (0.0, 0.0) for vertex in profile_vertices}, profile_graph.indices
    )
    _require(
        cut_capacity_spectrum(moved_profile_graph) == spectrum,
        "cut_capacity_spectrum must not depend on vertex positions",
    )
    induced_value = induced_price(profile_graph, PROFILE_SUBSET)
    expected_induced = 5.0 + math.sqrt(2.0)
    _require(
        math.isclose(induced_value, expected_induced, rel_tol=1e-12, abs_tol=1e-12)
        and induced_price(profile_graph, []) == 0.0,
        f"induced_price on ['s','a','b'] should be 5 + sqrt(2), got {induced_value}",
    )
    profile = induced_price_profile(profile_graph)
    _require(
        len(profile) == 2 ** len(profile_vertices) == 64
        and all(isinstance(key, frozenset) for key in profile)
        and profile[frozenset()] == 0.0
        and math.isclose(
            profile[frozenset(profile_vertices)],
            profile_total,
            rel_tol=1e-12,
            abs_tol=1e-12,
        )
        and math.isclose(
            profile[frozenset(PROFILE_SUBSET)],
            induced_value,
            rel_tol=1e-12,
            abs_tol=1e-12,
        ),
        "induced_price_profile has the wrong keys or endpoint values",
    )
    party_prices: dict[frozenset[str], float] = {}
    for name, spec in profile_graph.indices.items():
        key = frozenset(spec.parties)
        party_prices[key] = party_prices.get(key, 0.0) + profile_graph.prices()[name]
    for subset, value in profile.items():
        zeta_value = math.fsum(
            price for party_set, price in party_prices.items() if party_set <= subset
        )
        _require(
            math.isclose(value, zeta_value, rel_tol=1e-12, abs_tol=1e-12),
            f"induced_price_profile value for {set(subset)} disagrees with the zeta sum",
        )
    _require(
        all(
            profile[small] <= profile[large] + 1e-12
            for small in profile
            for large in profile
            if small <= large
        ),
        "induced prices must be monotone under vertex-set inclusion",
    )
    induced_multiset = induced_price_multiset(profile_graph)
    _require(
        induced_multiset == tuple(sorted(profile.values()))
        and len(induced_multiset) == 64
        and induced_multiset[0] == 0.0
        and math.isclose(
            induced_multiset[-1], profile_total, rel_tol=1e-12, abs_tol=1e-12
        ),
        "induced_price_multiset should be the sorted induced_price_profile values",
    )
    connected_multiset = connected_price_multiset(profile_graph)
    adjacency = profile_graph.adjacency()
    independent_connected: list[float] = []
    for size in range(1, len(profile_vertices) + 1):
        for chosen in itertools.combinations(profile_vertices, size):
            chosen_set = set(chosen)
            reached = {chosen[0]}
            frontier = [chosen[0]]
            while frontier:
                vertex = frontier.pop()
                for neighbour in adjacency[vertex]:
                    if neighbour in chosen_set and neighbour not in reached:
                        reached.add(neighbour)
                        frontier.append(neighbour)
            if reached != chosen_set:
                continue
            independent_connected.append(
                math.fsum(
                    profile_graph.prices()[name]
                    for name, spec in profile_graph.indices.items()
                    if all(party in chosen_set for party in spec.parties)
                )
            )
    connected_expected = tuple(sorted(independent_connected))
    _require(
        connected_multiset == connected_expected
        and len(connected_multiset) == 50
        and connected_multiset[0] == 0.0
        and math.isclose(
            connected_multiset[-1], profile_total, rel_tol=1e-12, abs_tol=1e-12
        ),
        "connected_price_multiset does not match the brute-force connected subsets",
    )

    return {
        "gf2field6_all_nonzero_inverses": True,
        "bdr8_inverse_roundtrip": True,
        "laurent_sign_action_involution": True,
        "unitgroup60_character_count": len(chars),
        "selfref_simple_cycles": len(cycles),
        "selfref_degree": str(graph.degree()),
        "truth_iterations": steps,
        "polar_unit_point_total": unit_point,
        "polar_ellipse_point_total": ellipse_point,
        "tensorgraph_index_count": len(tensor_graph.indices),
        "tensorgraph_degree_sequence": list(tensor_graph.degree_sequence()),
        "tensorgraph_total_price": tensor_graph.total_price(),
        "layout_min_cut_value": cut_value,
        "layout_source_side_size": len(source_side),
        "polar_arc_length_unit_point_total": unit_arc_point,
        "polar_arc_length_ellipse_point_total": ellipse_arc_vector[0],
        "polar_arc_length_ellipse_length": ellipse_arc_length,
        "layout_anchored_hypergraph_cut_value": hyper_anchor_value,
        "layout_global_cut_value": global_value,
        "layout_minimum_diameter_price": diameter_value,
        "anchor_three_star_equilateral_value": eq_value,
        "anchor_three_star_scalene_value": scalene_value,
        "anchor_three_star_wide_value": wide_value,
        "anchor_four_star_quad_value": quad_value,
        "anchor_numeric_single_free_value": numeric_value,
        "anchor_hull_lower_bound_value": hull_value,
        "profile_index_count": len(index_prices),
        "profile_total_price": profile_total,
        "profile_subset_price_multiset_size": len(subset_prices),
        "profile_cut_capacity_value": cut_value,
        "profile_cut_capacity_spectrum_size": len(spectrum),
        "profile_min_cut_value": spectrum[0],
        "profile_max_cut_value": spectrum[-1],
        "profile_induced_price_value": induced_value,
        "profile_induced_price_profile_size": len(profile),
        "profile_connected_price_multiset_size": len(connected_multiset),
    }


# ---------------------------------------------------------------------------
# Environment, measurement, reporting
# ---------------------------------------------------------------------------


def _cpu_name() -> str | None:
    """Best-effort CPU marketing name on Windows (registry, stdlib only)."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
    except ImportError:  # pragma: no cover - non-Windows
        return None
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
        ) as key:
            name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
        return str(name).strip()
    except OSError:  # pragma: no cover - registry unavailable
        return None


def collect_environment(repeat: int) -> dict[str, Any]:
    return {
        "timestamp_local": datetime.now().astimezone().isoformat(timespec="seconds"),
        "python_version": platform.python_version(),
        "python_build": " ".join(str(part) for part in platform.python_build()),
        "python_compiler": platform.python_compiler(),
        "python_implementation": platform.python_implementation(),
        "python_executable": sys.executable,
        "f2toy_version": f2toy.__version__,
        "os_system": platform.system(),
        "os_release": platform.release(),
        "os_version": platform.version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor() or None,
        "cpu_name": _cpu_name(),
        "cpu_count_logical": os.cpu_count(),
        "timer": "timeit + time.perf_counter",
        "repeats": repeat,
    }


def measure(case: Benchmark, repeat: int) -> dict[str, Any]:
    """Calibrate a repeat count with timeit.autorange, then time `repeat` runs."""
    fn = case.make()
    fn()  # untimed warm-up (and fixture self-test)
    timer = timeit.Timer(fn, timer=timeit.default_timer)
    number, _calibration_seconds = timer.autorange()
    samples = timer.repeat(repeat=repeat, number=number)
    per_op = [elapsed / number / case.ops_per_call for elapsed in samples]
    mean = statistics.fmean(per_op)
    stdev = statistics.stdev(per_op) if len(per_op) > 1 else 0.0
    return {
        "name": case.name,
        "group": case.group,
        "kind": "primary" if case.primary else "aux",
        "workload": case.workload,
        "unit": case.unit,
        "ops_per_call": case.ops_per_call,
        "iterations_per_repeat": number,
        "repeat": repeat,
        "samples_s": samples,
        "best_per_op_s": min(per_op),
        "mean_per_op_s": mean,
        "stdev_per_op_s": stdev,
        "relative_stdev": stdev / mean if mean else 0.0,
    }


def format_time(seconds: float) -> str:
    if seconds < 1e-6:
        return f"{seconds * 1e9:.1f} ns"
    if seconds < 1e-3:
        return f"{seconds * 1e6:.3f} us"
    return f"{seconds * 1e3:.3f} ms"


def print_table(results: list[dict[str, Any]], env: dict[str, Any]) -> None:
    print(f"f2toy {env['f2toy_version']} microbenchmarks")
    print(
        f"Python {env['python_version']} ({env['python_compiler']}; "
        f"{env['python_implementation']}) on {env['platform']}"
    )
    cpu = env.get("cpu_name") or env.get("processor") or "unknown CPU"
    print(f"CPU: {cpu} (logical cores: {env['cpu_count_logical']})")
    print(
        f"timer: {env['timer']}; repeats: {env['repeats']}; "
        "times are per operation (best = minimum repeat)"
    )
    print()
    header = (
        f"{'benchmark':<33} {'kind':<8} {'ops/call':>9} "
        f"{'best/op':>12} {'mean/op':>12} {'rel.stdev':>10}"
    )
    print(header)
    print("-" * len(header))
    for row in results:
        print(
            f"{row['name']:<33} {row['kind']:<8} {row['ops_per_call']:>9} "
            f"{format_time(row['best_per_op_s']):>12} "
            f"{format_time(row['mean_per_op_s']):>12} "
            f"{row['relative_stdev'] * 100:>9.1f}%"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Standard-library timeit microbenchmarks for f2toy."
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=5,
        help="timeit repeats per benchmark (default: 5)",
    )
    parser.add_argument(
        "--filter",
        default=None,
        metavar="SUBSTR[,SUBSTR...]",
        help="only run benchmarks whose name contains one of these substrings",
    )
    parser.add_argument(
        "--json",
        default=None,
        metavar="PATH",
        help="also write environment + results as JSON to PATH",
    )
    parser.add_argument(
        "--sanitize-paths",
        action="store_true",
        help=(
            "write '<runtime-python>' instead of the absolute interpreter path "
            "in the JSON environment block"
        ),
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list benchmark names and exit",
    )
    args = parser.parse_args(argv)
    if args.repeat < 1:
        parser.error("--repeat must be >= 1")

    cases = build_cases()
    if args.list:
        for case in cases:
            kind = "primary" if case.primary else "aux"
            print(f"{case.name:<33} {kind:<8} {case.workload}")
        return 0

    if args.filter:
        needles = [n.strip().lower() for n in args.filter.split(",") if n.strip()]
        cases = [c for c in cases if any(n in c.name.lower() for n in needles)]
        if not cases:
            parser.error(f"--filter {args.filter!r} matched no benchmark")

    sanity = sanity_checks()
    print("sanity checks: OK", flush=True)
    env = collect_environment(args.repeat)
    results: list[dict[str, Any]] = []
    for index, case in enumerate(cases, start=1):
        print(f"[{index}/{len(cases)}] {case.name}", file=sys.stderr, flush=True)
        results.append(measure(case, args.repeat))

    print()
    print_table(results, env)
    print()
    print(
        "Note: single-machine microbenchmark baseline; numbers vary with CPU "
        "frequency, background load, and Python build."
    )

    if args.json:
        output_env = (
            {**env, "python_executable": "<runtime-python>"}
            if args.sanitize_paths
            else env
        )
        payload = {"environment": output_env, "sanity": sanity, "results": results}
        out_path = Path(args.json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

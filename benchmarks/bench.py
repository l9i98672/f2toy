#!/usr/bin/env python3
"""Standard-library microbenchmarks for f2toy.

Usage (from the repository root):

    python benchmarks/bench.py
    python benchmarks/bench.py --repeat 7 --json benchmarks/baseline.json
    python benchmarks/bench.py --filter gf2

The script imports ``f2toy`` from this checkout (no installation needed) and
only uses the standard library: ``timeit`` with ``time.perf_counter``.  Every
case calls the public API on fixed, representative inputs.  The reported
per-operation times are *relative baselines* for this checkout, not a
performance guarantee.
"""

from __future__ import annotations

import argparse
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
    anchored_min_cut,
    conj_expr,
    const,
    kleene_fixed_point,
    neg_expr,
    var,
)

GF_DEGREE = 6
BDR_PRECISION = 8
UNIT_MODULUS = 60
EXPECTED_UNIT_CHARACTERS = 16
POLAR_ELLIPSE_E = 0.6
LAYOUT_MIN_CUT_EXPECTED = 5.0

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
    ]
    return [Benchmark(*spec) for spec in specs]


# ---------------------------------------------------------------------------
# Correctness guards: make sure the fixtures really exercise what we claim
# ---------------------------------------------------------------------------


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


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
        payload = {"environment": env, "sanity": sanity, "results": results}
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

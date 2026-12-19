"""Tests for the layout = cut theorems (anchored, hypergraph, diameter 1)."""

import itertools
import math
import unittest

from f2toy import (
    SharedIndex,
    TensorGraph,
    anchored_min_cut,
    minimum_anchored_price,
)
from f2toy.layout import (
    anchored_hypergraph_min_cut,
    global_min_cut,
    minimum_anchored_hypergraph_price,
    minimum_diameter_price,
)


def _cut_value(graph, side):
    """Total bits of indices with at least one party on each side."""
    total = 0.0
    for spec in graph.indices.values():
        flags = [party in side for party in spec.parties]
        if any(flags) and not all(flags):
            total += spec.bits
    return total


def _brute_force_cut(graph, source=None, sink=None):
    """Minimum cut value by enumerating all nontrivial bipartitions."""
    vertices = list(graph.layout)
    best = None
    for count in range(1, len(vertices)):
        for chosen in itertools.combinations(vertices, count):
            side = frozenset(chosen)
            if source is not None and source not in side:
                continue
            if sink is not None and sink in side:
                continue
            value = _cut_value(graph, side)
            if best is None or value < best:
                best = value
    return best


def _diameter(layout):
    return max(math.dist(p, q) for p in layout.values() for q in layout.values())


def _collapsed(graph, side):
    """Put ``side`` at (0, 0) and its complement at (1, 0)."""
    layout = {
        vertex: ((0.0, 0.0) if vertex in side else (1.0, 0.0))
        for vertex in graph.layout
    }
    return TensorGraph(layout, graph.indices)


def _mixed_hypergraph():
    """Five vertices, 2- and 3-party indices, one singleton, one zero-bit index."""
    vertices = ("a", "b", "c", "d", "e")
    return TensorGraph(
        layout={v: (float(i), 0.0) for i, v in enumerate(vertices)},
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


class TestAnchoredMinimumLayout(unittest.TestCase):
    def test_weighted_path_and_parallel_edges(self):
        path = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (2.0, 0.0)},
            indices={
                "ab": SharedIndex(("a", "b"), bits=1.0),
                "bc": SharedIndex(("b", "c"), bits=2.0),
            },
        )
        value, side = anchored_min_cut(path, "a", "c")
        self.assertAlmostEqual(value, 1.0, places=9)
        self.assertIn("a", side)
        self.assertNotIn("c", side)
        self.assertAlmostEqual(path.indices["ab"].bits, 1.0)

        parallel = TensorGraph(
            layout={"s": (0.0, 0.0), "t": (1.0, 0.0)},
            indices={
                "e1": SharedIndex(("s", "t"), bits=2.0),
                "e2": SharedIndex(("s", "t"), bits=3.0),
            },
        )
        self.assertAlmostEqual(
            minimum_anchored_price(parallel, "s", "t"), 5.0, places=9
        )

    def test_complete_graph_and_collapsed_layout(self):
        vertices = ("s", "t", "x", "y")
        graph = TensorGraph(
            layout={v: (0.0, 0.0) for v in vertices},
            indices={
                f"{u}{v}": SharedIndex((u, v))
                for i, u in enumerate(vertices)
                for v in vertices[i + 1 :]
            },
        )
        value, source_side = anchored_min_cut(graph, "s", "t")
        self.assertAlmostEqual(value, 3.0, places=9)
        self.assertIn("s", source_side)
        self.assertNotIn("t", source_side)
        collapsed = {
            v: ((0.0, 0.0) if v in source_side else (1.0, 0.0)) for v in graph.layout
        }
        realized = TensorGraph(collapsed, graph.indices)
        self.assertAlmostEqual(realized.total_price(), value, places=9)

    def test_disconnected_and_singletons(self):
        graph = TensorGraph(
            layout={"s": (0.0, 0.0), "a": (1.0, 0.0), "t": (2.0, 0.0)},
            indices={"sa": SharedIndex(("s", "a"), bits=2.0)},
        )
        value, side = anchored_min_cut(graph, "s", "t")
        self.assertEqual(value, 0.0)
        self.assertIn("s", side)
        self.assertIn("a", side)
        self.assertNotIn("t", side)

        singleton = TensorGraph(
            layout={"s": (0.0, 0.0), "t": (1.0, 0.0)},
            indices={"only": SharedIndex(("s",), bits=4.0)},
        )
        self.assertEqual(minimum_anchored_price(singleton, "s", "t"), 0.0)

    def test_validation(self):
        hyperedge = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.5, 1.0)},
            indices={"tri": SharedIndex(("a", "b", "c"))},
        )
        with self.assertRaises(ValueError):
            anchored_min_cut(hyperedge, "a", "b")
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0)},
            indices={},
        )
        with self.assertRaises(KeyError):
            anchored_min_cut(graph, "a", "missing")
        with self.assertRaises(KeyError):
            anchored_min_cut(graph, "missing", "b")
        with self.assertRaises(ValueError):
            anchored_min_cut(graph, "a", "a")


class TestAnchoredHypergraphLayout(unittest.TestCase):
    def test_three_party_hyperedge(self):
        graph = TensorGraph(
            layout={
                "a": (0.0, 0.0),
                "b": (1.0, 0.0),
                "c": (0.5, math.sqrt(3.0) / 2.0),
            },
            indices={"abc": SharedIndex(("a", "b", "c"), bits=2.0)},
        )
        # Equilateral side 1: half-perimeter 1.5, times 2 bits.
        self.assertAlmostEqual(graph.total_price(), 3.0, places=9)
        value, side = anchored_hypergraph_min_cut(graph, "a", "b")
        self.assertAlmostEqual(value, 2.0, places=9)
        self.assertAlmostEqual(
            minimum_anchored_hypergraph_price(graph, "a", "b"), 2.0, places=9
        )
        self.assertIn("a", side)
        self.assertNotIn("b", side)
        self.assertAlmostEqual(_cut_value(graph, side), value, places=9)
        realized = _collapsed(graph, side)
        self.assertEqual(_diameter(realized.layout), 1.0)
        self.assertAlmostEqual(realized.total_price(), value, places=9)
        # The non-collapsed equilateral placement cannot beat the cut value.
        self.assertGreaterEqual(graph.total_price(), value)

        collinear = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.4, 0.0)},
            indices={"abc": SharedIndex(("a", "b", "c"), bits=2.0)},
        )
        self.assertAlmostEqual(collinear.total_price(), 2.0, places=9)
        self.assertAlmostEqual(
            minimum_anchored_hypergraph_price(collinear, "a", "b"),
            2.0,
            places=9,
        )

    def test_matches_brute_force_for_every_anchor_pair(self):
        graph = _mixed_hypergraph()
        vertices = list(graph.layout)
        # Hand check: cut at {a} pays abc (1.5) + ae (1.0) = 2.5.
        self.assertAlmostEqual(
            minimum_anchored_hypergraph_price(graph, "a", "d"), 2.5, places=9
        )
        for source, sink in itertools.permutations(vertices, 2):
            value, side = anchored_hypergraph_min_cut(graph, source, sink)
            expected = _brute_force_cut(graph, source, sink)
            self.assertAlmostEqual(value, expected, places=9)
            self.assertIn(source, side)
            self.assertNotIn(sink, side)
            self.assertAlmostEqual(_cut_value(graph, side), value, places=9)
            realized = _collapsed(graph, side)
            self.assertEqual(_diameter(realized.layout), 1.0)
            self.assertAlmostEqual(realized.total_price(), value, places=9)

    def test_binary_indices_reduce_to_anchored_min_cut(self):
        vertices = ("s", "t", "x", "y")
        graph = TensorGraph(
            layout={v: (float(i), 0.0) for i, v in enumerate(vertices)},
            indices={
                "st1": SharedIndex(("s", "t"), bits=2.0),
                "st2": SharedIndex(("s", "t"), bits=0.5),
                "sx": SharedIndex(("s", "x"), bits=1.0),
                "xt": SharedIndex(("x", "t"), bits=3.0),
                "ty": SharedIndex(("t", "y"), bits=1.5),
                "xy": SharedIndex(("x", "y"), bits=0.25),
                "yx_copy": SharedIndex(("y", "x"), bits=0.75),
                "zero": SharedIndex(("s", "y"), bits=0.0),
            },
        )
        for source, sink in itertools.permutations(vertices, 2):
            expected = _brute_force_cut(graph, source, sink)
            binary_value, binary_side = anchored_min_cut(graph, source, sink)
            value, side = anchored_hypergraph_min_cut(graph, source, sink)
            self.assertAlmostEqual(value, binary_value, places=9)
            self.assertAlmostEqual(value, expected, places=9)
            self.assertAlmostEqual(_cut_value(graph, side), value, places=9)
            self.assertAlmostEqual(
                _cut_value(graph, binary_side), binary_value, places=9
            )

        pair_min = min(
            anchored_min_cut(graph, s, t)[0]
            for s, t in itertools.combinations(vertices, 2)
        )
        self.assertAlmostEqual(global_min_cut(graph)[0], pair_min, places=9)
        self.assertAlmostEqual(minimum_diameter_price(graph), pair_min, places=9)

    def test_validation_and_trivial_indices(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0)},
            indices={
                "only": SharedIndex(("a",), bits=4.0),
                "zero": SharedIndex(("a", "b"), bits=0.0),
            },
        )
        value, side = anchored_hypergraph_min_cut(graph, "a", "b")
        self.assertEqual(value, 0.0)
        self.assertEqual(side, frozenset({"a"}))
        with self.assertRaises(KeyError):
            anchored_hypergraph_min_cut(graph, "a", "missing")
        with self.assertRaises(KeyError):
            anchored_hypergraph_min_cut(graph, "missing", "b")
        with self.assertRaises(ValueError):
            anchored_hypergraph_min_cut(graph, "a", "a")


class TestDiameterMinimumLayout(unittest.TestCase):
    def test_triangle_and_equilateral_layout(self):
        triangle = TensorGraph(
            layout={
                "a": (0.0, 0.0),
                "b": (1.0, 0.0),
                "c": (0.5, math.sqrt(3.0) / 2.0),
            },
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
                "ca": SharedIndex(("c", "a")),
            },
        )
        # The equilateral layout has diameter 1 and price 3; the diameter-1
        # minimum is the global min cut 2, attained by collapsing two vertices.
        self.assertAlmostEqual(triangle.total_price(), 3.0, places=9)
        value, side = global_min_cut(triangle)
        self.assertAlmostEqual(value, 2.0, places=9)
        self.assertAlmostEqual(minimum_diameter_price(triangle), 2.0, places=9)
        self.assertIn("a", side)
        self.assertAlmostEqual(_cut_value(triangle, side), value, places=9)
        realized = _collapsed(triangle, side)
        self.assertEqual(_diameter(realized.layout), 1.0)
        self.assertAlmostEqual(realized.total_price(), value, places=9)

    def test_unbalanced_optimum_complete_graph(self):
        vertices = ("a", "b", "c", "d")
        complete = TensorGraph(
            layout={v: (0.0, 0.0) for v in vertices},
            indices={
                f"{u}{v}": SharedIndex((u, v))
                for i, u in enumerate(vertices)
                for v in vertices[i + 1 :]
            },
        )
        value, side = global_min_cut(complete)
        self.assertAlmostEqual(value, 3.0, places=9)
        self.assertAlmostEqual(minimum_diameter_price(complete), 3.0, places=9)
        self.assertIn("a", side)
        self.assertEqual(len(side), 1)
        realized = _collapsed(complete, side)
        self.assertEqual(_diameter(realized.layout), 1.0)
        self.assertAlmostEqual(realized.total_price(), 3.0, places=9)
        # A balanced 2-2 split costs 4, so diameter 1 prefers a 1-3 cut.
        self.assertAlmostEqual(
            _cut_value(complete, frozenset({"a", "b"})), 4.0, places=9
        )

    def test_disconnected_and_isolated(self):
        graph = TensorGraph(
            layout={
                "a": (0.0, 0.0),
                "b": (1.0, 0.0),
                "c": (2.0, 0.0),
                "d": (3.0, 0.0),
            },
            indices={
                "ab": SharedIndex(("a", "b"), bits=2.0),
                "cd": SharedIndex(("c", "d"), bits=5.0),
            },
        )
        value, side = global_min_cut(graph)
        self.assertEqual(value, 0.0)
        self.assertIn("a", side)
        self.assertIn("b", side)
        self.assertNotIn("c", side)
        self.assertNotIn("d", side)
        realized = _collapsed(graph, side)
        self.assertEqual(_diameter(realized.layout), 1.0)
        self.assertEqual(realized.total_price(), 0.0)
        self.assertEqual(minimum_diameter_price(graph), 0.0)

        isolated = TensorGraph(layout={"x": (0.0, 0.0), "y": (0.0, 0.0)}, indices={})
        self.assertEqual(minimum_diameter_price(isolated), 0.0)

    def test_hyperedge_diameter_example(self):
        graph = TensorGraph(
            layout={
                "a": (0.0, 0.0),
                "b": (0.2, 0.0),
                "c": (0.5, 0.0),
                "d": (0.8, 0.0),
                "e": (1.0, 0.0),
            },
            indices={
                "abc": SharedIndex(("a", "b", "c"), bits=1.5),
                "cde": SharedIndex(("c", "d", "e"), bits=2.0),
            },
        )
        self.assertAlmostEqual(graph.total_price(), 0.5 * 1.5 + 0.5 * 2.0, places=9)
        value, side = global_min_cut(graph)
        self.assertAlmostEqual(value, 1.5, places=9)
        self.assertEqual(side, frozenset({"a"}))
        realized = _collapsed(graph, side)
        self.assertEqual(_diameter(realized.layout), 1.0)
        self.assertAlmostEqual(realized.total_price(), 1.5, places=9)
        self.assertAlmostEqual(minimum_diameter_price(graph), 1.5, places=9)

    def test_point_set_lower_bound(self):
        graph = _mixed_hypergraph()
        value = minimum_diameter_price(graph)
        self.assertAlmostEqual(value, 2.0, places=9)
        self.assertAlmostEqual(value, _brute_force_cut(graph), places=9)
        moved = TensorGraph(
            {
                "a": (0.0, 0.0),
                "b": (0.2, 0.1),
                "c": (0.4, -0.2),
                "d": (0.8, 0.3),
                "e": (0.9, 0.0),
            },
            graph.indices,
        )
        self.assertGreaterEqual(
            moved.total_price() / _diameter(moved.layout), value - 1e-9
        )

    def test_validation(self):
        single = TensorGraph(layout={"a": (0.0, 0.0)}, indices={})
        with self.assertRaises(ValueError):
            global_min_cut(single)
        with self.assertRaises(ValueError):
            minimum_diameter_price(single)
        empty = TensorGraph(layout={}, indices={})
        with self.assertRaises(ValueError):
            minimum_diameter_price(empty)


if __name__ == "__main__":
    unittest.main()

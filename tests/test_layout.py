"""Tests for the minimum anchored layout = min-cut theorem."""

import unittest

from f2toy import (
    SharedIndex,
    TensorGraph,
    anchored_min_cut,
    minimum_anchored_price,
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
        self.assertAlmostEqual(minimum_anchored_price(parallel, "s", "t"), 5.0, places=9)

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
            v: ((0.0, 0.0) if v in source_side else (1.0, 0.0))
            for v in graph.layout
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


if __name__ == "__main__":
    unittest.main()

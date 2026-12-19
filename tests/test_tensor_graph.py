"""Tests for the graph-preserving TensorGraph toy."""

import math
import unittest

from f2toy import SharedIndex, TensorGraph


class TestTensorGraph(unittest.TestCase):
    def test_path_and_star_have_same_total_price_but_different_structure(self):
        path = TensorGraph(
            layout={"v0": (0.0, 0.0), "v1": (1.0, 0.0), "v2": (2.0, 0.0), "v3": (3.0, 0.0)},
            indices={
                "e01": SharedIndex(("v0", "v1")),
                "e12": SharedIndex(("v1", "v2")),
                "e23": SharedIndex(("v2", "v3")),
            },
        )
        h = math.sqrt(3.0) / 2.0
        star = TensorGraph(
            layout={
                "c": (0.0, 0.0),
                "a": (1.0, 0.0),
                "b": (-0.5, h),
                "d": (-0.5, -h),
            },
            indices={
                "ca": SharedIndex(("c", "a")),
                "cb": SharedIndex(("c", "b")),
                "cd": SharedIndex(("c", "d")),
            },
        )
        self.assertAlmostEqual(path.total_price(), 3.0, places=9)
        self.assertAlmostEqual(star.total_price(), 3.0, places=9)
        self.assertEqual(path.degree_sequence(), (1, 1, 2, 2))
        self.assertEqual(star.degree_sequence(), (1, 1, 1, 3))
        self.assertNotEqual(path.adjacency(), star.adjacency())
        # The scalar price alone cannot distinguish the two graphs.
        self.assertAlmostEqual(path.total_price(), star.total_price(), places=9)

    def test_hyperedge_and_incidence_are_preserved(self):
        h = math.sqrt(3.0) / 2.0
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.5, h)},
            indices={"tri": SharedIndex(("a", "b", "c"), bits=1.0)},
        )
        self.assertAlmostEqual(graph.total_price(), 1.5, places=9)
        self.assertEqual(graph.binary_edges(), ())
        self.assertEqual(
            graph.adjacency(),
            {"a": frozenset(), "b": frozenset(), "c": frozenset()},
        )
        self.assertEqual(graph.incidence()["a"], ("tri",))
        self.assertEqual(graph.hyperedges(), (("tri", ("a", "b", "c"), 1.0),))

    def test_mixed_indices_sum_and_bits_scale(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (2.0, 0.0), "c": (0.0, 3.0)},
            indices={
                "ab": SharedIndex(("a", "b"), bits=2.0),
                "ac": SharedIndex(("a", "c"), bits=1.0),
                "ac_again": SharedIndex(("a", "c"), bits=0.0),
            },
        )
        prices = graph.prices()
        self.assertAlmostEqual(graph.index_price("ab"), 4.0, places=9)
        self.assertAlmostEqual(prices["ab"], 4.0, places=9)
        self.assertAlmostEqual(prices["ac"], 3.0, places=9)
        self.assertEqual(prices["ac_again"], 0.0)
        self.assertAlmostEqual(graph.total_price(), 7.0, places=9)
        self.assertEqual(graph.neighbors("a"), frozenset({"b", "c"}))
        self.assertEqual(graph.degree("a"), 2)
        self.assertEqual(graph.degree_sequence(), (1, 1, 2))

    def test_validation(self):
        with self.assertRaises(ValueError):
            SharedIndex(())
        with self.assertRaises(ValueError):
            SharedIndex(("a", "a"))
        with self.assertRaises(ValueError):
            SharedIndex(("a",), bits=-1)
        with self.assertRaises(ValueError):
            SharedIndex(("a",), bits=math.inf)
        with self.assertRaises(ValueError):
            TensorGraph({"a": (0.0,)}, {})
        with self.assertRaises(ValueError):
            TensorGraph({"a": (math.nan, 0.0)}, {})
        with self.assertRaises(ValueError):
            TensorGraph({"a": (0.0, 0.0)}, {"e": SharedIndex(("a", "b"))})
        with self.assertRaises(TypeError):
            TensorGraph({"a": (0.0, 0.0)}, {"e": ("a",)})
        with self.assertRaises(KeyError):
            TensorGraph({"a": (0.0, 0.0)}, {}).neighbors("b")

    def test_empty_graph(self):
        graph = TensorGraph({}, {})
        self.assertEqual(graph.total_price(), 0.0)
        self.assertEqual(graph.hyperedges(), ())
        self.assertEqual(graph.degree_sequence(), ())


if __name__ == "__main__":
    unittest.main()

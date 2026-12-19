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

    def test_cache_and_incremental_updates(self):
        graph = TensorGraph(
            layout={"v0": (0.0, 0.0), "v1": (1.0, 0.0), "v2": (2.0, 0.0), "v3": (3.0, 0.0)},
            indices={
                "e01": SharedIndex(("v0", "v1")),
                "e12": SharedIndex(("v1", "v2")),
                "e23": SharedIndex(("v2", "v3")),
            },
        )
        self.assertAlmostEqual(graph.total_price(), 3.0, places=9)
        self.assertEqual(graph.prices(), {"e01": 1.0, "e12": 1.0, "e23": 1.0})
        self.assertEqual(graph.adjacency()["v0"], frozenset({"v1"}))
        self.assertEqual(graph.incidence()["v0"], ("e01",))
        self.assertEqual(graph.degree_sequence(), (1, 1, 2, 2))
        # Adding an index only prices the new index.
        self.assertAlmostEqual(graph.add_index("e30", SharedIndex(("v3", "v0"))), 3.0, places=9)
        self.assertAlmostEqual(graph.total_price(), 6.0, places=9)
        self.assertEqual(graph.adjacency()["v3"], frozenset({"v0", "v2"}))
        self.assertEqual(graph.incidence()["v3"], ("e23", "e30"))
        self.assertEqual(graph.degree_sequence(), (2, 2, 2, 2))
        # Moving v3 affects e23 and e30 only.
        graph.move_vertex("v3", (4.0, 0.0))
        self.assertAlmostEqual(graph.index_price("e01"), 1.0, places=9)
        self.assertAlmostEqual(graph.index_price("e12"), 1.0, places=9)
        self.assertAlmostEqual(graph.index_price("e23"), 2.0, places=9)
        self.assertAlmostEqual(graph.index_price("e30"), 4.0, places=9)
        self.assertAlmostEqual(graph.total_price(), 8.0, places=9)
        # Removing an index removes its cached price.
        self.assertAlmostEqual(graph.remove_index("e30"), 4.0, places=9)
        self.assertAlmostEqual(graph.total_price(), 4.0, places=9)
        self.assertEqual(graph.adjacency()["v3"], frozenset({"v2"}))
        self.assertEqual(graph.incidence()["v3"], ("e23",))
        self.assertAlmostEqual(graph.remove_index("e23"), 2.0, places=9)
        self.assertAlmostEqual(graph.total_price(), 2.0, places=9)
        # v3 is now isolated and can be removed.
        self.assertRaises(ValueError, graph.remove_vertex, "v0")
        graph.remove_vertex("v3")
        self.assertNotIn("v3", graph.layout)
        # Adding a new isolated vertex and an incident index.
        graph.add_vertex("w", (0.0, 1.0))
        graph.add_index("e0w", SharedIndex(("v0", "w")))
        self.assertAlmostEqual(graph.total_price(), 3.0, places=9)
        self.assertEqual(graph.adjacency()["w"], frozenset({"v0"}))
        self.assertEqual(graph.incidence()["w"], ("e0w",))
        self.assertEqual(graph.degree_sequence(), (1, 1, 2, 2))
        # Public mappings are read-only views.
        with self.assertRaises(TypeError):
            graph.layout["v0"] = (9.0, 9.0)  # type: ignore[index]
        with self.assertRaises(TypeError):
            graph.indices["e01"] = SharedIndex(("v0", "v1"))  # type: ignore[index]

    def test_incremental_validation(self):
        graph = TensorGraph({"a": (0.0, 0.0)}, {})
        with self.assertRaises(ValueError):
            graph.add_index("e", SharedIndex(("a", "missing")))
        with self.assertRaises(TypeError):
            graph.add_index("e", ("a",))  # type: ignore[arg-type]
        graph.add_index("only", SharedIndex(("a",)))
        with self.assertRaises(ValueError):
            graph.add_index("only", SharedIndex(("a",)))
        with self.assertRaises(ValueError):
            graph.remove_vertex("a")
        with self.assertRaises(KeyError):
            graph.remove_vertex("missing")
        graph.remove_index("only")
        with self.assertRaises(KeyError):
            graph.move_vertex("missing", (0.0, 0.0))
        with self.assertRaises(KeyError):
            graph.remove_index("missing")
        with self.assertRaises(ValueError):
            graph.move_vertex("a", (math.inf, 0.0))
        with self.assertRaises(ValueError):
            graph.add_vertex("a", (0.0, 0.0))

    def test_path_star_family_and_subdivision(self):
        for m in (3, 4, 5):
            path = TensorGraph(
                layout={f"v{k}": (float(k), 0.0) for k in range(m + 1)},
                indices={
                    f"e{k}": SharedIndex((f"v{k}", f"v{k + 1}"))
                    for k in range(m)
                },
            )
            star = TensorGraph(
                layout={
                    "c": (0.0, 0.0),
                    **{
                        f"l{k}": (
                            math.cos(2 * math.pi * k / m),
                            math.sin(2 * math.pi * k / m),
                        )
                        for k in range(m)
                    },
                },
                indices={
                    f"s{k}": SharedIndex(("c", f"l{k}")) for k in range(m)
                },
            )
            self.assertAlmostEqual(path.total_price(), float(m), places=9)
            self.assertAlmostEqual(star.total_price(), float(m), places=9)
            self.assertEqual(path.degree_sequence(), (1, 1) + (2,) * (m - 1))
            self.assertEqual(star.degree_sequence(), (1,) * m + (m,))
            self.assertNotEqual(path.degree_sequence(), star.degree_sequence())

        original = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (2.0, 0.0)},
            indices={"ab": SharedIndex(("a", "b"))},
        )
        subdivided = TensorGraph(
            layout={"a": (0.0, 0.0), "m": (1.0, 0.0), "b": (2.0, 0.0)},
            indices={
                "am": SharedIndex(("a", "m")),
                "mb": SharedIndex(("m", "b")),
            },
        )
        self.assertAlmostEqual(original.total_price(), 2.0, places=9)
        self.assertAlmostEqual(subdivided.total_price(), 2.0, places=9)
        self.assertEqual(original.degree_sequence(), (1, 1))
        self.assertEqual(subdivided.degree_sequence(), (1, 1, 2))

    def test_cache_matches_rebuild_after_mutations(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.0, 2.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "ac": SharedIndex(("a", "c"), bits=2.0),
            },
        )
        graph.add_index("bc", SharedIndex(("b", "c")))
        graph.move_vertex("c", (3.0, 4.0))
        graph.remove_index("ab")
        graph.add_vertex("d", (1.0, 1.0))
        graph.add_index("ad", SharedIndex(("a", "d")))
        rebuilt = TensorGraph(graph.layout, graph.indices)
        self.assertEqual(graph.prices(), rebuilt.prices())
        self.assertAlmostEqual(graph.total_price(), rebuilt.total_price(), places=12)
        self.assertEqual(graph.adjacency(), rebuilt.adjacency())

    def test_path_triangle_inequality_and_cycle_diameter(self):
        # Path: total price >= endpoint distance; equality for a monotone
        # collinear path.
        straight = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (3.0, 0.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
            },
        )
        self.assertAlmostEqual(straight.total_price(), 3.0, places=9)
        self.assertAlmostEqual(
            straight.total_price(),
            math.dist(straight.layout["a"], straight.layout["c"]),
            places=9,
        )
        backtracks = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (2.0, 0.0), "c": (1.0, 0.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
            },
        )
        self.assertGreater(
            backtracks.total_price(),
            math.dist(backtracks.layout["a"], backtracks.layout["c"]),
        )

        # Closed cycle: total length >= 2 * diameter of the vertex set.
        triangle = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (3.0, 0.0), "c": (0.0, 4.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
                "ca": SharedIndex(("c", "a")),
            },
        )
        points = list(triangle.layout.values())
        diameter = max(
            math.dist(points[i], points[j])
            for i in range(len(points))
            for j in range(i + 1, len(points))
        )
        self.assertAlmostEqual(triangle.total_price(), 12.0, places=9)
        self.assertGreaterEqual(triangle.total_price(), 2 * diameter - 1e-12)

    def test_hyperedge_price_monotonicity(self):
        h = math.sqrt(3.0) / 2.0
        layout = {"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.5, h)}
        base = TensorGraph(
            layout=layout,
            indices={"tri": SharedIndex(("a", "b", "c"))},
        )
        interior = TensorGraph(
            layout={**layout, "p": (0.5, h / 3)},
            indices={"tri": SharedIndex(("a", "b", "c", "p"))},
        )
        exterior = TensorGraph(
            layout={**layout, "q": (2.0, 2.0)},
            indices={"tri": SharedIndex(("a", "b", "c", "q"))},
        )
        self.assertAlmostEqual(base.total_price(), 1.5, places=9)
        self.assertAlmostEqual(interior.total_price(), base.total_price(), places=9)
        self.assertGreater(exterior.total_price(), base.total_price())


if __name__ == "__main__":
    unittest.main()

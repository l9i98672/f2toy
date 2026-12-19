"""Tests for the price-family profiles in ``f2toy.price_profile``.

The counterexamples used in the documentation are pinned here:

* the four-vertex path and the three-leaf star collide for the per-index price
  multiset, the subset-price multiset and the cut-capacity spectrum;
* the two non-isomorphic ten-vertex trees ``_tree_a`` and ``_tree_b`` collide
  for the induced-subgraph price multiset and its connected subfamily.
"""

import math
import unittest
from collections import Counter
from itertools import combinations

from f2toy import SharedIndex, TensorGraph
from f2toy.layout import global_min_cut
from f2toy.price_profile import (
    connected_price_multiset,
    cut_capacity,
    cut_capacity_spectrum,
    induced_price,
    induced_price_multiset,
    induced_price_profile,
    price_multiset,
    subset_price_multiset,
)


def _path4():
    """P4 with unit edges along a line, so every edge price is exactly 1."""
    return TensorGraph(
        layout={
            "v0": (0.0, 0.0),
            "v1": (1.0, 0.0),
            "v2": (2.0, 0.0),
            "v3": (3.0, 0.0),
        },
        indices={
            "e01": SharedIndex(("v0", "v1")),
            "e12": SharedIndex(("v1", "v2")),
            "e23": SharedIndex(("v2", "v3")),
        },
    )


def _star3():
    """K_{1,3} with unit edges (three unit-axis leaves), price multiset 1,1,1."""
    return TensorGraph(
        layout={
            "c": (0.0, 0.0),
            "a": (1.0, 0.0),
            "b": (0.0, 1.0),
            "d": (-1.0, 0.0),
        },
        indices={
            "ca": SharedIndex(("c", "a")),
            "cb": SharedIndex(("c", "b")),
            "cd": SharedIndex(("c", "d")),
        },
    )


def _mixed_graph():
    """Four vertices, parallel edges, a 3-party index, singleton and zero bits."""
    return TensorGraph(
        layout={
            "a": (0.0, 0.0),
            "b": (1.0, 0.0),
            "c": (0.0, 1.0),
            "d": (2.0, 2.0),
        },
        indices={
            "ab1": SharedIndex(("a", "b"), bits=1.0),
            "ab2": SharedIndex(("a", "b"), bits=2.0),
            "abc": SharedIndex(("a", "b", "c"), bits=1.5),
            "cd": SharedIndex(("c", "d"), bits=0.5),
            "singleton": SharedIndex(("a",), bits=3.0),
            "zero": SharedIndex(("b", "c"), bits=0.0),
            "bd": SharedIndex(("b", "d"), bits=1.0),
        },
    )


def _relabel(graph, vertex_map, prefix="r"):
    return TensorGraph(
        layout={vertex_map[v]: point for v, point in graph.layout.items()},
        indices={
            f"{prefix}{k}": SharedIndex(
                tuple(vertex_map[p] for p in spec.parties), bits=spec.bits
            )
            for k, spec in enumerate(graph.indices.values())
        },
    )


# The 10-vertex collision pair, as edge lists on vertices 0..9.
_TREE_A_EDGES = (
    (0, 1), (1, 2), (1, 3), (3, 4), (3, 6), (4, 5), (6, 7), (7, 8), (8, 9)
)
_TREE_B_EDGES = (
    (0, 1), (0, 2), (2, 3), (3, 4), (3, 5), (5, 6), (5, 7), (7, 8), (8, 9)
)


def _unit_price_tree(edges):
    """Tree with integer positions on a line and bits = 1 / distance.

    For these trees the edge distances are integers in 1..9 and
    ``distance * (1.0 / distance)`` rounds to exactly 1.0 in binary floats, so
    every index price is exactly 1.0.
    """
    layout = {f"t{k}": (float(k), 0.0) for k in range(len(edges) + 1)}
    indices = {}
    for k, (i, j) in enumerate(edges):
        distance = abs(float(j) - float(i))
        indices[f"e{k}"] = SharedIndex((f"t{i}", f"t{j}"), bits=1.0 / distance)
    graph = TensorGraph(layout=layout, indices=indices)
    assert all(price == 1.0 for price in graph.prices().values())
    return graph


def _tree_a():
    return _unit_price_tree(_TREE_A_EDGES)


def _tree_b():
    return _unit_price_tree(_TREE_B_EDGES)


def _max_leaf_neighbours(graph):
    adjacency = graph.adjacency()
    return max(
        sum(1 for u in adjacency[v] if len(adjacency[u]) == 1)
        for v in graph.layout
    )


class TestPriceMultiset(unittest.TestCase):
    def test_path_and_star_share_the_per_index_price_multiset(self):
        path, star = _path4(), _star3()
        self.assertEqual(price_multiset(path), (1.0, 1.0, 1.0))
        self.assertEqual(price_multiset(star), (1.0, 1.0, 1.0))
        self.assertEqual(price_multiset(path), price_multiset(star))
        self.assertEqual(sum(price_multiset(path)), 3.0)
        self.assertEqual(path.total_price(), star.total_price())
        # Non-isomorphic: different degree sequences.
        self.assertNotEqual(path.degree_sequence(), star.degree_sequence())

    def test_bits_scale_prices_and_singletons_cost_zero(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (4.0, 0.0), "c": (0.0, 3.0)},
            indices={
                "ab": SharedIndex(("a", "b"), bits=2.0),
                "ac": SharedIndex(("a", "c"), bits=1.0),
                "bc": SharedIndex(("b", "c"), bits=0.5),
                "solo": SharedIndex(("a",), bits=7.0),
            },
        )
        # Prices: 4*2=8, 3*1=3, 5*0.5=2.5, singleton 0.
        self.assertEqual(price_multiset(graph), (0.0, 2.5, 3.0, 8.0))
        self.assertEqual(sum(price_multiset(graph)), graph.total_price())
        self.assertAlmostEqual(graph.total_price(), 13.5, places=12)

    def test_prices_depend_on_layout_not_only_on_the_abstract_graph(self):
        stretched = TensorGraph(
            layout={
                "v0": (0.0, 0.0),
                "v1": (2.0, 0.0),
                "v2": (4.0, 0.0),
                "v3": (6.0, 0.0),
            },
            indices=_path4().indices,
        )
        self.assertEqual(price_multiset(stretched), (2.0, 2.0, 2.0))
        self.assertNotEqual(price_multiset(stretched), price_multiset(_path4()))

    def test_index_names_are_forgotten(self):
        path = _path4()
        renamed = TensorGraph(
            layout=path.layout,
            indices={
                f"another{k}": spec for k, spec in enumerate(path.indices.values())
            },
        )
        self.assertEqual(price_multiset(renamed), price_multiset(path))


class TestSubsetPriceMultiset(unittest.TestCase):
    def test_path_and_star_share_the_edge_subset_price_family(self):
        expected = (0.0, 1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0)
        self.assertEqual(subset_price_multiset(_path4()), expected)
        self.assertEqual(subset_price_multiset(_star3()), expected)

    def test_subset_sums_include_empty_and_zero_price_indices(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (3.0, 0.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
            },
        )
        # Edge prices 1 and 2, four subsets: 0, 1, 2, 3.
        self.assertEqual(subset_price_multiset(graph), (0.0, 1.0, 2.0, 3.0))
        graph.add_index("zero", SharedIndex(("a", "c"), bits=0.0))
        self.assertEqual(
            subset_price_multiset(graph),
            (0.0, 0.0, 1.0, 1.0, 2.0, 2.0, 3.0, 3.0),
        )

    def test_matches_combinations_of_the_price_multiset(self):
        graph = _mixed_graph()
        prices = price_multiset(graph)
        expected = tuple(
            sorted(
                math.fsum(chosen)
                for size in range(len(prices) + 1)
                for chosen in combinations(prices, size)
            )
        )
        self.assertEqual(subset_price_multiset(graph), expected)
        self.assertEqual(len(expected), 2 ** len(graph.indices))


class TestCutCapacity(unittest.TestCase):
    def test_cut_capacity_on_mixed_graph(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (4.0, 0.0), "c": (0.0, 3.0)},
            indices={
                "ab": SharedIndex(("a", "b"), bits=2.0),
                "ac": SharedIndex(("a", "c"), bits=1.0),
                "bc": SharedIndex(("b", "c"), bits=0.5),
                "zero": SharedIndex(("a", "c"), bits=0.0),
                "solo": SharedIndex(("a",), bits=7.0),
            },
        )
        self.assertEqual(cut_capacity(graph, ["a"]), 3.0)
        self.assertEqual(cut_capacity(graph, ["b"]), 2.5)
        self.assertEqual(cut_capacity(graph, ["c"]), 1.5)
        self.assertEqual(cut_capacity(graph, ["a", "a", "b"]), 1.5)
        self.assertEqual(cut_capacity(graph, ["a", "b"]), 1.5)
        self.assertEqual(cut_capacity(graph, {"b", "c"}), 3.0)
        for side in (["a"], ["b"], ["c"], ["a", "b"], ["a", "c"], ["b", "c"]):
            complement = [v for v in graph.layout if v not in side]
            self.assertEqual(
                cut_capacity(graph, side), cut_capacity(graph, complement)
            )
        # Three unordered nontrivial cuts on three vertices.
        self.assertEqual(cut_capacity_spectrum(graph), (1.5, 2.5, 3.0))
        self.assertEqual(min(cut_capacity_spectrum(graph)), global_min_cut(graph)[0])
        # Sum identity for two-party indices: 2**(n-2) * total bits.
        self.assertEqual(sum(cut_capacity_spectrum(graph)), 2.0 * (2.0 + 1.0 + 0.5))

    def test_cut_capacity_validation(self):
        graph = _path4()
        with self.assertRaises(KeyError):
            cut_capacity(graph, ["v0", "missing"])
        with self.assertRaises(ValueError):
            cut_capacity(graph, [])
        with self.assertRaises(ValueError):
            cut_capacity(graph, list(graph.layout))
        with self.assertRaises(KeyError):
            cut_capacity(graph, ["missing"])

    def test_small_complete_and_cycle_graphs(self):
        triangle = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.0, 1.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
                "ca": SharedIndex(("c", "a")),
            },
        )
        self.assertEqual(cut_capacity_spectrum(triangle), (2.0, 2.0, 2.0))
        square = TensorGraph(
            layout={
                "a": (0.0, 0.0),
                "b": (1.0, 0.0),
                "c": (1.0, 1.0),
                "d": (0.0, 1.0),
            },
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
                "cd": SharedIndex(("c", "d")),
                "da": SharedIndex(("d", "a")),
            },
        )
        self.assertEqual(
            cut_capacity_spectrum(square),
            (2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 4.0),
        )
        complete = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.0, 1.0), "d": (1.0, 1.0)},
            indices={
                f"{x}{y}": SharedIndex((x, y))
                for k, (x, y) in enumerate(combinations(("a", "b", "c", "d"), 2))
            },
        )
        self.assertEqual(
            cut_capacity_spectrum(complete),
            (3.0, 3.0, 3.0, 3.0, 4.0, 4.0, 4.0),
        )
        self.assertEqual(global_min_cut(complete)[0], 3.0)

    def test_spectrum_size_depends_only_on_vertex_count(self):
        self.assertEqual(cut_capacity_spectrum(TensorGraph({}, {})), ())
        one = TensorGraph({"a": (0.0, 0.0)}, {"solo": SharedIndex(("a",), bits=2.0)})
        self.assertEqual(cut_capacity_spectrum(one), ())
        two = TensorGraph(
            {"a": (0.0, 0.0), "b": (1.0, 0.0)}, {"ab": SharedIndex(("a", "b"), bits=1.5)}
        )
        self.assertEqual(cut_capacity_spectrum(two), (1.5,))
        self.assertEqual(len(cut_capacity_spectrum(_path4())), 2 ** 3 - 1)
        self.assertEqual(len(cut_capacity_spectrum(_mixed_graph())), 2 ** 3 - 1)

    def test_hyperedge_spectrum_and_sum_identity(self):
        graph = TensorGraph(
            layout={
                "a": (0.0, 0.0),
                "b": (1.0, 0.0),
                "c": (0.0, 1.0),
                "d": (2.0, 3.0),
            },
            indices={
                "ab": SharedIndex(("a", "b"), bits=1.0),
                "bc": SharedIndex(("b", "c"), bits=1.0),
                "abc": SharedIndex(("a", "b", "c"), bits=2.0),
                "cd": SharedIndex(("c", "d"), bits=0.5),
                "singleton": SharedIndex(("d",), bits=9.0),
                "zero": SharedIndex(("a", "d"), bits=0.0),
            },
        )
        spectrum = cut_capacity_spectrum(graph)
        n = len(graph.layout)
        self.assertEqual(len(spectrum), 2 ** (n - 1) - 1)
        expected_sum = 0.0
        for spec in graph.indices.values():
            arity = len(spec.parties)
            if arity >= 2 and spec.bits > 0:
                expected_sum += spec.bits * (2 ** (n - 1) - 2 ** (n - arity))
        self.assertAlmostEqual(sum(spectrum), expected_sum, places=12)
        self.assertAlmostEqual(min(spectrum), global_min_cut(graph)[0], places=12)
        # Every entry must equal the capacity of some representative cut.
        explicit = []
        vertices = list(graph.layout)
        root = vertices[0]
        for size in range(0, n - 1):
            for extra in combinations(vertices[1:], size):
                explicit.append(cut_capacity(graph, {root, *extra}))
        self.assertEqual(spectrum, tuple(sorted(explicit)))

    def test_tree_cut_spectrum_is_the_subset_sum_multiset_of_the_widths(self):
        path, star = _path4(), _star3()
        expected = (1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 3.0)
        self.assertEqual(cut_capacity_spectrum(path), expected)
        self.assertEqual(cut_capacity_spectrum(star), expected)

        weights = (1.0, 2.0, 0.5, 4.0)
        weighted_path = TensorGraph(
            layout={f"p{k}": (float(k), 0.0) for k in range(5)},
            indices={
                f"e{k}": SharedIndex((f"p{k}", f"p{k + 1}"), bits=w)
                for k, w in enumerate(weights)
            },
        )
        weighted_star = TensorGraph(
            layout={
                "c": (0.0, 0.0),
                "l0": (1.0, 0.0),
                "l1": (0.0, 1.0),
                "l2": (-1.0, 0.0),
                "l3": (0.0, -1.0),
            },
            indices={
                f"s{k}": SharedIndex(("c", f"l{k}"), bits=w)
                for k, w in enumerate(weights)
            },
        )
        subset_sums = tuple(
            sorted(
                math.fsum(chosen)
                for size in range(1, len(weights) + 1)
                for chosen in combinations(weights, size)
            )
        )
        self.assertEqual(len(subset_sums), 2 ** 4 - 1)
        self.assertEqual(cut_capacity_spectrum(weighted_path), subset_sums)
        self.assertEqual(cut_capacity_spectrum(weighted_star), subset_sums)
        self.assertNotEqual(
            weighted_path.degree_sequence(), weighted_star.degree_sequence()
        )

        # All unweighted trees on n vertices share the spectrum
        # {k with multiplicity C(n-1, k)}.
        unweighted_path = TensorGraph(
            layout={f"p{k}": (float(k), 0.0) for k in range(5)},
            indices={
                f"e{k}": SharedIndex((f"p{k}", f"p{k + 1}")) for k in range(4)
            },
        )
        unweighted_star = TensorGraph(
            layout={
                "c": (0.0, 0.0),
                "l0": (1.0, 0.0),
                "l1": (0.0, 1.0),
                "l2": (-1.0, 0.0),
                "l3": (0.0, -1.0),
            },
            indices={f"s{k}": SharedIndex(("c", f"l{k}")) for k in range(4)},
        )
        uniform = (
            (1.0,) * 4 + (2.0,) * 6 + (3.0,) * 4 + (4.0,)
        )
        self.assertEqual(cut_capacity_spectrum(unweighted_path), uniform)
        self.assertEqual(cut_capacity_spectrum(unweighted_star), uniform)

    def test_cut_spectrum_ignores_layout_and_tags_but_not_bits(self):
        path = _path4()
        stretched = TensorGraph(
            layout={
                "v0": (0.0, 0.0),
                "v1": (2.0, 0.0),
                "v2": (4.0, 0.0),
                "v3": (6.0, 0.0),
            },
            indices=path.indices,
        )
        self.assertEqual(cut_capacity_spectrum(path), cut_capacity_spectrum(stretched))
        self.assertNotEqual(price_multiset(path), price_multiset(stretched))

        heavier = TensorGraph(
            layout=path.layout,
            indices={
                "e01": SharedIndex(("v0", "v1"), bits=2.0),
                "e12": SharedIndex(("v1", "v2")),
                "e23": SharedIndex(("v2", "v3")),
            },
        )
        self.assertNotEqual(cut_capacity_spectrum(heavier), cut_capacity_spectrum(path))

    def test_layout_order_does_not_leak_into_the_spectrum(self):
        graph = _mixed_graph()
        reversed_layout = dict(reversed(list(graph.layout.items())))
        same = TensorGraph(layout=reversed_layout, indices=graph.indices)
        self.assertEqual(cut_capacity_spectrum(graph), cut_capacity_spectrum(same))


class TestInducedPrices(unittest.TestCase):
    def test_induced_price_on_path(self):
        path = _path4()
        self.assertEqual(induced_price(path, []), 0.0)
        self.assertEqual(induced_price(path, ["v0"]), 0.0)
        self.assertEqual(induced_price(path, ["v0", "v1"]), 1.0)
        self.assertEqual(induced_price(path, ["v0", "v2"]), 0.0)
        self.assertEqual(induced_price(path, ["v0", "v1", "v2"]), 2.0)
        self.assertEqual(induced_price(path, path.layout), 3.0)
        with self.assertRaises(KeyError):
            induced_price(path, ["v0", "missing"])

    def test_mobius_inversion_recovers_support_prices(self):
        graph = _mixed_graph()
        profile = induced_price_profile(graph)
        vertices = list(graph.layout)
        self.assertEqual(len(profile), 2 ** len(vertices))
        self.assertEqual(profile[frozenset()], 0.0)
        self.assertEqual(profile[frozenset(vertices)], graph.total_price())

        direct: dict[frozenset[str], float] = {}
        for name, spec in graph.indices.items():
            support = frozenset(spec.parties)
            direct[support] = direct.get(support, 0.0) + graph.index_price(name)

        # F(S) = sum_{T subset S} g(T) for every S.
        for subset, value in profile.items():
            expected = math.fsum(
                amount for support, amount in direct.items() if support <= subset
            )
            self.assertAlmostEqual(value, expected, places=12)

        # Moebius inversion recovers g(T) from F alone.
        for support, amount in direct.items():
            recovered = math.fsum(
                (-1.0 if (len(support) - len(subset)) % 2 else 1.0) * profile[subset]
                for subset in profile
                if subset <= support
            )
            self.assertAlmostEqual(recovered, amount, places=12)

        # For two-element subsets the profile value is exactly the summed
        # price of the two-party indices on that pair.
        for u, v in combinations(vertices, 2):
            pair_price = sum(
                graph.index_price(name)
                for name, spec in graph.indices.items()
                if set(spec.parties) == {u, v}
            )
            self.assertAlmostEqual(profile[frozenset((u, v))], pair_price, places=12)
            self.assertEqual(profile[frozenset((u, v))] > 0, pair_price > 0)

    def test_labelled_profile_recovers_adjacency_when_prices_are_positive(self):
        for graph in (_path4(), _star3()):
            profile = induced_price_profile(graph)
            for u, v in combinations(graph.layout, 2):
                self.assertEqual(
                    profile[frozenset((u, v))] > 0, v in graph.neighbors(u)
                )

    def test_zero_price_edges_are_invisible_to_price_profiles(self):
        visible = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (1.0, 0.0)},
            indices={"ab": SharedIndex(("a", "b"))},
        )
        hidden = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (1.0, 0.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c")),
            },
        )
        # b and c coincide, so the extra index has price 0.
        self.assertEqual(hidden.index_price("bc"), 0.0)
        # Induced profiles never mention the support of a zero-price index.
        self.assertEqual(induced_price_profile(visible), induced_price_profile(hidden))
        self.assertEqual(induced_price_multiset(visible), induced_price_multiset(hidden))
        # The per-index multiset at least records that one more index exists.
        self.assertEqual(price_multiset(visible), (1.0,))
        self.assertEqual(price_multiset(hidden), (0.0, 1.0))
        # Connected profiles also see the extra zero-price connectivity.
        self.assertEqual(
            connected_price_multiset(visible), (0.0, 0.0, 0.0, 1.0)
        )
        self.assertEqual(
            connected_price_multiset(hidden), (0.0, 0.0, 0.0, 0.0, 1.0, 1.0)
        )
        # Adjacency and the bit-based cut spectrum see the difference as well.
        self.assertNotEqual(visible.adjacency(), hidden.adjacency())
        self.assertNotEqual(
            cut_capacity_spectrum(visible), cut_capacity_spectrum(hidden)
        )

        zero_bit = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.0, 1.0)},
            indices={
                "ab": SharedIndex(("a", "b")),
                "bc": SharedIndex(("b", "c"), bits=0.0),
            },
        )
        plain = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.0, 1.0)},
            indices={"ab": SharedIndex(("a", "b"))},
        )
        self.assertEqual(induced_price_profile(zero_bit), induced_price_profile(plain))
        self.assertNotEqual(zero_bit.adjacency(), plain.adjacency())
        self.assertEqual(cut_capacity_spectrum(zero_bit), cut_capacity_spectrum(plain))

    def test_even_the_labelled_profile_loses_parallel_split(self):
        one = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0)},
            indices={"two_bits": SharedIndex(("a", "b"), bits=2.0)},
        )
        two = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0)},
            indices={
                "one": SharedIndex(("a", "b"), bits=1.0),
                "another": SharedIndex(("a", "b"), bits=1.0),
            },
        )
        self.assertEqual(induced_price_profile(one), induced_price_profile(two))
        self.assertEqual(price_multiset(one), (2.0,))
        self.assertEqual(price_multiset(two), (1.0, 1.0))
        self.assertNotEqual(price_multiset(one), price_multiset(two))

    def test_induced_price_multiset_separates_path_from_star(self):
        path = induced_price_multiset(_path4())
        star = induced_price_multiset(_star3())
        self.assertEqual(len(path), 16)
        self.assertEqual(len(star), 16)
        self.assertEqual(path, (0.0,) * 8 + (1.0,) * 5 + (2.0,) * 2 + (3.0,))
        self.assertEqual(star, (0.0,) * 9 + (1.0,) * 3 + (2.0,) * 3 + (3.0,))
        self.assertNotEqual(path, star)

    def test_empty_graph_profiles(self):
        empty = TensorGraph({}, {})
        self.assertEqual(induced_price_profile(empty), {frozenset(): 0.0})
        self.assertEqual(induced_price_multiset(empty), (0.0,))
        self.assertEqual(connected_price_multiset(empty), ())


class TestConnectedPriceMultiset(unittest.TestCase):
    def test_path_and_star_connected_profiles(self):
        path = connected_price_multiset(_path4())
        star = connected_price_multiset(_star3())
        # P4: 4 singletons, 3 edges, 2 connected triples, 1 full tree.
        self.assertEqual(path, (0.0,) * 4 + (1.0,) * 3 + (2.0,) * 2 + (3.0,))
        # K_{1,3}: 4 singletons, 3 edges, 3 connected triples, 1 full tree.
        self.assertEqual(star, (0.0,) * 4 + (1.0,) * 3 + (2.0,) * 3 + (3.0,))
        self.assertNotEqual(path, star)

    def test_disconnected_graph_has_no_large_connected_subsets(self):
        graph = TensorGraph(
            layout={
                "a": (0.0, 0.0),
                "b": (1.0, 0.0),
                "c": (3.0, 0.0),
                "d": (4.0, 0.0),
            },
            indices={
                "ab": SharedIndex(("a", "b")),
                "cd": SharedIndex(("c", "d")),
            },
        )
        self.assertEqual(connected_price_multiset(graph), (0.0,) * 4 + (1.0,) * 2)

    def test_hyperedges_do_not_connect_but_are_priced_inside(self):
        hyper_only = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (0.0, 1.0)},
            indices={"abc": SharedIndex(("a", "b", "c"), bits=2.0)},
        )
        # Only singletons are connected when there are no two-party indices.
        self.assertEqual(connected_price_multiset(hyper_only), (0.0, 0.0, 0.0))
        self.assertEqual(induced_price(hyper_only, ["a", "b"]), 0.0)
        self.assertEqual(
            induced_price(hyper_only, ["a", "b", "c"]), hyper_only.total_price()
        )

        # With two-party edges ab and bc the whole vertex set is connected, and
        # the induced price of {a, b, c} includes the hyperedge.
        with_edges = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0), "c": (2.0, 0.0)},
            indices={
                "ab": SharedIndex(("a", "b"), bits=1.0),
                "bc": SharedIndex(("b", "c"), bits=1.0),
                "abc": SharedIndex(("a", "b", "c"), bits=2.0),
            },
        )
        # Collinear points: half-perimeter of a-b-c is 2, so abc costs 4.
        self.assertEqual(with_edges.total_price(), 6.0)
        # Connected sets: a, b, c, ab, bc, abc.  The pair ac is not connected.
        self.assertEqual(
            connected_price_multiset(with_edges),
            (0.0, 0.0, 0.0, 1.0, 1.0, 6.0),
        )
        self.assertEqual(induced_price(with_edges, ["a", "b", "c"]), 6.0)
        self.assertEqual(induced_price(with_edges, ["a", "c"]), 0.0)


class TestTenVertexTreeCollision(unittest.TestCase):
    def test_the_two_trees_are_not_isomorphic(self):
        a, b = _tree_a(), _tree_b()
        self.assertEqual(len(a.layout), 10)
        self.assertEqual(len(a.indices), 9)
        self.assertEqual(len(b.layout), 10)
        self.assertEqual(len(b.indices), 9)
        # Same degree sequence, so a finer invariant is needed.
        self.assertEqual(a.degree_sequence(), (1, 1, 1, 1, 2, 2, 2, 2, 3, 3))
        self.assertEqual(b.degree_sequence(), a.degree_sequence())
        # Tree A has a vertex with two leaf neighbours; tree B has none.
        self.assertEqual(_max_leaf_neighbours(a), 2)
        self.assertEqual(_max_leaf_neighbours(b), 1)
        self.assertNotEqual(_max_leaf_neighbours(a), _max_leaf_neighbours(b))

    def test_induced_subgraph_price_multiset_collides(self):
        a, b = _tree_a(), _tree_b()
        profile_a = induced_price_multiset(a)
        profile_b = induced_price_multiset(b)
        self.assertEqual(profile_a, profile_b)
        self.assertEqual(len(profile_a), 2 ** 10)
        self.assertEqual(
            Counter(profile_a),
            {
                0.0: 160,
                1.0: 233,
                2.0: 232,
                3.0: 172,
                4.0: 116,
                5.0: 62,
                6.0: 32,
                7.0: 12,
                8.0: 4,
                9.0: 1,
            },
        )

    def test_connected_induced_price_multiset_collides(self):
        a, b = _tree_a(), _tree_b()
        connected_a = connected_price_multiset(a)
        connected_b = connected_price_multiset(b)
        self.assertEqual(connected_a, connected_b)
        self.assertEqual(
            Counter(connected_a),
            {
                0.0: 10,
                1.0: 9,
                2.0: 10,
                3.0: 12,
                4.0: 14,
                5.0: 14,
                6.0: 12,
                7.0: 8,
                8.0: 4,
                9.0: 1,
            },
        )


class TestRenaming(unittest.TestCase):
    def test_unlabelled_profiles_are_invariant_under_renaming(self):
        graph = _mixed_graph()
        mapping = {"a": "w", "b": "x", "c": "y", "d": "z"}
        renamed = _relabel(graph, mapping)
        self.assertEqual(price_multiset(graph), price_multiset(renamed))
        self.assertEqual(
            subset_price_multiset(graph), subset_price_multiset(renamed)
        )
        self.assertEqual(
            cut_capacity_spectrum(graph), cut_capacity_spectrum(renamed)
        )
        self.assertEqual(
            induced_price_multiset(graph), induced_price_multiset(renamed)
        )
        self.assertEqual(
            connected_price_multiset(graph), connected_price_multiset(renamed)
        )

    def test_labelled_profile_transforms_by_the_renaming(self):
        graph = _mixed_graph()
        mapping = {"a": "w", "b": "x", "c": "y", "d": "z"}
        renamed = _relabel(graph, mapping)
        original_profile = induced_price_profile(graph)
        renamed_profile = induced_price_profile(renamed)
        expected = {
            frozenset(mapping[v] for v in subset): value
            for subset, value in original_profile.items()
        }
        self.assertEqual(renamed_profile, expected)
        # The labelled dict itself does change when labels change.
        self.assertNotEqual(original_profile, renamed_profile)

    def test_cut_capacity_survives_vertex_and_index_renaming(self):
        graph = _mixed_graph()
        mapping = {"a": "w", "b": "x", "c": "y", "d": "z"}
        renamed = _relabel(graph, mapping)
        for side in (["a", "b"], ["a", "c", "d"], ["b"]):
            renamed_side = [mapping[v] for v in side]
            self.assertEqual(
                cut_capacity(graph, side), cut_capacity(renamed, renamed_side)
            )


if __name__ == "__main__":
    unittest.main()

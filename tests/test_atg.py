"""Tests for the finite ATG wire-cost toy."""

import math
import unittest

from f2toy import SharedIndex, TensorGraph
from f2toy.atg import (
    dilate_layout,
    finite_error_envelope,
    wire_cost,
    wire_length,
    wire_network_cost,
)


class TestAtgToy(unittest.TestCase):
    def test_wire_length_and_values_cost(self):
        triangle = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
        self.assertAlmostEqual(wire_length(triangle), (1.0 + 1.0 + math.sqrt(2.0)) / 2.0)
        self.assertAlmostEqual(wire_cost(triangle, values=8), 3.0 * wire_length(triangle))
        with self.assertRaises(ValueError):
            wire_cost(triangle, values=8, bits=2.0)

    def test_shared_index_values_bits_and_tensor_graph_price(self):
        spec = SharedIndex(("a", "b"), values=8)
        self.assertEqual(spec.values, 8)
        self.assertAlmostEqual(spec.bits, 3.0)
        with self.assertRaises(ValueError):
            SharedIndex(("a",), values=0)
        with self.assertRaises(ValueError):
            SharedIndex(("a",), values=True)
        with self.assertRaises(ValueError):
            SharedIndex(("a",), bits=2.0, values=4)
        graph = TensorGraph(
            {"a": (0.0, 0.0), "b": (2.0, 0.0)},
            {"e": spec},
        )
        self.assertAlmostEqual(graph.index_price("e"), 6.0)

    def test_network_cost_and_dilation(self):
        layout = {"a": (0.0, 0.0), "b": (2.0, 0.0), "c": (0.0, 2.0)}
        indices = {
            "ab": SharedIndex(("a", "b"), values=4),
            "abc": SharedIndex(("a", "b", "c")),
        }
        cost = wire_network_cost(layout, indices)
        self.assertAlmostEqual(cost, 2.0 * 2.0 + wire_length(layout.values()))
        dilated = dilate_layout(layout, 2.0)
        self.assertAlmostEqual(wire_network_cost(dilated, indices), 2.0 * cost)
        with self.assertRaises(ValueError):
            dilate_layout(layout, -1.0)

    def test_finite_error_envelope(self):
        layout = {"a": (0.0, 0.0), "b": (2.0, 0.0), "c": (1.0, 2.0)}
        indices = {"abc": SharedIndex(("a", "b", "c"))}
        lo, hi = finite_error_envelope(
            layout, indices, small_radius=0, q=0, dyadic_steps=0
        )
        self.assertAlmostEqual(lo, wire_network_cost(layout, indices))
        self.assertAlmostEqual(hi, lo)
        lo, hi = finite_error_envelope(
            layout, indices, small_radius=1, q=1, dyadic_steps=1
        )
        self.assertLessEqual(lo, hi)
        self.assertLessEqual(lo, wire_network_cost(layout, indices))
        self.assertGreaterEqual(hi, wire_network_cost(layout, indices))
        with self.assertRaises(ValueError):
            finite_error_envelope(layout, indices, q=-1)
        with self.assertRaises(ValueError):
            finite_error_envelope(layout, indices, small_radius=-1)


if __name__ == "__main__":
    unittest.main()

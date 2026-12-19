"""Tests for layouts with three or more fixed anchors."""

import math
import unittest

from f2toy import SharedIndex, TensorGraph
from f2toy.cost import PriceModel
from f2toy.layout import global_min_cut
from f2toy.layout_anchors import (
    anchor_hull_lower_bound,
    four_anchor_star_min_price,
    four_anchor_star_minimizer,
    numeric_single_free_min_price,
    three_anchor_star_min_price,
    three_anchor_star_minimizer,
)


def _equilateral(side=1.0):
    height = side * math.sqrt(3.0) / 2.0
    return (0.0, 0.0), (side, 0.0), (side / 2.0, height)


def _price(graph, layout):
    model = PriceModel(layout)
    return math.fsum(
        model.price(spec.parties, bits=spec.bits)
        for spec in graph.indices.values()
    )


def _k4(layout):
    vertices = ("a", "b", "c", "x")
    return TensorGraph(
        layout=layout,
        indices={
            f"{u}{v}": SharedIndex((u, v))
            for index, u in enumerate(vertices)
            for v in vertices[index + 1 :]
        },
    )


def _star(anchors, free_point):
    a, b, c = anchors
    return TensorGraph(
        layout={"a": a, "b": b, "c": c, "x": free_point},
        indices={
            "ax": SharedIndex(("a", "x")),
            "bx": SharedIndex(("b", "x")),
            "cx": SharedIndex(("c", "x")),
        },
    )


class TestThreeAnchorStar(unittest.TestCase):
    def test_equilateral_fermat_point(self):
        anchors = _equilateral()
        value = three_anchor_star_min_price(anchors)
        self.assertAlmostEqual(value, math.sqrt(3.0))
        centroid = (0.5, math.sqrt(3.0) / 6.0)
        point = three_anchor_star_minimizer(anchors)
        self.assertAlmostEqual(point[0], centroid[0])
        self.assertAlmostEqual(point[1], centroid[1])
        self.assertAlmostEqual(
            sum(math.dist(point, anchor) for anchor in anchors),
            math.sqrt(3.0),
        )
        self.assertAlmostEqual(
            three_anchor_star_min_price(anchors, bits=2.5), 2.5 * math.sqrt(3.0)
        )

    def test_right_isosceles_is_the_fermat_case(self):
        anchors = ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0))
        expected = math.sqrt(2.0 + math.sqrt(3.0))
        self.assertAlmostEqual(three_anchor_star_min_price(anchors), expected)
        point = three_anchor_star_minimizer(anchors)
        self.assertAlmostEqual(point[0], (3.0 - math.sqrt(3.0)) / 6.0)
        self.assertAlmostEqual(point[1], (3.0 - math.sqrt(3.0)) / 6.0)
        self.assertAlmostEqual(
            sum(math.dist(point, anchor) for anchor in anchors), expected
        )
        # The Fermat point beats all three anchor positions.
        self.assertLess(expected, 2.0)

    def test_scalene_fermat_point_has_120_degree_angles_and_zero_gradient(self):
        anchors = ((0.0, 0.0), (1.0, 0.0), (0.2, 0.7))
        point = three_anchor_star_minimizer(anchors)
        value = three_anchor_star_min_price(anchors)
        self.assertAlmostEqual(
            sum(math.dist(point, anchor) for anchor in anchors), value
        )
        vectors = [
            (point[0] - anchor[0], point[1] - anchor[1]) for anchor in anchors
        ]
        gradient = (
            sum(vector[0] / math.hypot(*vector) for vector in vectors),
            sum(vector[1] / math.hypot(*vector) for vector in vectors),
        )
        self.assertAlmostEqual(gradient[0], 0.0, places=9)
        self.assertAlmostEqual(gradient[1], 0.0, places=9)
        for i in range(3):
            for j in range(i + 1, 3):
                dot = vectors[i][0] * vectors[j][0] + vectors[i][1] * vectors[j][1]
                norm = math.hypot(*vectors[i]) * math.hypot(*vectors[j])
                self.assertAlmostEqual(dot / norm, -0.5, places=9)

    def test_angle_at_least_120_degrees_uses_the_vertex(self):
        # Angle at the origin is exactly 120 degrees, adjacent sides 1 and 1.
        origin = (0.0, 0.0)
        anchors = (origin, (1.0, 0.0), (-0.5, math.sqrt(3.0) / 2.0))
        self.assertAlmostEqual(three_anchor_star_min_price(anchors), 2.0)
        self.assertEqual(three_anchor_star_minimizer(anchors), origin)

        # Obtuse 150 degrees, again adjacent sides 1 and 1.
        anchors = (origin, (1.0, 0.0), (-math.sqrt(3.0) / 2.0, 0.5))
        self.assertAlmostEqual(three_anchor_star_min_price(anchors), 2.0)
        self.assertEqual(three_anchor_star_minimizer(anchors), origin)

    def test_collinear_anchors_use_the_middle_point(self):
        anchors = ((0.0, 0.0), (1.0, 0.0), (3.0, 0.0))
        self.assertAlmostEqual(three_anchor_star_min_price(anchors), 3.0)
        self.assertEqual(three_anchor_star_minimizer(anchors), (1.0, 0.0))
        self.assertAlmostEqual(
            three_anchor_star_min_price(anchors, bits=0.5), 1.5
        )

    def test_zero_bits_and_validation(self):
        anchors = _equilateral()
        self.assertEqual(three_anchor_star_min_price(anchors, bits=0.0), 0.0)
        with self.assertRaises(ValueError):
            three_anchor_star_min_price(anchors[:2])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            three_anchor_star_min_price(anchors + (anchors[0],))
        with self.assertRaises(ValueError):
            three_anchor_star_min_price(((0.0, 0.0), (0.0, 0.0), (1.0, 0.0)))
        with self.assertRaises(ValueError):
            three_anchor_star_min_price(
                ((0.0, 0.0), (1.0, 0.0), (math.inf, 0.0))
            )
        with self.assertRaises(ValueError):
            three_anchor_star_min_price(
                ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)), bits=-1.0
            )
        with self.assertRaises(ValueError):
            three_anchor_star_min_price(
                ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)), bits=math.nan
            )
        with self.assertRaises(ValueError):
            three_anchor_star_minimizer(
                ((0.0, 0.0), (1.0, 0.0), (0.0,))
            )


class TestFourAnchorStar(unittest.TestCase):
    def test_unit_square_uses_its_diagonals(self):
        square = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        self.assertAlmostEqual(
            four_anchor_star_min_price(square), 2.0 * math.sqrt(2.0)
        )
        point = four_anchor_star_minimizer(square)
        self.assertAlmostEqual(point[0], 0.5)
        self.assertAlmostEqual(point[1], 0.5)
        self.assertAlmostEqual(
            sum(math.dist(point, anchor) for anchor in square),
            2.0 * math.sqrt(2.0),
        )
        self.assertAlmostEqual(
            four_anchor_star_min_price(square, bits=2.0), 4.0 * math.sqrt(2.0)
        )

    def test_irregular_convex_quadrilateral(self):
        anchors = ((0.0, 0.0), (2.0, 0.0), (1.5, 1.0), (0.0, 2.0))
        expected = math.dist(anchors[0], anchors[2]) + math.dist(
            anchors[1], anchors[3]
        )
        self.assertAlmostEqual(four_anchor_star_min_price(anchors), expected)
        point = four_anchor_star_minimizer(anchors)
        self.assertEqual(point, (1.2000000000000002, 0.8))
        self.assertAlmostEqual(
            sum(math.dist(point, anchor) for anchor in anchors), expected
        )

    def test_nonconvex_or_degenerate_quadruples_are_rejected(self):
        with self.assertRaises(ValueError):
            four_anchor_star_min_price(((0.0, 0.0), (2.0, 0.0), (0.0, 2.0), (0.5, 0.5)))
        with self.assertRaises(ValueError):
            four_anchor_star_minimizer(
                ((0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (3.0, 0.0))
            )
        with self.assertRaises(ValueError):
            four_anchor_star_min_price(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)))
        with self.assertRaises(ValueError):
            four_anchor_star_min_price(
                ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)), bits=-0.5
            )
        with self.assertRaises(ValueError):
            four_anchor_star_min_price(
                ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (1.0, 1.0))
            )


class TestAnchorHullLowerBound(unittest.TestCase):
    def test_triangle_with_embedded_free_vertex(self):
        a, b, c = _equilateral(side=2.0)
        graph = TensorGraph(
            layout={"a": a, "b": b, "c": c, "x": (0.0, 2.0)},
            indices={"abcx": SharedIndex(("a", "b", "c", "x"), bits=1.5)},
        )
        bound = anchor_hull_lower_bound(graph, ["a", "b", "c"])
        self.assertAlmostEqual(bound, 4.5)
        inside = {
            "a": a,
            "b": b,
            "c": c,
            "x": (1.0, math.sqrt(3.0) / 3.0),
        }
        self.assertAlmostEqual(_price(graph, inside), 4.5)
        value, _ = numeric_single_free_min_price(graph, "x")
        self.assertAlmostEqual(value, 4.5, places=6)

    def test_three_party_hyperedge_is_tight_on_its_anchor_segment(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (2.0, 0.0), "x": (0.7, 1.3)},
            indices={
                "abx": SharedIndex(("a", "b", "x"), bits=1.0),
                "solo": SharedIndex(("a",), bits=5.0),
                "zero": SharedIndex(("a", "b", "x"), bits=0.0),
            },
        )
        bound = anchor_hull_lower_bound(graph, ["a", "b"])
        self.assertAlmostEqual(bound, 2.0)
        on_segment = {"a": (0.0, 0.0), "b": (2.0, 0.0), "x": (1.0, 0.0)}
        self.assertAlmostEqual(_price(graph, on_segment), bound)
        # Anywhere on the segment, not just at an anchor, attains the bound.
        other = dict(on_segment)
        other["x"] = (0.3, 0.0)
        self.assertAlmostEqual(_price(graph, other), bound)
        value, _ = numeric_single_free_min_price(graph, "x")
        self.assertAlmostEqual(value, 2.0, places=6)

    def test_no_fixed_anchors_and_unknown_anchor(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (1.0, 0.0)},
            indices={"ab": SharedIndex(("a", "b"))},
        )
        self.assertEqual(anchor_hull_lower_bound(graph, []), 0.0)
        with self.assertRaises(KeyError):
            anchor_hull_lower_bound(graph, ["missing"])

    def test_bound_holds_for_moving_free_vertices(self):
        anchors = ((0.0, 0.0), (2.0, 0.0))
        graph = TensorGraph(
            layout={"a": anchors[0], "b": anchors[1], "x": (0.5, 1.0), "y": (1.5, -1.0)},
            indices={
                "ab": SharedIndex(("a", "b"), bits=1.0),
                "abx": SharedIndex(("a", "b", "x"), bits=0.5),
                "by": SharedIndex(("b", "y"), bits=2.0),
                "ay": SharedIndex(("a", "y"), bits=1.0),
                "xy": SharedIndex(("x", "y"), bits=0.25),
            },
        )
        bound = anchor_hull_lower_bound(graph, ["a", "b"])
        # Fixed contributions: ab -> 2, abx -> 0.5 * 2 = 1, by/ay -> 0,
        # xy has no fixed party -> 0.
        self.assertAlmostEqual(bound, 3.0)
        for x in ((0.0, 0.0), (1.0, 0.2), (-2.0, 3.0)):
            for y in ((2.0, 0.0), (1.0, -1.0), (5.0, 4.0)):
                layout = {"a": anchors[0], "b": anchors[1], "x": x, "y": y}
                self.assertGreaterEqual(_price(graph, layout), bound - 1e-12)


class TestK4AndStarCounterexamples(unittest.TestCase):
    def test_k4_equilateral_value_is_three_plus_sqrt3(self):
        a, b, c = _equilateral()
        centroid = (0.5, math.sqrt(3.0) / 6.0)
        graph = _k4({"a": a, "b": b, "c": c, "x": (0.1, 0.2)})
        self.assertAlmostEqual(anchor_hull_lower_bound(graph, ["a", "b", "c"]), 3.0)
        expected = 3.0 + math.sqrt(3.0)
        optimal_layout = {"a": a, "b": b, "c": c, "x": centroid}
        self.assertAlmostEqual(_price(graph, optimal_layout), expected)
        start_value = (
            3.0
            + math.dist((0.1, 0.2), a)
            + math.dist((0.1, 0.2), b)
            + math.dist((0.1, 0.2), c)
        )
        self.assertAlmostEqual(graph.total_price(), start_value)
        value, point = numeric_single_free_min_price(graph, "x")
        self.assertAlmostEqual(value, expected, places=6)
        self.assertAlmostEqual(point[0], centroid[0], places=5)
        self.assertAlmostEqual(point[1], centroid[1], places=5)
        # The global min-cut value 3 is not the fixed-triangle optimum.
        self.assertAlmostEqual(global_min_cut(graph)[0], 3.0)
        self.assertGreater(expected, 3.0)

    def test_star_k13_is_not_a_cut_value_and_beats_anchor_positions(self):
        anchors = _equilateral()
        graph = _star(anchors, (0.2, 0.3))
        centroid = (0.5, math.sqrt(3.0) / 6.0)
        centroid_layout = {
            "a": anchors[0],
            "b": anchors[1],
            "c": anchors[2],
            "x": centroid,
        }
        self.assertAlmostEqual(_price(graph, centroid_layout), math.sqrt(3.0))
        for anchor in anchors:
            at_anchor_layout = {
                "a": anchors[0],
                "b": anchors[1],
                "c": anchors[2],
                "x": anchor,
            }
            at_anchor = _price(graph, at_anchor_layout)
            self.assertAlmostEqual(at_anchor, 2.0)
        # Anchor-hull lower bound is 0 here: every edge has one fixed party.
        self.assertEqual(anchor_hull_lower_bound(graph, ["a", "b", "c"]), 0.0)
        self.assertAlmostEqual(global_min_cut(graph)[0], 1.0)
        value, _ = numeric_single_free_min_price(graph, "x")
        self.assertAlmostEqual(value, math.sqrt(3.0), places=6)


class TestConvexitySanity(unittest.TestCase):
    def test_price_is_convex_along_segments(self):
        a, b, c = _equilateral()
        graph = _k4({"a": a, "b": b, "c": c, "x": (0.2, 0.3)})
        first = (0.2, 0.3)
        second = (1.4, -0.6)
        first_value = _price(graph, {"a": a, "b": b, "c": c, "x": first})
        second_value = _price(graph, {"a": a, "b": b, "c": c, "x": second})
        for fraction in (0.25, 0.5, 0.75):
            point = (
                (1.0 - fraction) * first[0] + fraction * second[0],
                (1.0 - fraction) * first[1] + fraction * second[1],
            )
            value = _price(graph, {"a": a, "b": b, "c": c, "x": point})
            self.assertLessEqual(
                value,
                (1.0 - fraction) * first_value + fraction * second_value + 1e-12,
            )


class TestNumericSingleFree(unittest.TestCase):
    def test_regular_pentagon_center_is_optimal(self):
        anchors = tuple(
            (math.cos(2.0 * math.pi * k / 5.0), math.sin(2.0 * math.pi * k / 5.0))
            for k in range(5)
        )
        layout = {f"a{k}": anchor for k, anchor in enumerate(anchors)}
        layout["x"] = (0.7, 0.1)
        graph = TensorGraph(
            layout=layout,
            indices={f"a{k}x": SharedIndex((f"a{k}", "x")) for k in range(5)},
        )
        value, point = numeric_single_free_min_price(graph, "x", iterations=60)
        self.assertAlmostEqual(value, 5.0, places=5)
        self.assertLess(math.hypot(point[0], point[1]), 1e-4)

    def test_single_vertex_graph_and_validation(self):
        graph = TensorGraph(
            layout={"x": (0.3, 0.4)},
            indices={"solo": SharedIndex(("x",), bits=2.0)},
        )
        value, point = numeric_single_free_min_price(graph, "x")
        self.assertEqual(value, 0.0)
        self.assertEqual(point, (0.3, 0.4))
        with self.assertRaises(KeyError):
            numeric_single_free_min_price(graph, "missing")
        with self.assertRaises(ValueError):
            numeric_single_free_min_price(graph, "x", iterations=0)
        with self.assertRaises(ValueError):
            numeric_single_free_min_price(graph, "x", iterations=-3)

    def test_free_vertex_isolated_from_anchors(self):
        graph = TensorGraph(
            layout={"a": (0.0, 0.0), "b": (3.0, 4.0), "x": (10.0, 10.0)},
            indices={
                "ab": SharedIndex(("a", "b"), bits=2.0),
                "x": SharedIndex(("x",), bits=3.0),
            },
        )
        value, _ = numeric_single_free_min_price(graph, "x", iterations=40)
        self.assertAlmostEqual(value, 10.0)


if __name__ == "__main__":
    unittest.main()

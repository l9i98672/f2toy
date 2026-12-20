"""Tests for the set-valued cost operator toy."""

import unittest

from f2toy.set_cost import CostOperator


class TestSetCostOperator(unittest.TestCase):
    def test_fixed_point(self):
        op = CostOperator(lambda s: set(s) | {0}, universe=frozenset(range(4)), name="add-zero")
        result = op.orbit({2, 3})
        self.assertTrue(result.converged)
        self.assertEqual(result.fixed_point, frozenset({0, 2, 3}))
        self.assertEqual(result.cycle_start, 1)
        self.assertEqual(result.cycle_length, 1)

    def test_cycle(self):
        op = CostOperator(
            lambda s: {(x + 1) % 3 for x in s},
            universe=frozenset(range(3)),
            name="mod-3-shift",
        )
        result = op.orbit({0}, max_steps=10)
        self.assertTrue(result.converged)
        self.assertIsNone(result.fixed_point)
        self.assertEqual(result.cycle_start, 0)
        self.assertEqual(result.cycle_length, 3)
        self.assertEqual(result.states, (frozenset({0}), frozenset({1}), frozenset({2})))

    def test_cost_of_cost(self):
        op = CostOperator(lambda s: {len(s)}, universe=frozenset(range(4)))
        self.assertEqual(op.apply({1, 2, 3}), frozenset({3}))
        self.assertEqual(op.apply(op.apply({1, 2, 3})), frozenset({1}))
        self.assertEqual(op.iterate({1, 2, 3}, 2), frozenset({1}))
        self.assertEqual(op.iterate({1, 2, 3}, 3), frozenset({1}))

    def test_infinite_tower_uses_step_budget(self):
        op = CostOperator(lambda s: {s}, name="singleton")
        result = op.orbit(frozenset(), max_steps=3)
        self.assertTrue(result.limit_reached)
        self.assertIsNone(result.cycle_start)
        self.assertEqual(len(result.states), 4)
        self.assertEqual(result.states[0], frozenset())
        self.assertEqual(result.states[1], frozenset({frozenset()}))

    def test_validation(self):
        op = CostOperator(lambda s: {99}, universe=frozenset(range(3)))
        with self.assertRaises(ValueError):
            op.apply({0})
        with self.assertRaises(ValueError):
            op.orbit({0}, max_steps=-1)
        with self.assertRaises(ValueError):
            op.iterate({0}, -1)
        with self.assertRaises(TypeError):
            CostOperator(lambda s: 1).apply({0})


if __name__ == "__main__":
    unittest.main()

"""Tests for the canonical deterministic step-cost semantics."""

import unittest

from f2toy.cost_semantics import StepCost, step_cost, step_cost_iterate
from f2toy.turing import busy_beaver_3


class TestStepCostSemantics(unittest.TestCase):
    def test_cost_of_cost_is_iterated_image(self):
        cost = StepCost(lambda n: n + 1)
        self.assertEqual(cost.cost({0, 2}), frozenset({1, 3}))
        self.assertEqual(cost.cost(cost.cost({0, 2})), frozenset({2, 4}))
        self.assertEqual(cost.cost_n({0, 2}, 2), frozenset({2, 4}))
        self.assertEqual(step_cost(lambda n: n + 1, {0, 2}), frozenset({1, 3}))
        self.assertEqual(step_cost_iterate(lambda n: n + 1, {0, 2}, 2), frozenset({2, 4}))

    def test_finite_step_cost_orbit_detects_cycle(self):
        cost = StepCost(lambda n: (n + 1) % 3)
        orbit = cost.orbit(frozenset({0}), max_steps=10)
        self.assertTrue(orbit.converged)
        self.assertEqual(orbit.cycle_start, 0)
        self.assertEqual(orbit.cycle_length, 3)
        self.assertEqual(orbit.states, (
            frozenset({0}),
            frozenset({1}),
            frozenset({2}),
        ))

    def test_matches_turing_parallel_operator(self):
        machine = busy_beaver_3()
        def encoded_step(state):
            return machine.encode(machine.step(machine.decode(state)))

        cost = StepCost(encoded_step)
        start = frozenset({machine.encode(machine.initial(""))})
        parallel = machine.parallel_operator()
        self.assertEqual(cost.cost(start), parallel.apply(start))
        self.assertEqual(cost.cost_n(start, 2), parallel.apply(parallel.apply(start)))

    def test_validation(self):
        with self.assertRaises(ValueError):
            step_cost_iterate(lambda n: n, {0}, -1)
        with self.assertRaises(ValueError):
            step_cost_iterate(lambda n: n, {0}, True)


if __name__ == "__main__":
    unittest.main()

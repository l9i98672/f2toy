"""Tests for the set-encoded Turing-machine toy."""

import unittest

from f2toy.set_cost import CostOperator
from f2toy.turing import (
    TuringConfiguration,
    binary_increment_machine,
    busy_beaver_3,
)


class TestTuringMachine(unittest.TestCase):
    def test_encode_decode_roundtrip(self):
        machine = binary_increment_machine()
        config = TuringConfiguration("carry", 2, ((0, "1"), (2, "0")))
        self.assertEqual(machine.decode(machine.encode(config)), config)

    def test_binary_increment(self):
        machine = binary_increment_machine()
        for word, expected in [("1011", "1100"), ("111", "1000"), ("0", "1")]:
            result = machine.run(word, head=len(word) - 1, max_steps=50)
            self.assertTrue(result.halted)
            self.assertEqual(result.halt_step, len(word) - len(word.rstrip("1")) + 1)
            last = result.history[-1]
            self.assertEqual(machine.tape_string(last), expected)

    def test_busy_beaver_3(self):
        machine = busy_beaver_3()
        result = machine.run("", max_steps=100)
        self.assertTrue(result.halted)
        self.assertEqual(result.halt_step, 14)
        last = result.history[-1]
        self.assertEqual(machine.tape_string(last).count("1"), 6)

    def test_nonhalting_machine_hits_step_budget(self):
        machine = busy_beaver_3()
        result = machine.run("", max_steps=3)
        self.assertFalse(result.halted)
        self.assertTrue(result.limit_reached)
        self.assertEqual(len(result.history), 4)

    def test_macro_step_batches_outer_iterations(self):
        machine = busy_beaver_3()
        start = machine.initial("")
        macro = machine.accelerated_operator(14)
        orbit = macro.orbit(machine.encode(start), max_steps=2)
        self.assertEqual(len(orbit.states), 2)
        final = machine.decode(orbit.states[-1])
        self.assertEqual(final.state, machine.halt)
        self.assertEqual(machine.tape_string(final).count("1"), 6)
        self.assertEqual(machine.step_n(start, 14), final)

    def test_macro_step_validation(self):
        machine = busy_beaver_3()
        with self.assertRaises(ValueError):
            machine.accelerated_operator(0)
        with self.assertRaises(ValueError):
            machine.step_n(machine.initial(""), -1)

    def test_history_as_cost_set_and_higher_order_orbit(self):
        machine = busy_beaver_3()
        run_cost = machine.run_cost("", max_steps=100)
        self.assertEqual(run_cost.steps, 14)
        self.assertEqual(len(run_cost.cost_set), len(run_cost.run.history))
        final = run_cost.run.history[-1]
        self.assertIn(machine.encode(final), run_cost.cost_set)

        cardinality = CostOperator(lambda state: {len(state)})
        orbit = run_cost.cost_orbit(cardinality, max_steps=10)
        self.assertTrue(orbit.converged)
        self.assertEqual(orbit.states[-1], frozenset({1}))
        self.assertEqual(orbit.cycle_start, 2)
        self.assertEqual(orbit.cycle_length, 1)

    def test_parallel_operator_lifts_one_step_to_sets(self):
        machine = busy_beaver_3()
        run = machine.run("", max_steps=100)
        run_cost = machine.run_cost("", max_steps=100)
        parallel = machine.parallel_operator()
        advanced = parallel.apply(run_cost.cost_set)
        expected = frozenset(machine.encode(config) for config in run.history[1:])
        self.assertEqual(advanced, expected)

    def test_validation(self):
        machine = busy_beaver_3()
        with self.assertRaises(ValueError):
            machine.step(TuringConfiguration("A", 0, ((0, "x"),)))
        with self.assertRaises(ValueError):
            machine.decode(frozenset({("head", 0)}))
        with self.assertRaises(ValueError):
            machine.run("", max_steps=-1)


if __name__ == "__main__":
    unittest.main()

"""Branch/error-path coverage tests for the core toy layers.

These tests close the gaps left by the original suite in field.py, labels.py,
lift2.py, demo.py, truth.py and period.py.  Several of them are regression
tests for real bugs fixed alongside this file (out-of-range field operands,
degree-1 2-adic lifts, invalid quotient-map moduli).
"""

import io
import json
import runpy
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from unittest.mock import patch

from f2toy import (
    GF2Field,
    LaurentPeriodRing,
    TruncatedBdRPlus,
    Value,
    Z2Extension,
    __version__,
    acyclic_solve,
    classical_truth_solutions,
    conj_expr,
    const,
    disj_expr,
    find_irreducible,
    five_element_maps,
    is_irreducible,
    kleene_fixed_point,
    neg_expr,
    solve_truth_system,
    var,
)
from f2toy.demo import build_report, main, summary_lines
from f2toy.field import poly_pow_mod
from f2toy.labels import CyclicRing, ZNAffine, quotient_map
from f2toy.truth import (
    _constants_in,
    disj,
    evaluate_classical,
    evaluate_kleene,
    imp,
    imp_expr,
    is_acyclic_system,
    variables_in,
)
from f2toy.truth import acyclic_solve as truth_acyclic_solve


class TestFieldCoverage(unittest.TestCase):
    def test_polynomial_helpers_edge_cases(self):
        # exponent 2 = 0b10 exercises the "skip multiply" branch of the ladder
        self.assertEqual(poly_pow_mod(2, 2, 0b1011), 0b100)
        self.assertEqual(poly_pow_mod(2, 6, 0b1011), 0b101)
        for bad_degree in (0, -1, -5):
            with self.assertRaises(ValueError):
                find_irreducible(bad_degree)
        self.assertEqual(find_irreducible(1), 0b11)
        with patch("f2toy.field.is_irreducible", return_value=False):
            with self.assertRaises(RuntimeError):
                find_irreducible(2)
        self.assertFalse(is_irreducible(0))
        self.assertFalse(is_irreducible(1))
        self.assertFalse(is_irreducible(0b10))

    def test_field_validation(self):
        for bad_degree in (0, -1, -3):
            with self.assertRaises(ValueError):
                GF2Field(bad_degree)
        with self.assertRaises(ValueError):
            GF2Field(3, modulus=0b111)  # degree mismatch
        with self.assertRaises(ValueError):
            GF2Field(2, modulus=0b110)  # right degree, reducible
        f = GF2Field(1)
        self.assertEqual((f.size, f.modulus), (2, 0b11))
        self.assertTrue(is_irreducible(f.modulus))
        self.assertEqual(f.frobenius_order(), 1)
        self.assertEqual(f.multiplicative_order(1), 1)

    def test_field_operations_and_range_checks(self):
        f = GF2Field(3)
        self.assertEqual(f.sub(5, 3), 6)
        self.assertEqual(f.neg(5), 5)
        self.assertEqual(f.div(6, 3), 2)
        self.assertEqual(f.pow(2, -1), f.inv(2))
        self.assertEqual(f.pow(2, -3), f.pow(f.inv(2), 3))
        self.assertEqual(f.pow(0, 2), 0)
        self.assertEqual(f.pow(0, 0), 1)
        with self.assertRaises(ZeroDivisionError):
            f.pow(0, -1)
        with self.assertRaises(ZeroDivisionError):
            f.div(1, 0)
        with self.assertRaises(ValueError):
            f.multiplicative_order(0)
        self.assertEqual(f.subfield(1), [0, 1])
        self.assertEqual(f.subfield(3), list(range(8)))
        self.assertEqual(f.fixed_field_size(1), 2)
        self.assertEqual(f.fixed_field_size(3), 8)
        self.assertEqual(f.frobenius_power(5, 0), 5)
        self.assertEqual(f.frobenius_power(5, 3), 5)
        self.assertEqual(f.to_poly(5), [1, 0, 1])
        self.assertEqual(f.from_poly([1, 0, 1]), 5)
        self.assertEqual(f.from_poly([3, 2]), 1)  # coefficients reduced mod 2
        with self.assertRaises(ValueError):
            f.from_poly([1, 0, 1, 0])

    def test_field_arithmetic_rejects_out_of_range_elements(self):
        # Regression: add/sub/neg used to accept operands outside the field,
        # e.g. f.neg(9) == 9 on GF(8) and f.add(7, 1) == 6.
        f = GF2Field(3)
        bad = (-1, 8, 100)
        for a in bad:
            with self.assertRaises(ValueError):
                f.add(a, 1)
            with self.assertRaises(ValueError):
                f.add(1, a)
            with self.assertRaises(ValueError):
                f.sub(a, 1)
            with self.assertRaises(ValueError):
                f.sub(1, a)
            with self.assertRaises(ValueError):
                f.neg(a)
            with self.assertRaises(ValueError):
                f.mul(a, 1)
            with self.assertRaises(ValueError):
                f.mul(1, a)
            with self.assertRaises(ValueError):
                f.inv(a)
            with self.assertRaises(ValueError):
                f.pow(a, 1)
            with self.assertRaises(ValueError):
                f.frobenius_power(a, 1)
        for a in range(8):
            for b in range(8):
                self.assertEqual(f.add(a, b), a ^ b)
                self.assertEqual(f.sub(a, b), a ^ b)
                self.assertLess(f.add(a, b), 8)
                self.assertEqual(f.frobenius_power(a, 3), a)


class TestLabelsCoverage(unittest.TestCase):
    def test_cyclic_ring_validation_and_arithmetic(self):
        for bad in (1, 0, -7):
            with self.assertRaises(ValueError):
                CyclicRing(bad)
        z = CyclicRing(60)
        self.assertEqual(repr(z), "Z/60Z")
        self.assertEqual(z.add(59, 2), 1)
        self.assertEqual(z.sub(1, 2), 59)
        self.assertEqual(z.mul(7, 9), 3)
        self.assertEqual(z.neg(1), 59)
        self.assertEqual(z.neg(0), 0)
        self.assertEqual(list(z.elements()), list(range(60)))

    def test_affine_iterates_and_quotient_map(self):
        sheng = five_element_maps()["sheng"]
        self.assertEqual(sheng.iterates(0, 3), [0, 1, 2])
        self.assertEqual(sheng.iterates(0, 0), [])
        self.assertEqual(sheng.iterates(4, 6), [4, 0, 1, 2, 3, 4])
        q = quotient_map(60, 12)
        self.assertEqual(q(37), 1)
        self.assertEqual(q(0), 0)
        self.assertEqual(quotient_map(6, 3)(7), 1)
        self.assertEqual(quotient_map(1, 1)(5), 0)
        with self.assertRaises(ValueError):
            quotient_map(6, 4)
        with self.assertRaises(ValueError):
            quotient_map(6, 0)
        with self.assertRaises(ValueError):
            quotient_map(6, -3)
        # Regression: n <= 0 used to be accepted as a "modulus".
        with self.assertRaises(ValueError):
            quotient_map(0, 1)
        with self.assertRaises(ValueError):
            quotient_map(-6, 3)
        a = ZNAffine(5, 6, 7)
        self.assertEqual((a.a, a.b), (1, 2))
        self.assertEqual(a.apply(4), 1)


class TestLift2Coverage(unittest.TestCase):
    def test_extension_validation_and_degree_one(self):
        # Regression: for degree 1, alpha = x = -1 in (Z/2^k)[x]/(x+1),
        # not 1 (which is only correct mod 2), and Frobenius is the identity.
        r = Z2Extension(1, precision=4)
        self.assertEqual(r.alpha(), r.constant(-1))
        self.assertEqual(r.alpha().c, (15,))
        self.assertEqual(r.frobenius_alpha(), r.alpha())
        self.assertEqual(r.frobenius_order(), 1)
        self.assertEqual(r.frobenius(r.alpha()), r.alpha())
        self.assertEqual(r.frobenius(r.constant(3)), r.constant(3))
        self.assertEqual(r.eval_f(r.alpha()), r.zero())
        self.assertEqual(r.alpha() * r.alpha(), r.one())
        r1 = Z2Extension(1, precision=1)
        self.assertEqual(r1.alpha(), r1.one())
        self.assertEqual(r1.frobenius_order(), 1)
        # precision 1 in higher degree: f(beta) is already 0 mod 2, so the
        # Hensel loop breaks immediately and the ring is just GF(2^d).
        g = Z2Extension(6, precision=1)
        self.assertEqual(g.frobenius_alpha(), g.element([0, 0, 1, 0, 0, 0]))
        self.assertEqual(g.frobenius_order(), 6)
        f = GF2Field(6)
        for s in (0, 1, 5, 63):
            a = g.lift_residue(s)
            self.assertEqual(g.frobenius(a), g.lift_residue(f.frobenius(s)))
        with self.assertRaises(ValueError):
            Z2Extension(3, precision=0)
        with self.assertRaises(ValueError):
            Z2Extension(3, precision=-2)

    def test_element_constructors_and_operators(self):
        r = Z2Extension(6, precision=8)
        s = Z2Extension(6, precision=8)
        a = r.lift_residue(0b101101)
        # padding and modular reduction of coefficients
        self.assertEqual(r.element([1]), r.constant(1))
        self.assertEqual(r.element([257]), r.constant(1))
        self.assertEqual(r.element([-1]), r.constant(255))
        with self.assertRaises(ValueError):
            r.element([1] * 7)
        # accessors
        self.assertEqual(r.alpha().c, (0, 1, 0, 0, 0, 0))
        self.assertEqual(r.zero().c, (0,) * 6)
        self.assertEqual(r.one().c, (1, 0, 0, 0, 0, 0))
        self.assertEqual(r.lift_residue(0b101), r.element([1, 0, 1]))
        self.assertEqual(r.constant(258), r.constant(2))
        # arithmetic operators
        self.assertEqual(a + 1, r.add(a, r.one()))
        self.assertEqual(1 + a, a + 1)
        self.assertEqual(a - 1, r.sub(a, r.one()))
        self.assertEqual(1 - a, r.sub(r.one(), a))
        self.assertEqual(-a, r.neg(a))
        self.assertEqual(a * 2, r.mul(a, r.constant(2)))
        self.assertEqual(2 * a, a * 2)
        self.assertEqual(a ** 2, r.mul(a, a))
        self.assertEqual(a ** 0, r.one())
        self.assertEqual(a ** -1, r.inverse(a))
        self.assertEqual((a ** -1) * a, r.one())
        self.assertEqual(r.pow(r.zero(), 0), r.one())
        self.assertEqual(r.pow(r.zero(), 3), r.zero())
        with self.assertRaises(ZeroDivisionError):
            r.pow(r.zero(), -1)
        # coercion failures and equality/hash/repr
        with self.assertRaises(TypeError):
            a + 1.5
        with self.assertRaises(TypeError):
            a * "x"
        with self.assertRaises(TypeError):
            a + s.one()
        self.assertNotEqual(a, s.lift_residue(0b101101))
        self.assertNotEqual(a, 1)
        self.assertEqual(a, r.lift_residue(0b101101))
        self.assertNotEqual(a, r.lift_residue(0b101100))
        self.assertEqual(hash(a), hash(r.lift_residue(0b101101)))
        self.assertEqual(len({a, r.lift_residue(0b101101)}), 1)
        self.assertEqual(repr(r.constant(3)), "Z2Element((3, 0, 0, 0, 0, 0))")

    def test_extension_error_paths(self):
        a = Z2Extension(3, precision=4)
        b = Z2Extension(3, precision=4)
        x = b.constant(3)
        calls = [
            lambda: a.sub(a.one(), x),
            lambda: a.sub(x, a.one()),
            lambda: a.mul(a.one(), x),
            lambda: a.mul(x, a.one()),
            lambda: a.translate(x, 1),
            lambda: a.pow(x, -1),
            lambda: a.pow(x, 0),
        ]
        for call in calls:
            with self.assertRaises(TypeError):
                call()
        with self.assertRaises(ZeroDivisionError):
            a.inverse(a.constant(2))
        with self.assertRaises(ZeroDivisionError):
            a.inverse(a.zero())
        with self.assertRaises(ZeroDivisionError):
            a.pow(a.zero(), -1)
        self.assertEqual(a.pow(a.alpha(), -1), a.inverse(a.alpha()))
        self.assertEqual(a.pow(a.alpha(), 0), a.one())
        # field/polynomial constructor arguments
        f = GF2Field(3)
        c = Z2Extension(field=f, precision=5)
        self.assertIs(c.field, f)
        self.assertEqual(c.degree, 3)
        d = Z2Extension(3, 5, polynomial=0b1011)
        self.assertEqual(d.field.modulus, 0b1011)
        self.assertEqual(d.frobenius_order(), 3)
        e = Z2Extension(3, 4)
        self.assertEqual(e.precision, 4)
        self.assertEqual(
            a.translate(a.alpha(), 0b101),
            a.alpha() + a.lift_residue(0b101),
        )
        self.assertEqual(a.reduce_mod2(a.lift_residue(0b101)), 0b101)


class TestDemoCoverage(unittest.TestCase):
    def test_default_report_and_summary(self):
        rep = build_report()
        self.assertEqual(rep["field"]["degree"], 6)
        self.assertTrue(rep["finite"]["mu_available"])
        self.assertTrue(all(rep["lift"]["reduction_checks"].values()))
        self.assertIn("mu_lift", rep["lift"]["reduction_checks"])
        self.assertFalse(rep["field"]["frobenius_in_linear_monoid"])
        self.assertEqual(rep["lift"]["frobenius_order"], 6)
        self.assertEqual(rep["labels"]["sexagenary_ring"], "Z/60Z")
        lines = summary_lines(rep)
        self.assertEqual(len(lines), 9)
        joined = "\n".join(lines)
        self.assertIn("finite layer d=6", joined)
        self.assertIn("mu: rank=", joined)
        self.assertNotIn("mu: not defined", joined)
        self.assertIn("frobenius order=6", joined)

        small = build_report(2, 3)
        self.assertFalse(small["finite"]["mu_available"])
        self.assertIn("mu: not defined", "\n".join(summary_lines(small)))

    def test_main_text_json_and_errors(self):
        class ReconfigurableStdout(io.StringIO):
            def __init__(self):
                super().__init__()
                self.reconfigured = []

            def reconfigure(self, **kwargs):
                self.reconfigured.append(kwargs)

        fake = ReconfigurableStdout()
        with patch.object(sys, "stdout", fake):
            rc = main(["--d", "2", "--precision", "3", "--text"])
        self.assertEqual(rc, 0)
        self.assertEqual(
            fake.reconfigured, [{"encoding": "utf-8", "errors": "replace"}]
        )
        text = fake.getvalue()
        self.assertIn("finite layer d=2", text)
        self.assertIn("mu: not defined", text)

        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["--d", "2", "--precision", "3", "--json"])
        self.assertEqual(rc, 0)
        parsed = json.loads(out.getvalue())
        self.assertEqual(parsed["field"]["degree"], 2)
        self.assertEqual(parsed["lift"]["precision"], 3)

        out = io.StringIO()
        with redirect_stdout(out):
            with self.assertRaises(SystemExit) as cm:
                main(["--version"])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn(__version__, out.getvalue())

        err = io.StringIO()
        with redirect_stderr(err):
            with self.assertRaises(SystemExit) as cm:
                main(["--d", "1"])
        self.assertEqual(cm.exception.code, 2)
        self.assertIn("--d must be >= 2", err.getvalue())

    def test_python_m_f2toy_entry_point(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["f2toy", "--version"]):
            with redirect_stdout(out):
                with self.assertRaises(SystemExit) as cm:
                    runpy.run_module("f2toy", run_name="__main__")
        self.assertEqual(cm.exception.code, 0)
        self.assertEqual(out.getvalue().strip(), f"f2toy {__version__}")


class TestTruthCoverage(unittest.TestCase):
    def test_three_valued_connectives(self):
        T, F, U = Value.TRUE, Value.FALSE, Value.UNKNOWN
        self.assertIs(disj(T, U), T)
        self.assertIs(disj(U, T), T)
        self.assertIs(disj(F, U), U)
        self.assertIs(disj(U, U), U)
        self.assertIs(disj(F, F), F)
        table = {
            (T, T): T,
            (T, F): F,
            (T, U): U,
            (F, T): T,
            (F, F): T,
            (F, U): T,
            (U, T): T,
            (U, F): U,
            (U, U): U,
        }
        for (a, b), expected in table.items():
            self.assertIs(imp(a, b), expected)

    def test_expression_evaluation_all_constructors(self):
        env = {"p": Value.TRUE, "q": Value.FALSE}
        self.assertIs(
            evaluate_kleene(disj_expr(var("p"), var("q")), env), Value.TRUE
        )
        self.assertIs(
            evaluate_kleene(disj_expr(var("q"), var("missing")), env),
            Value.UNKNOWN,
        )
        self.assertIs(
            evaluate_kleene(imp_expr(var("p"), var("q")), env), Value.FALSE
        )
        self.assertIs(
            evaluate_kleene(imp_expr(var("q"), var("missing")), env),
            Value.TRUE,
        )
        self.assertIs(
            evaluate_kleene(imp_expr(var("p"), var("missing")), env),
            Value.UNKNOWN,
        )
        self.assertIs(evaluate_kleene(neg_expr(var("p")), env), Value.FALSE)
        self.assertIs(
            evaluate_kleene(conj_expr(var("p"), var("q")), env), Value.FALSE
        )

        benv = {"p": True, "q": False}
        self.assertTrue(evaluate_classical(const(True), benv))
        self.assertFalse(evaluate_classical(const(False), benv))
        self.assertFalse(evaluate_classical(var("q"), benv))
        self.assertFalse(evaluate_classical(neg_expr(var("p")), benv))
        self.assertFalse(evaluate_classical(conj_expr(var("p"), var("q")), benv))
        self.assertTrue(evaluate_classical(disj_expr(var("p"), var("q")), benv))
        self.assertFalse(evaluate_classical(disj_expr(var("q"), var("q")), benv))
        self.assertTrue(evaluate_classical(imp_expr(var("q"), var("p")), benv))
        self.assertFalse(evaluate_classical(imp_expr(var("p"), var("q")), benv))

    def test_malformed_expressions_are_rejected(self):
        bad = ("bogus",)
        with self.assertRaises(ValueError):
            evaluate_kleene(bad, {})
        with self.assertRaises(ValueError):
            evaluate_classical(bad, {})
        with self.assertRaises(ValueError):
            variables_in(bad)
        with self.assertRaises(ValueError):
            _constants_in(bad)

    def test_variable_and_constant_collection(self):
        self.assertEqual(variables_in(const(True)), set())
        self.assertEqual(variables_in(var("x")), {"x"})
        self.assertEqual(variables_in(neg_expr(var("x"))), {"x"})
        self.assertEqual(
            variables_in(conj_expr(var("x"), var("y"))), {"x", "y"}
        )
        self.assertEqual(
            variables_in(disj_expr(var("x"), var("y"))), {"x", "y"}
        )
        self.assertEqual(
            variables_in(imp_expr(var("x"), const(False))), {"x"}
        )
        self.assertEqual(_constants_in(const(Value.UNKNOWN)), [Value.UNKNOWN])
        self.assertEqual(_constants_in(var("x")), [])
        self.assertEqual(_constants_in(neg_expr(const(True))), [Value.TRUE])
        self.assertEqual(
            _constants_in(disj_expr(const(True), const(False))),
            [Value.TRUE, Value.FALSE],
        )
        self.assertEqual(
            _constants_in(imp_expr(var("x"), const(True))), [Value.TRUE]
        )
        self.assertEqual(
            _constants_in(conj_expr(var("x"), const(False))), [Value.FALSE]
        )

    def test_acyclic_solver_covers_all_operators_and_dangling_refs(self):
        defs = {
            "a": const(True),
            "b": disj_expr(var("a"), const(False)),
            "c": imp_expr(var("b"), var("a")),
            "d": conj_expr(var("c"), neg_expr(var("a"))),
        }
        fast = truth_acyclic_solve(defs)
        slow, _ = kleene_fixed_point(defs)
        self.assertEqual(fast, slow)
        self.assertEqual(
            fast,
            {
                "a": Value.TRUE,
                "b": Value.TRUE,
                "c": Value.TRUE,
                "d": Value.FALSE,
            },
        )
        # Undefined references are tolerated by the graph check and rejected
        # by the fast evaluator; the general solver falls back to UNKNOWN.
        dangling = {"x": var("y")}
        self.assertTrue(is_acyclic_system(dangling))
        with self.assertRaises(ValueError):
            truth_acyclic_solve(dangling)
        self.assertEqual(solve_truth_system(dangling), {"x": Value.UNKNOWN})
        # Empty systems
        self.assertEqual(acyclic_solve({}), {})
        self.assertEqual(kleene_fixed_point({}), ({}, 0))
        self.assertEqual(solve_truth_system({}), {})
        self.assertEqual(classical_truth_solutions({}), [{}])

    def test_classical_truth_tables(self):
        # classical_truth_solutions exercises and/or/imp evaluation paths
        defs = {
            "x": disj_expr(var("y"), const(False)),
            "y": imp_expr(var("z"), var("z")),
            "z": neg_expr(const(False)),
        }
        sols = classical_truth_solutions(defs)
        self.assertEqual(len(sols), 1)
        self.assertEqual(sols[0], {"x": True, "y": True, "z": True})


class TestPeriodCoverage(unittest.TestCase):
    def test_period_element_operators_and_errors(self):
        R = TruncatedBdRPlus(precision=5)
        S = TruncatedBdRPlus(precision=6)
        t = R.t
        a = R.element([1, 2])
        self.assertEqual(a + 1, R.element([2, 2]))
        self.assertEqual(1 + a, a + 1)
        self.assertEqual(a - 1, R.element([0, 2]))
        self.assertEqual(1 - a, R.element([0, -2]))
        self.assertEqual(
            Fraction(1, 2) - a, R.element([Fraction(-1, 2), -2])
        )
        self.assertEqual(t - a, R.element([-1, -1]))
        self.assertEqual(-a, R.element([-1, -2]))
        self.assertEqual(a * 2, R.element([2, 4]))
        self.assertEqual(2 * a, a * 2)
        for other in (S.one, 1.5, "x"):
            with self.assertRaises(TypeError):
                a + other
            with self.assertRaises(TypeError):
                a * other
            with self.assertRaises(TypeError):
                other - a
        with self.assertRaises(TypeError):
            S.one + a
        self.assertNotEqual(R.one, 1)
        self.assertNotEqual(R.one, S.one)
        self.assertEqual(hash(R.one), hash(R.element([1])))
        self.assertEqual(len({R.one, R.element([1, 0])}), 1)
        self.assertEqual(repr(R.zero), "PeriodElement(0)")
        self.assertEqual(repr(R.one), "PeriodElement(1*t^0)")
        self.assertEqual(repr(a), "PeriodElement(1*t^0 + 2*t^1)")
        self.assertEqual(
            repr(R.element([0, 2, 0, 3])),
            "PeriodElement(2*t^1 + 3*t^3)",
        )

    def test_truncated_ring_validation_pow_and_actions(self):
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                TruncatedBdRPlus(precision=bad)
        for bad_p in (1, 0, -3):
            with self.assertRaises(ValueError):
                TruncatedBdRPlus(precision=3, p=bad_p)
        R = TruncatedBdRPlus(precision=5)
        S = TruncatedBdRPlus(precision=5)
        t = R.t
        u = 1 + t
        self.assertEqual(u ** -1, R.inverse(u))
        self.assertEqual(u ** -2, R.inverse(u) ** 2)
        self.assertEqual(u ** 0, R.one)
        self.assertEqual(t ** 3, R.t_power(3))
        with self.assertRaises(ZeroDivisionError):
            t ** -1
        for call in (
            lambda: R.add(R.one, S.one),
            lambda: R.sub(R.one, S.one),
            lambda: R.neg(S.one),
            lambda: R.mul(R.one, S.one),
            lambda: R.inverse(S.one),
            lambda: R.pow(S.one, 2),
            lambda: R.filtration_level(S.one),
            lambda: R.frobenius(S.one),
            lambda: R.sign_action(S.one),
            lambda: R.in_filtration(S.one, 0),
        ):
            with self.assertRaises(TypeError):
                call()
        self.assertTrue(R.in_filtration(R.one, -3))
        self.assertTrue(R.in_filtration(R.zero, 99))
        self.assertFalse(R.in_filtration(R.one, 99))
        R3 = TruncatedBdRPlus(precision=3, p=3)
        self.assertEqual(R3.frobenius(R3.t), 3 * R3.t)
        self.assertEqual(R3.frobenius(1 + R3.t), 1 + 3 * R3.t)

    def test_laurent_construction_and_repr(self):
        L = LaurentPeriodRing()
        M = LaurentPeriodRing()
        t = L.t
        # list-of-pairs input (non-dict branch)
        self.assertEqual(L.element([(1, 2), (0, 3)]), 3 + 2 * t)
        self.assertEqual(L.element([]), L.zero)
        for bad in (
            Fraction(1, 2),
            "1",
            "abc",
            float("inf"),
            object(),
        ):
            with self.assertRaises(ValueError):
                L.element({bad: 1})
        with self.assertRaises(ValueError):
            L.element([(1.5, 1)])
        self.assertEqual(L.element({0: 0, 1: 2}).terms, {1: Fraction(2)})
        self.assertEqual(repr(L.zero), "LaurentPeriodElement(0)")
        self.assertEqual(repr(L.one), "LaurentPeriodElement(1*t^0)")
        self.assertEqual(
            repr(t + 2 * L.t_power(-1)),
            "LaurentPeriodElement(2*t^-1 + 1*t^1)",
        )
        self.assertNotEqual(L.one, 1)
        self.assertNotEqual(L.one, M.one)

    def test_laurent_operators_and_errors(self):
        L = LaurentPeriodRing()
        M = LaurentPeriodRing()
        t, u = L.t, L.t_inv
        self.assertEqual(t + 1, 1 + t)
        self.assertEqual(t - 1, L.scalar(-1) + t)
        self.assertEqual(1 - t, L.one - t)
        self.assertEqual(1 - u, L.one - u)
        self.assertEqual(2 - t, L.scalar(2) - t)
        self.assertEqual(Fraction(1, 2) - u, L.scalar(Fraction(1, 2)) - u)
        self.assertEqual(-t, L.scalar(-1) * t)
        self.assertEqual(t * 2, 2 * t)
        self.assertEqual(t ** 2, t * t)
        self.assertEqual(t ** 0, L.one)
        self.assertEqual(t ** -1, u)
        self.assertEqual(
            (2 * t ** 3) ** -2, L.inverse(2 * t ** 3) ** 2
        )
        with self.assertRaises(ZeroDivisionError):
            (1 + t) ** -1
        for bad in (M.one, 1.5, "x"):
            with self.assertRaises(TypeError):
                t + bad
            with self.assertRaises(TypeError):
                t * bad
            with self.assertRaises(TypeError):
                bad - t
        with self.assertRaises(TypeError):
            M.one + t

    def test_laurent_ring_validation_and_actions(self):
        for bad_p in (1, 0, -2):
            with self.assertRaises(ValueError):
                LaurentPeriodRing(p=bad_p)
        L = LaurentPeriodRing()
        M = LaurentPeriodRing()
        t = L.t
        for call in (
            lambda: L.add(L.one, M.one),
            lambda: L.sub(L.one, M.one),
            lambda: L.neg(M.one),
            lambda: L.mul(L.one, M.one),
            lambda: L.pow(M.one, 2),
            lambda: L.inverse(M.one),
            lambda: L.is_unit(M.one),
            lambda: L.valuation(M.one),
            lambda: L.in_filtration(M.one, 0),
            lambda: L.sign_action(M.one),
            lambda: L.frobenius(M.one),
        ):
            with self.assertRaises(TypeError):
                call()
        self.assertFalse(L.is_unit(L.zero))
        self.assertTrue(L.is_unit(2 * L.t_power(-2)))
        self.assertIsNone(L.valuation(L.zero))
        self.assertTrue(L.in_filtration(L.zero, 5))
        self.assertTrue(L.in_filtration(t ** 2, -2))
        self.assertFalse(L.in_filtration(t ** 2, 3))
        self.assertEqual(L.sign_action(L.t_inv), -L.t_inv)
        self.assertEqual(L.sign_action(1 + t + t ** 2), 1 - t + t ** 2)
        self.assertEqual(L.frobenius(t), 2 * t)
        self.assertEqual(L.frobenius(L.t_inv), Fraction(1, 2) * L.t_inv)
        # coefficient cancellation removes terms from the sparse dict
        self.assertEqual((1 + t + t ** 2) + (-1 - t), L.t ** 2)
        self.assertEqual(L.t + (-L.t), L.zero)
        L3 = LaurentPeriodRing(p=3)
        self.assertEqual(L3.frobenius(L3.t), 3 * L3.t)
        self.assertEqual(
            L3.frobenius(L3.t_inv), Fraction(1, 3) * L3.t_inv
        )
        self.assertEqual(L.t_power(-2), L.t_inv ** 2)


if __name__ == "__main__":
    unittest.main()

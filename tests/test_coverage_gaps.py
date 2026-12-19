"""Targeted tests for previously uncovered non-defensive paths."""

import unittest
from fractions import Fraction

from f2toy import (
    AffineMap,
    GF2Field,
    LinearMap,
    PriceModel,
    QpFilteredPhiModule,
    RankOneUnramifiedFilteredPhiModule,
    Z2Extension,
    affine_fixed_points,
    affine_monoid,
    crt,
    generated_affine_monoid,
    generated_linear_monoid,
    price_bits,
    price_values,
    solve_linear,
    unit_group,
)
from f2toy.hodge import (
    _integer,
    _mat_inv,
    _nullspace,
    _rational_roots,
)


class TestFiniteCoverageGaps(unittest.TestCase):
    def test_from_rows_and_composition_helpers(self):
        identity = LinearMap.from_rows([0b001, 0b010, 0b100])
        self.assertEqual(identity.images, (1, 2, 4))
        self.assertEqual(
            LinearMap.from_rows([0b001, 0b010, 0b100], d=3).images,
            (1, 2, 4),
        )
        self.assertTrue(identity.is_equal(LinearMap.identity(3)))
        self.assertFalse(identity.is_equal(LinearMap.reversal(3)))
        # from_rows without explicit d infers the dimension from the rows
        self.assertEqual(LinearMap.from_rows([0b01, 0b10], d=None).d, 2)
        with self.assertRaises(ValueError):
            LinearMap.identity(2).compose(LinearMap.identity(3))
        # __matmul__ and compose agree
        rho = LinearMap.reversal(3)
        self.assertEqual((rho @ rho).images, identity.images)

    def test_affine_apply_matmul_and_nonempty_fixed_points(self):
        shift = AffineMap(LinearMap.identity(2), 1)
        self.assertEqual(shift.apply(0b10), 0b11)
        translation = AffineMap.translation(2, 1)
        self.assertEqual((translation @ shift).shift, 0)
        fixed = AffineMap(LinearMap.identity(2), 0)
        self.assertEqual(affine_fixed_points(fixed), [0, 1, 2, 3])
        # solve_linear with inferred d and a nonzero particular solution
        result = solve_linear((1, 2), 3)
        self.assertIsNotNone(result)
        assert result is not None
        particular, kernel = result
        self.assertEqual(particular, 3)
        self.assertEqual(kernel, [])
        degenerate = solve_linear((1, 1), 1)
        self.assertIsNotNone(degenerate)
        assert degenerate is not None
        self.assertEqual(len(degenerate[1]), 1)

    def test_empty_generators_limits_and_non_six_affine_monoid(self):
        self.assertEqual(generated_linear_monoid([]), [])
        self.assertEqual(generated_affine_monoid([]), [])
        with self.assertRaises(RuntimeError):
            generated_linear_monoid([LinearMap.reversal(2)], limit=1)
        with self.assertRaises(RuntimeError):
            generated_affine_monoid(
                [AffineMap.translation(1, 1)], limit=1
            )
        # d != 6 uses only rho as the linear generator
        self.assertEqual(len(affine_monoid(2)), 8)


class TestFieldCoverageGaps(unittest.TestCase):
    def test_nonprimitive_modulus_uses_fallback(self):
        # x^4+x^3+x^2+x+1 is irreducible over F2, but its root has order 5.
        field = GF2Field(4, modulus=0b11111)
        self.assertIsNone(field._exp)
        for a in range(field.size):
            for b in range(field.size):
                self.assertEqual(field.mul(a, b), field._raw_mul(a, b))
        for a in range(1, field.size):
            self.assertEqual(field.mul(a, field.inv(a)), 1)
            self.assertEqual(field.pow(a, 5), field._raw_pow(a, 5))


class TestHodgeCoverageGaps(unittest.TestCase):
    def test_small_linear_algebra_helpers(self):
        with self.assertRaises(ValueError):
            _mat_inv([[1, 2], [2, 4]])
        self.assertEqual(_nullspace([]), [])
        self.assertEqual(_nullspace([[1, 0], [0, 1]]), [])
        with self.assertRaises(ValueError):
            _integer(1.5, "x")
        with self.assertRaises(ValueError):
            _integer("not-an-int", "x")

    def test_rational_root_edge_cases(self):
        self.assertEqual(_rational_roots([0, 0, 0]), [])
        self.assertEqual(_rational_roots([-1, 2]), [Fraction(2, 1)])
        self.assertEqual(_rational_roots([6, 7, 2]), [Fraction(-2, 3), Fraction(-1, 2)])
        self.assertEqual(_rational_roots([0, 0, 1, -1]), [1])

    def test_module_validation_and_cached_fil_dim(self):
        dom = [[1, 0], [0, 1]]
        module = QpFilteredPhiModule([2, 1], {0: dom, 1: [[1, 0]]})
        self.assertEqual(module._fil_dim(0), 2)
        self.assertEqual(module._fil_dim(1), 1)
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([], {0: dom})
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 0], {0: dom})
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 1], {})
        with self.assertRaises(ValueError):
            QpFilteredPhiModule.from_matrix(
                [[2, 0], [0, 1]], {0: [[1, 0]], 1: [[1]]}
            )

    def test_rank_one_cross_ring_rejected(self):
        ring1 = Z2Extension(6, precision=8)
        ring2 = Z2Extension(6, precision=8)
        with self.assertRaises(TypeError):
            RankOneUnramifiedFilteredPhiModule(ring1, ring2.one(), 0)


class TestAbelianCostTruthCoverageGaps(unittest.TestCase):
    def test_crt_degenerate_moduli_and_errors(self):
        self.assertEqual(crt([1, 1], [4, 2]), 1)
        self.assertEqual(crt([3, 1], [4, 2]), 3)
        with self.assertRaises(ValueError):
            crt([], [])
        with self.assertRaises(ValueError):
            crt([0], [0])

    def test_character_negative_power_inverse_and_repr(self):
        group = unit_group(5)
        chars = group.characters()
        identity, chi = chars[0], chars[1]
        self.assertEqual(chi ** -1, chi.inverse())
        self.assertEqual(~chi, chi.inverse())
        self.assertEqual(chi * chi.inverse(), identity)
        other = unit_group(7).characters()[0]
        with self.assertRaises(ValueError):
            _ = other * chi
        self.assertIn("UnitGroup(5)", repr(group))
        self.assertIn("DirichletCharacter(mod 5", repr(chi))

    def test_price_model_total(self):
        model = PriceModel({"a": (0.0, 0.0), "b": (2.0, 0.0)})
        self.assertEqual(model.total({"x": ["a", "b"]}, bits=2), 4.0)
        self.assertEqual(model.total({"x": ["a", "b"], "y": ["a"]}, bits=1), 2.0)
        with self.assertRaises(ValueError):
            PriceModel({"a": (0.0, 0.0)}).price(["a"], bits=1, values=2)
        with self.assertRaises(ValueError):
            price_values([], 0)
        with self.assertRaises(ValueError):
            price_bits([], -1)
        with self.assertRaises(ValueError):
            model.total_mixed({"x": (["a"], 1, 2)})


if __name__ == "__main__":
    unittest.main()

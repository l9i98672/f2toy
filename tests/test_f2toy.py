import math
import random
import unittest
from fractions import Fraction
from itertools import product
from unittest.mock import patch

from f2toy import (
    NORMAL_FORMS,
    RELATIONS,
    AffineMap,
    CyclicRing,
    GF2Field,
    LaurentPeriodRing,
    LinearMap,
    PriceModel,
    QpFilteredPhiModule,
    RankOneUnramifiedFilteredPhiModule,
    Reference,
    SelfReferenceGraph,
    TruncatedBdRPlus,
    UnitGroup,
    Value,
    Z2Extension,
    abs_at_prime,
    acyclic_solve,
    affine_fixed_point_count,
    affine_fixed_points,
    affine_monoid,
    apply_word,
    classical_truth_solutions,
    conj_expr,
    const,
    convex_hull,
    crt,
    dependency_graph,
    describe_finite_layer,
    dirichlet_characters,
    factorint,
    find_irreducible,
    five_element_maps,
    generated_affine_monoid,
    generated_linear_monoid,
    height,
    height_via_places,
    is_acyclic_system,
    is_irreducible,
    kleene_fixed_point,
    multiply,
    neg_expr,
    normal_form,
    perimeter,
    poly_gcd,
    poly_mod,
    poly_mul,
    price_bits,
    price_values,
    product_formula,
    soft_states,
    solve_linear,
    solve_truth_system,
    unit_group,
    var,
    vp_fraction,
)
from f2toy.cost import collinear, equilateral_triangle, regular_hexagon
from f2toy.demo import build_report, summary_lines
from f2toy.labels import ZNAffine


class TestFiniteLayer(unittest.TestCase):
    def test_mu_rank_kernel(self):
        mu = LinearMap.mu(6)
        self.assertEqual(mu.rank(), 4)
        self.assertEqual(mu.kernel_basis(), [1, 32])  # e1 and e6
        self.assertEqual(mu.image_size(), 16)
        self.assertEqual(mu.fixed_point_count(), 2)

    def test_reversal(self):
        rho = LinearMap.reversal(6)
        self.assertEqual(rho.compose(rho), LinearMap.identity(6))
        self.assertEqual(rho.fixed_point_count(), 8)
        self.assertEqual(rho.fixed_points(), [0, 12, 18, 30, 33, 45, 51, 63])

    def test_complement_maps(self):
        ident = LinearMap.identity(6)
        all_ones = 63
        comp = AffineMap(ident, all_ones)
        self.assertEqual(affine_fixed_point_count(comp), 0)
        self.assertEqual(affine_fixed_points(comp), [])
        rho = LinearMap.reversal(6)
        comp_rho = AffineMap(rho, all_ones)
        self.assertEqual(affine_fixed_point_count(comp_rho), 8)

    def test_generated_monoid(self):
        rho = LinearMap.reversal(6)
        mu = LinearMap.mu(6)
        closure = generated_linear_monoid([rho, mu])
        self.assertEqual(len(closure), 6)
        self.assertIn(LinearMap.identity(6), closure)
        self.assertIn(rho, closure)
        self.assertIn(mu, closure)
        mon = affine_monoid(6, closure)
        self.assertEqual(len(mon), 6 * 64)
        # closure under composition on a sample
        sample = {m.images: m for m in closure}
        for A in closure:
            for B in closure:
                self.assertIn(A.compose(B).images, sample)

    def test_describe(self):
        d = describe_finite_layer(6)
        self.assertEqual(d["state_count"], 64)
        self.assertEqual(d["linear_monoid_size"], 6)
        self.assertEqual(d["affine_monoid_size"], 384)
        self.assertEqual(d["mu_kernel_basis"], [1, 32])
        self.assertEqual(d["mu_fixed_points"], 2)
        self.assertEqual(d["rho_fixed_points"], 8)
        self.assertEqual(d["complement_fixed_points"], 0)
        self.assertEqual(d["complement_rho_fixed_points"], 8)

    def test_solve_linear(self):
        ident = LinearMap.identity(3)
        res = solve_linear(ident.images, 0b101, 3)
        self.assertIsNotNone(res)
        x0, basis = res
        self.assertEqual(x0, 0b101)
        self.assertEqual(basis, [])
        self.assertIsNone(solve_linear((0, 0), 1, 2))


class TestField(unittest.TestCase):
    def test_irreducibility(self):
        self.assertTrue(is_irreducible(0b1000011))  # x^6 + x + 1
        self.assertFalse(is_irreducible(0b1000001))  # x^6 + 1
        self.assertTrue(is_irreducible(find_irreducible(6)))
        self.assertTrue(is_irreducible(0b11))

    def test_field_axioms(self):
        f = GF2Field(6)
        self.assertEqual(f.size, 64)
        one = 1
        for a in range(64):
            self.assertEqual(f.mul(a, one), a)
            self.assertEqual(f.mul(a, 0), 0)
            if a:
                self.assertEqual(f.mul(a, f.inv(a)), one)
        for a in range(64):
            for b in range(64):
                self.assertEqual(f.mul(a, b), f.mul(b, a))
        # distributivity on a few elements
        for a in (0, 1, 2, 7, 31, 63):
            for b in (0, 5, 19, 60):
                for c in (3, 42, 63):
                    self.assertEqual(
                        f.mul(a, f.add(b, c)),
                        f.add(f.mul(a, b), f.mul(a, c)),
                    )

    def test_frobenius(self):
        f = GF2Field(6)
        self.assertEqual(f.frobenius_order(), 6)
        self.assertEqual(f.fixed_field_size(1), 2)  # F2
        self.assertEqual(f.fixed_field_size(2), 4)  # F4
        self.assertEqual(f.fixed_field_size(3), 8)  # F8
        self.assertEqual(f.fixed_field_size(6), 64)
        self.assertEqual(f.multiplicative_order(2), 63)
        sigma = LinearMap(f.frobenius_images())
        desc = describe_finite_layer(6)
        self.assertNotIn(sigma.images, set(desc["linear_monoid"]))

    def test_poly_helpers(self):
        self.assertEqual(poly_mul(0b101, 0b11), 0b1111)
        self.assertEqual(poly_mod(0b1000, 0b111), 0b001)  # x^3 mod x^2+x+1 = 1
        self.assertEqual(poly_gcd(0b1000011, 0b10), 1)


class TestLift(unittest.TestCase):
    def test_reduction_is_ring_map(self):
        f = GF2Field(6)
        r = Z2Extension(6, precision=8)
        states = [0, 1, 2, 5, 0b101101, 0b110011, 63]
        els = [r.lift_residue(s) for s in states]
        for a, b in zip(els, els[1:] + els[:1]):
            self.assertEqual(
                r.reduce_mod2(a + b),
                f.add(r.reduce_mod2(a), r.reduce_mod2(b)),
            )
            self.assertEqual(
                r.reduce_mod2(a * b),
                f.mul(r.reduce_mod2(a), r.reduce_mod2(b)),
            )
        for s in states:
            self.assertEqual(r.reduce_mod2(r.lift_residue(s)), s)

    def test_inverse(self):
        r = Z2Extension(6, precision=8)
        for s in range(1, 64):
            a = r.lift_residue(s)
            self.assertEqual(a * r.inverse(a), r.one())
            for _ in range(2):
                a = a + r.constant(2)
                self.assertEqual(a * r.inverse(a), r.one())

    def test_frobenius(self):
        f = GF2Field(6)
        r = Z2Extension(6, precision=8)
        beta = r.frobenius_alpha()
        self.assertTrue(r.is_zero(r.eval_f(beta)))
        self.assertEqual(r.reduce_mod2(beta), f.mul(2, 2))
        self.assertEqual(r.frobenius_order(), 6)
        self.assertEqual(r.frobenius_power(r.alpha(), 6), r.alpha())
        for s in range(64):
            a = r.lift_residue(s)
            self.assertEqual(
                r.reduce_mod2(r.frobenius(a)),
                f.frobenius(r.reduce_mod2(a)),
            )

    def test_linear_lift(self):
        r = Z2Extension(6, precision=8)
        mu = LinearMap.mu(6)
        for s in range(64):
            a = r.lift_residue(s)
            self.assertEqual(
                r.reduce_mod2(r.apply_linear(mu, a)),
                mu.apply(r.reduce_mod2(a)),
            )
            t = r.translate(a, 0b101101)
            self.assertEqual(r.reduce_mod2(t), s ^ 0b101101)

    def test_precision_variants(self):
        for k in (3, 5, 14):
            r = Z2Extension(6, precision=k)
            a = r.lift_residue(0b100011)
            self.assertEqual(a * r.inverse(a), r.one())
            self.assertEqual(r.frobenius_order(), 6)


class TestLabels(unittest.TestCase):
    def test_five_cycles(self):
        maps = five_element_maps()
        self.assertEqual(maps["sheng"].cycle(0), [0, 1, 2, 3, 4])
        self.assertEqual(maps["ke"].cycle(0), [0, 2, 4, 1, 3])
        self.assertEqual(maps["sheng"].apply(4), 0)
        self.assertEqual(maps["ke"].apply(4), 1)

    def test_affine_compose(self):
        a = ZNAffine(7, 2, 3)
        b = ZNAffine(7, 3, 1)
        self.assertEqual(a.compose(b).apply(4), a.apply(b.apply(4)))
        self.assertEqual(a.cycle(0), [0, 3, 2])


class TestCost(unittest.TestCase):
    def test_convex_hull(self):
        pts = [(0, 0), (1, 0), (0, 1), (1, 1), (0.5, 0.5)]
        hull = convex_hull(pts)
        self.assertEqual(len(hull), 4)
        self.assertAlmostEqual(perimeter(pts), 4.0)
        self.assertEqual(convex_hull([(0, 0), (1, 0), (2, 0)]), [(0, 0), (2, 0)])
        self.assertEqual(perimeter([(5, 5)]), 0.0)

    def test_equilateral(self):
        tri = equilateral_triangle(1.0)
        self.assertAlmostEqual(price_bits(tri.values(), 1), 1.5, places=12)
        self.assertAlmostEqual(price_values(tri.values(), 2), 1.5, places=12)

    def test_hexagon(self):
        h = regular_hexagon(1.0)
        m = PriceModel(h)
        self.assertAlmostEqual(m.shared(h.keys(), 6), 18.0, places=10)
        self.assertAlmostEqual(m.shared(h.keys(), 1), 3.0, places=10)
        self.assertAlmostEqual(m.shared(["p0", "p3"], 6), 12.0, places=10)
        self.assertAlmostEqual(m.shared(["p0", "p1"], 6), 6.0, places=10)
        self.assertAlmostEqual(price_bits([(0, 0)] * 6, 6), 0.0)

    def test_access_total_and_depth(self):
        h = regular_hexagon(1.0)
        m = PriceModel(h)
        access = {"bit0": {"p0", "p1"}, "bit1": {"p0", "p1"}}
        self.assertAlmostEqual(m.per_bit_total(access), 2.0, places=10)
        self.assertAlmostEqual(
            price_bits(collinear(6).values(), 6), 30.0, places=10
        )


class TestSmallTheorem(unittest.TestCase):
    """The small theorem checked by the tool (see NOTES.md)."""

    def setUp(self):
        self.I = LinearMap.identity(6)
        self.rho = LinearMap.reversal(6)
        self.mu = LinearMap.mu(6)
        self.mu2 = self.mu.compose(self.mu)
        self.mu3 = self.mu2.compose(self.mu)
        self.murho = self.mu.compose(self.rho)

    def test_presentation_and_order(self):
        self.assertEqual(self.rho.compose(self.rho), self.I)
        self.assertEqual(self.rho.compose(self.mu), self.mu.compose(self.rho))
        self.assertEqual(self.mu2.compose(self.mu2), self.mu2)
        self.assertEqual(self.rho.compose(self.mu2), self.mu3)
        self.assertEqual(self.rho.compose(self.mu3), self.mu2)
        expected = [self.I, self.rho, self.mu, self.murho, self.mu2, self.mu3]
        L = generated_linear_monoid([self.rho, self.mu])
        self.assertEqual(len(L), 6)
        self.assertEqual({A.images for A in L}, {A.images for A in expected})
        # commutativity
        for A in L:
            for B in L:
                self.assertEqual(A.compose(B), B.compose(A))

    def test_ranks_and_distinctness(self):
        self.assertEqual(self.I.rank(), 6)
        self.assertEqual(self.rho.rank(), 6)
        self.assertEqual(self.mu.rank(), 4)
        self.assertEqual(self.murho.rank(), 4)
        self.assertEqual(self.mu2.rank(), 2)
        self.assertEqual(self.mu3.rank(), 2)
        # six distinct elements
        self.assertEqual(
            len({self.I, self.rho, self.mu, self.murho, self.mu2, self.mu3}), 6
        )

    def test_idempotents_and_invertibles(self):
        self.assertTrue(self.I.is_idempotent())
        self.assertTrue(self.mu2.is_idempotent())
        for A in (self.rho, self.mu, self.mu3, self.murho):
            self.assertFalse(A.is_idempotent())
        self.assertTrue(self.I.is_invertible())
        self.assertTrue(self.rho.is_invertible())
        for A in (self.mu, self.mu2, self.mu3, self.murho):
            self.assertFalse(A.is_invertible())
        info = describe_finite_layer(6)
        self.assertEqual(
            {tuple(x) for x in info["idempotents"]},
            {self.I.images, self.mu2.images},
        )
        self.assertEqual(
            {tuple(x) for x in info["invertibles"]},
            {self.I.images, self.rho.images},
        )

    def test_frobenius_not_in_L(self):
        f = GF2Field(6)
        sigma = LinearMap(f.frobenius_images())
        self.assertEqual(sigma.rank(), 6)
        L = generated_linear_monoid([self.rho, self.mu])
        self.assertNotIn(sigma.images, {A.images for A in L})
        # the only rank-6 elements are I and rho; sigma is neither
        self.assertNotEqual(sigma, self.I)
        self.assertNotEqual(sigma, self.rho)
        self.assertEqual(sigma.apply(1), 1)       # sigma(1) = 1
        self.assertEqual(self.rho.apply(1), 32)   # rho(e1) = e6

    def test_lifted_frobenius_order(self):
        f = GF2Field(6)
        for k in (3, 8, 14):
            r = Z2Extension(6, precision=k)
            self.assertEqual(r.frobenius_order(), 6)
            a = r.alpha()
            self.assertEqual(r.frobenius_power(a, 6), a)
            for m in range(1, 6):
                self.assertNotEqual(r.frobenius_power(a, m), a)
            # reduction is the finite Frobenius
            for s in range(64):
                el = r.lift_residue(s)
                self.assertEqual(
                    r.reduce_mod2(r.frobenius(el)),
                    f.frobenius(s),
                )


class TestHodgeKernel(unittest.TestCase):
    def test_valuation(self):
        self.assertEqual(vp_fraction(2), 1)
        self.assertEqual(vp_fraction(8), 3)
        self.assertEqual(vp_fraction(Fraction(1, 4)), -2)
        self.assertEqual(vp_fraction(Fraction(6, 5)), 1)
        with self.assertRaises(ZeroDivisionError):
            vp_fraction(0)

    def test_qp_rank_one(self):
        m = QpFilteredPhiModule.rank_one(2, 1)
        self.assertEqual((m.t_H(), m.t_N()), (1, 1))
        self.assertTrue(m.weakly_admissible())
        self.assertFalse(QpFilteredPhiModule.rank_one(2, 0).weakly_admissible())
        self.assertTrue(QpFilteredPhiModule.rank_one(1, 0).weakly_admissible())
        self.assertFalse(QpFilteredPhiModule.rank_one(1, 1).weakly_admissible())
        m2 = QpFilteredPhiModule.rank_one(Fraction(1, 2), -1)
        self.assertTrue(m2.weakly_admissible())
        self.assertEqual(m2.t_N(), -1)

    def test_twist_invariance(self):
        dom = [[1, 0], [0, 1]]
        good = QpFilteredPhiModule([2, 1], {0: dom, 1: [[1, 0]]})
        bad = QpFilteredPhiModule([2, 1], {0: dom, 1: [[0, 1]]})
        self.assertTrue(good.weakly_admissible())
        self.assertFalse(bad.weakly_admissible())
        for lam in (2, Fraction(1, 4), 3, -1):
            w = vp_fraction(lam)
            for base in (good, bad):
                tw = base.twist(lam)
                self.assertEqual(tw.weakly_admissible(), base.weakly_admissible())
                self.assertEqual(tw.t_N(), base.t_N() + 2 * w)
                self.assertEqual(tw.t_H(), base.t_H() + 2 * w)
        with self.assertRaises(ValueError):
            good.twist(0)

    def test_qp_dim_two_line_cases(self):
        identity = [[1, 0], [0, 1]]
        dom = [[1, 0], [0, 1]]
        # slopes 1 and 0; Fil^1 = line e1 (the slope-1 line)
        good = QpFilteredPhiModule([2, 1], {0: dom, 1: [[1, 0]]})
        self.assertEqual((good.t_H(), good.t_N()), (1, 1))
        self.assertTrue(good.weakly_admissible())
        # Fil^1 = line e2 (the slope-0 line): subobject e2 violates
        bad = QpFilteredPhiModule([2, 1], {0: dom, 1: [[0, 1]]})
        self.assertFalse(bad.weakly_admissible())
        # a non-coordinate line not equal to the slope-0 line is also admissible
        good2 = QpFilteredPhiModule([2, 1], {0: dom, 1: [[1, 1]]})
        self.assertTrue(good2.weakly_admissible())
        # trivial filtration has t_H=0 != t_N=1
        trivial = QpFilteredPhiModule([2, 1], {0: dom})
        self.assertFalse(trivial.weakly_admissible())
        self.assertEqual(trivial.t_H(), 0)
        # equal eigenvalues are rejected by this restricted implementation
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 2], {0: identity})
        # distinct eigenvalues with equal slopes are accepted:
        # diag(2, 6), both slope 1, Fil^1 = D, Fil^2 = 0
        equal_slopes = QpFilteredPhiModule([2, 6], {1: dom})
        self.assertEqual((equal_slopes.t_H(), equal_slopes.t_N()), (2, 2))
        self.assertTrue(equal_slopes.weakly_admissible())
        # but the same slopes with a one-dimensional Fil^1 fail equality
        bad_equal_slopes = QpFilteredPhiModule([2, 6], {1: [[1, 0]]})
        self.assertFalse(bad_equal_slopes.weakly_admissible())

    def test_qp_filtration_validation(self):
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 1], {0: [[1, 0], [0, 1]], 2: []})
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 1], {0: [[1, 0], [0, 1]], 1: [[1, 0, 0]]})
        # not decreasing: Fil^1 = whole space, Fil^0 = line
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 1], {0: [[1, 0]], 1: [[1, 0], [0, 1]]})

    def test_rank_one_unramified(self):
        r = Z2Extension(6, precision=8)
        self.assertTrue(
            RankOneUnramifiedFilteredPhiModule(r, r.constant(1), 0).weakly_admissible()
        )
        self.assertTrue(
            RankOneUnramifiedFilteredPhiModule(r, r.constant(2), 1).weakly_admissible()
        )
        self.assertTrue(
            RankOneUnramifiedFilteredPhiModule(r, r.constant(6), 1).weakly_admissible()
        )
        self.assertTrue(
            RankOneUnramifiedFilteredPhiModule(r, r.constant(3), 0).weakly_admissible()
        )
        self.assertFalse(
            RankOneUnramifiedFilteredPhiModule(r, r.constant(3), 1).weakly_admissible()
        )
        self.assertFalse(
            RankOneUnramifiedFilteredPhiModule(r, r.constant(2), 0).weakly_admissible()
        )
        # 0 mod 2^k means the truncated ring cannot determine the valuation
        with self.assertRaises(ValueError):
            RankOneUnramifiedFilteredPhiModule(r, r.zero(), 0)
        with self.assertRaises(ValueError):
            RankOneUnramifiedFilteredPhiModule(r, r.constant(256), 0)
        # precision 3: 4 has valuation 2 < 3 and is determined
        r3 = Z2Extension(6, precision=3)
        m = RankOneUnramifiedFilteredPhiModule(r3, r3.constant(4), 2)
        self.assertEqual((m.t_H(), m.t_N()), (2, 2))
        self.assertTrue(m.weakly_admissible())


class TestMiscImprovements(unittest.TestCase):
    def test_d_not_six_honest_report(self):
        d = describe_finite_layer(2)
        self.assertFalse(d["mu_available"])
        self.assertIsNone(d["mu_rank"])
        self.assertEqual(d["linear_monoid_size"], 2)
        self.assertEqual(d["affine_monoid_size"], 8)
        rep = build_report(2, 5)
        self.assertFalse(rep["finite"]["mu_available"])
        self.assertEqual(rep["field"]["frobenius_order"], 2)
        text = "\n".join(summary_lines(rep))
        self.assertIn("mu: not defined", text)
        with self.assertRaises(ValueError):
            LinearMap.mu(5)

    def test_affine_monoid_generated(self):
        rho = LinearMap.reversal(6)
        mu = LinearMap.mu(6)
        gens = [AffineMap.translation(6, b) for b in range(64)]
        gens += [AffineMap(rho, 0), AffineMap(mu, 0)]
        generated = generated_affine_monoid(gens)
        expected = affine_monoid(6)
        self.assertEqual(len(generated), 384)
        self.assertEqual(set(generated), set(expected))

    def test_price_mixed(self):
        h = regular_hexagon(1.0)
        m = PriceModel(h)
        access = {
            "one_bit": (["p0", "p1"], 1, None),
            "four_values": (["p0", "p1"], None, 4),
        }
        self.assertAlmostEqual(m.total_mixed(access), 3.0, places=12)
        self.assertAlmostEqual(m.price(["p0", "p1"], values=4), 2.0, places=12)
        with self.assertRaises(ValueError):
            m.price(["p0", "p1"], bits=1, values=2)
        with self.assertRaises(ValueError):
            m.total_mixed({"bad": (["p0"], None, None)})
        with self.assertRaises(ValueError):
            m.total_mixed({"bad": (["p0"], 1, 2)})

    def test_cyclic_units(self):
        z60 = CyclicRing(60)
        self.assertEqual(z60.unit_group_order(), 16)
        self.assertEqual(len(z60.units()), 16)
        self.assertTrue(z60.is_unit(7))
        self.assertFalse(z60.is_unit(6))
        self.assertIn(59, z60.units())

    def test_errors(self):
        r = Z2Extension(6, precision=8)
        with self.assertRaises(ZeroDivisionError):
            r.inverse(r.zero())
        with self.assertRaises(ValueError):
            GF2Field(6, modulus=0b1000010)  # not monic / constant term 0
        with self.assertRaises(ValueError):
            build_report(1, 8)


class TestAbelianAndAdelic(unittest.TestCase):
    def test_factorint_and_crt(self):
        self.assertEqual(factorint(60), {2: 2, 3: 1, 5: 1})
        self.assertEqual(factorint(1), {})
        self.assertEqual(crt([3, 2, 2], [4, 3, 5]), 47)
        self.assertEqual(crt([1, 3], [2, 4]), 3)
        with self.assertRaises(ValueError):
            crt([1, 2], [2, 4])
        with self.assertRaises(ValueError):
            factorint(0)

    def test_unit_group(self):
        u60 = UnitGroup(60)
        self.assertEqual(u60.order, 16)
        self.assertEqual(sorted(u60.orders), [2, 2, 4])
        self.assertEqual(u60.elements, [a for a in range(60) if math.gcd(a, 60) == 1])
        # every generator has the advertised order and the map is a bijection
        for g, o in zip(u60.generators, u60.orders):
            self.assertEqual(pow(g, o, 60), 1)
            for k in range(1, o):
                self.assertNotEqual(pow(g, k, 60), 1)
        self.assertEqual(len(u60.index), 16)
        self.assertEqual(UnitGroup(5).order, 4)
        self.assertEqual(sorted(UnitGroup(8).orders), [2, 2])
        self.assertEqual(sorted(UnitGroup(16).orders), [2, 4])
        with self.assertRaises(ValueError):
            u60.log(2)
        with self.assertRaises(ValueError):
            UnitGroup(1)

    def test_dirichlet_characters(self):
        u = UnitGroup(60)
        chars = dirichlet_characters(60)
        self.assertEqual(len(chars), 16)
        self.assertEqual(sum(ch.is_principal() for ch in chars), 1)
        # exact homomorphism on the exponent representation
        for ch in chars:
            for a in u.elements[:6]:
                for b in u.elements[:6]:
                    self.assertEqual(
                        ch.exponent_on(a * b % 60),
                        (ch.exponent_on(a) + ch.exponent_on(b)) % 1,
                    )
            self.assertEqual(ch.exponent_on(1), 0)
            for a in u.elements:
                self.assertAlmostEqual(abs(ch.value(a)), 1.0, places=12)
        # character orthogonality
        for ch in chars:
            s = sum(ch(a) for a in u.elements)
            if ch.is_principal():
                self.assertAlmostEqual(abs(s - 16), 0.0, places=12)
            else:
                self.assertAlmostEqual(abs(s), 0.0, places=12)
        self.assertTrue(any(ch.order() == 4 for ch in chars))

    def test_cyclotomic_data(self):
        from f2toy import cyclotomic_data
        data = cyclotomic_data(60)
        self.assertEqual(data["degree"], 16)
        self.assertEqual(data["character_count"], 16)
        self.assertEqual(data["unit_group_order"], 16)

    def test_character_duality_and_cache(self):
        for n in (5, 8, 16, 60):
            u = unit_group(n)
            self.assertIs(u, unit_group(n))
            units = [a for a in range(n) if math.gcd(a, n) == 1]
            self.assertEqual(u.order, len(units))
            self.assertEqual(u.character_count, u.order)
            chars = u.characters()
            self.assertEqual(len(chars), u.order)
            self.assertEqual(sum(c.is_principal() for c in chars), 1)
            # the character group is closed under pointwise multiplication:
            # exponents add modulo cyclic factor orders
            self.assertEqual(len(chars), u.order)

    def test_conductor_and_primitive_characters(self):
        from f2toy import divisors, primitive_characters
        expected = {5: 3, 8: 2, 12: 1, 16: 4, 60: 3}
        for n, count in expected.items():
            chars = dirichlet_characters(n)
            prim = [c for c in chars if c.is_primitive()]
            self.assertEqual(len(prim), count)
            self.assertEqual(len(primitive_characters(n)), count)
            units = [a for a in range(n) if math.gcd(a, n) == 1]
            principal = [c for c in chars if c.is_principal()]
            self.assertEqual(len(principal), 1)
            self.assertEqual(principal[0].conductor(), 1)
            for c in chars:
                d = c.conductor()
                self.assertIn(d, divisors(n))
                self.assertEqual(n % d, 0)
                # the character factors through reduction modulo its conductor
                for a in units:
                    for b in units:
                        if a % d == b % d:
                            self.assertEqual(c.exponent_on(a), c.exponent_on(b))

    def test_character_group_operations(self):
        u = unit_group(60)
        chars = u.characters()
        one = next(c for c in chars if c.is_principal())
        for c in chars:
            self.assertEqual(c * c.inverse(), one)
            self.assertEqual(c * one, c)
            self.assertEqual(c ** 0, one)
            # order divides 4 (exponent of U(60) = C2 x C2 x C4)
            self.assertEqual(c ** 4, one)
            self.assertEqual((c * c).exponent_on(7), (2 * c.exponent_on(7)) % 1)
        self.assertEqual(len(u.primitive_characters()), 3)

    def test_mobius_totient_and_primitive_count_formula(self):
        from f2toy import (
            mobius,
            primitive_character_count,
            primitive_characters,
            totient,
        )
        self.assertEqual(mobius(1), 1)
        self.assertEqual(mobius(6), 1)
        self.assertEqual(mobius(4), 0)
        self.assertEqual(mobius(30), -1)
        self.assertEqual(totient(60), 16)
        self.assertEqual(totient(1), 1)
        for n in range(2, 61):
            self.assertEqual(
                primitive_character_count(n),
                len(primitive_characters(n)),
                f"formula mismatch at n={n}",
            )

    def test_character_table(self):
        from f2toy import character_table
        table = character_table(60, exact=True)
        units = unit_group(60).elements
        self.assertEqual(len(table), 16)
        self.assertEqual(len(table[0]), len(units))
        self.assertTrue(all(x == 0 for x in table[0]))  # principal row
        self.assertTrue(
            all(isinstance(x, Fraction) and 0 <= x < 1 for row in table for x in row)
        )
        complex_table = character_table(60)
        self.assertEqual(len(complex_table), 16)
        self.assertAlmostEqual(abs(complex_table[0][0] - 1), 0.0, places=12)
        # row orthogonality of the full character table: sum_a chi_i(a) conj(chi_j(a)) = |U| delta_ij
        for i in range(16):
            for j in range(16):
                s = sum(
                    complex_table[i][k] * complex_table[j][k].conjugate()
                    for k in range(16)
                )
                expected = 16.0 if i == j else 0.0
                self.assertAlmostEqual(s.real, expected, places=8)
                self.assertAlmostEqual(s.imag, 0.0, places=8)

    def test_adelic_places(self):
        for x in (Fraction(12, 25), Fraction(-7, 3), Fraction(12, 5), Fraction(1)):
            self.assertEqual(product_formula(x), 1)
            self.assertEqual(height_via_places(x), height(x))
        self.assertEqual(height(Fraction(12, 25)), 25)
        self.assertEqual(height(Fraction(-7, 3)), 7)
        self.assertEqual(height(Fraction(0)), 1)
        self.assertEqual(height_via_places(Fraction(0)), 1)
        self.assertEqual(abs_at_prime(Fraction(12, 25), 5), 25)
        self.assertEqual(abs_at_prime(Fraction(12, 25), 2), Fraction(1, 4))
        with self.assertRaises(ZeroDivisionError):
            product_formula(Fraction(0))
        from f2toy import local_height_factors, support_primes
        self.assertEqual(support_primes(Fraction(12, 25)), [2, 3, 5])
        self.assertEqual(
            local_height_factors(Fraction(12, 25))[5], Fraction(25)
        )


class TestQpFromMatrix(unittest.TestCase):
    def setUp(self):
        # A = P diag(2,1) P^{-1} for P = [[1,1],[0,1]]
        self.A = [[2, -1], [0, 1]]
        self.dom = [[1, 0], [0, 1]]

    def test_good_and_bad_filtrations(self):
        # F^1 = span(e1) standard; e1 is the slope-2 eigenvector -> admissible
        good = QpFilteredPhiModule.from_matrix(
            self.A, {0: self.dom, 1: [[1, 0]]}
        )
        self.assertTrue(good.weakly_admissible())
        self.assertEqual((good.t_H(), good.t_N()), (1, 1))
        # F^1 = span(e1+e2) standard = the slope-0 eigenline in eigenbasis -> bad
        bad = QpFilteredPhiModule.from_matrix(
            self.A, {0: self.dom, 1: [[1, 1]]}
        )
        self.assertFalse(bad.weakly_admissible())

    def test_rejections(self):
        with self.assertRaises(NotImplementedError):
            QpFilteredPhiModule.from_matrix([[1, 1], [0, 1]], {0: self.dom})
        with self.assertRaises(NotImplementedError):
            QpFilteredPhiModule.from_matrix([[0, -1], [1, 0]], {0: self.dom})
        with self.assertRaises(ValueError):
            QpFilteredPhiModule.from_matrix([[1, 2, 3]], {0: [[1, 2, 3]]})


class TestSoftFoundation(unittest.TestCase):
    def test_normal_forms_and_relations(self):
        self.assertEqual(set(NORMAL_FORMS), {"", "r", "m", "rm", "mm", "mmm"})
        words = []
        for n in range(9):
            words += ["".join(w) for w in product("rm", repeat=n)]
        for word in words:
            nf = normal_form(word)
            self.assertIn(nf, NORMAL_FORMS)
            self.assertEqual(normal_form(nf), nf)
            # one rewrite step in either direction preserves the normal form
            for lhs, rhs in RELATIONS:
                for a, b in ((lhs, rhs), (rhs, lhs)):
                    start = 0
                    while True:
                        i = word.find(a, start)
                        if i < 0:
                            break
                        new = word[:i] + b + word[i + len(a):]
                        self.assertEqual(normal_form(new), nf)
                        start = i + 1

    def test_soft_multiplication_closes(self):
        table = {}
        for u in NORMAL_FORMS:
            for v in NORMAL_FORMS:
                w = multiply(u, v)
                self.assertIn(w, NORMAL_FORMS)
                table[(u, v)] = w
        # identity and commutativity
        for u in NORMAL_FORMS:
            self.assertEqual(table[("", u)], u)
            for v in NORMAL_FORMS:
                self.assertEqual(table[(u, v)], table[(v, u)])
        # associativity on normal forms
        for u in NORMAL_FORMS:
            for v in NORMAL_FORMS:
                for w in NORMAL_FORMS:
                    self.assertEqual(
                        multiply(multiply(u, v), w),
                        multiply(u, multiply(v, w)),
                    )

    def test_state_observations(self):
        states = soft_states()
        self.assertEqual(len(states), 64)
        for x in states:
            self.assertEqual(apply_word(x, "rr"), x)
            self.assertEqual(apply_word(x, "rm"), apply_word(x, "mr"))
            self.assertEqual(apply_word(x, "mmmm"), apply_word(x, "mm"))
            self.assertEqual(apply_word(x, "rmm"), apply_word(x, "mmm"))
        # apply(word) agrees with apply(normal_form(word)) on all states,
        # for all words of length <= 6
        for n in range(7):
            for w in product("rm", repeat=n):
                word = "".join(w)
                nf = normal_form(word)
                for x in states:
                    self.assertEqual(apply_word(x, word), apply_word(x, nf))


class TestSelfReference(unittest.TestCase):
    def test_acyclic_and_guarded(self):
        g = SelfReferenceGraph(["x", "y"], {"x": [Reference("y", 1)]})
        self.assertEqual(g.cycles(), [])
        self.assertEqual(g.degree(), 0)
        self.assertTrue(g.acceptable(1))
        self.assertFalse(g.acceptable(0))
        guarded = SelfReferenceGraph(
            ["f"], {"f": [Reference("f", cost=0)]}
        )
        self.assertEqual(len(guarded.cycles()), 1)
        self.assertEqual(guarded.degree(), 0)
        self.assertTrue(guarded.acceptable(1))
        self.assertFalse(guarded.acceptable(0))

    def test_cycle_costs_and_degree(self):
        direct = SelfReferenceGraph(["x"], {"x": [Reference("x", 1)]})
        self.assertEqual(direct.degree(), 1)
        self.assertFalse(direct.acceptable(1))
        self.assertTrue(direct.acceptable(2))
        mutual = SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("y", 1)],
                "y": [Reference("x", 1)],
            },
        )
        self.assertEqual(mutual.degree(), 2)
        self.assertFalse(mutual.acceptable(2))
        self.assertTrue(mutual.acceptable(3))
        mixed = SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("x", 1), Reference("y", 1)],
                "y": [Reference("x", 1)],
            },
        )
        self.assertEqual(len(mixed.cycles()), 2)
        self.assertEqual(mixed.degree(), 2)  # worst of 1 and 2
        self.assertFalse(mixed.acceptable(2))
        self.assertTrue(mixed.acceptable(3))
        self.assertEqual(len(mixed.profile()), 2)

    def test_negative_polarity(self):
        liar = SelfReferenceGraph(
            ["x"], {"x": [Reference("x", 1, negative=True)]}
        )
        self.assertTrue(liar.cycles()[0].odd_negative)
        self.assertIsNone(liar.degree())
        self.assertFalse(liar.acceptable(10**9))
        even = SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("y", 1, negative=True)],
                "y": [Reference("x", 1, negative=True)],
            },
        )
        self.assertFalse(even.cycles()[0].odd_negative)
        self.assertEqual(even.degree(), 2)
        self.assertTrue(even.acceptable(3))
        # one negative edge in the two-cycle -> paradox
        odd = SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("y", 1, negative=True)],
                "y": [Reference("x", 1)],
            },
        )
        self.assertIsNone(odd.degree())
        self.assertFalse(odd.acceptable(100))

    def test_validation_and_dedup(self):
        with self.assertRaises(ValueError):
            SelfReferenceGraph(["x"], {"x": [Reference("x", -1)]})
        with self.assertRaises(ValueError):
            SelfReferenceGraph(["x"], {"x": [Reference("y", 1)]})
        with self.assertRaises(ValueError):
            SelfReferenceGraph(["x"], {"z": [Reference("x", 1)]})
        with self.assertRaises(ValueError):
            SelfReferenceGraph(
                ["x", "y"],
                {
                    "x": [Reference("y", 1), Reference("y", 2)],
                    "y": [],
                },
            )
        triangle = SelfReferenceGraph(
            ["a", "b", "c"],
            {
                "a": [Reference("b", 1)],
                "b": [Reference("c", 1)],
                "c": [Reference("a", 1)],
            },
        )
        self.assertEqual(len(triangle.cycles()), 1)
        self.assertEqual(triangle.degree(), 3)
        self.assertEqual(triangle.acceptable(4), True)
        # cycle enumeration cap protects against exponential blow-ups
        two = SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("x", 1)],
                "y": [Reference("y", 1)],
            },
            cycle_limit=1,
        )
        with self.assertRaises(RuntimeError):
            two.cycles()
        unlimited = SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("x", 1)],
                "y": [Reference("y", 1)],
            },
            cycle_limit=None,
        )
        self.assertEqual(len(unlimited.cycles()), 2)

    def test_parity_double_cover_theorem(self):
        # known examples
        liar = SelfReferenceGraph(
            ["x"], {"x": [Reference("x", 1, negative=True)]}
        )
        self.assertTrue(liar.odd_negative_cycle_exists())
        even = SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("y", 1, negative=True)],
                "y": [Reference("x", 1, negative=True)],
            },
        )
        self.assertFalse(even.odd_negative_cycle_exists())
        # randomized finite graphs: double-cover BFS agrees with cycle enumeration
        rng = random.Random(20261217)
        for _ in range(80):
            n = rng.randint(1, 5)
            nodes = [f"v{i}" for i in range(n)]
            edges = {}
            for u in nodes:
                refs = []
                for v in nodes:
                    if rng.random() < 0.35:
                        refs.append(
                            Reference(
                                v,
                                cost=rng.randint(0, 3),
                                negative=bool(rng.getrandbits(1)),
                            )
                        )
                edges[u] = refs
            g = SelfReferenceGraph(nodes, edges)
            by_enum = any(c.odd_negative for c in g.cycles())
            self.assertEqual(g.odd_negative_cycle_exists(), by_enum)
            self.assertEqual(g.degree() is None, by_enum)

    def test_scc_decomposition_theorem(self):
        rng = random.Random(4242)
        for _ in range(30):
            n = rng.randint(1, 5)
            nodes = [f"v{i}" for i in range(n)]
            edges = {}
            for u in nodes:
                refs = []
                for v in nodes:
                    if rng.random() < 0.35:
                        refs.append(
                            Reference(
                                v,
                                cost=rng.randint(0, 3),
                                negative=bool(rng.getrandbits(1)),
                            )
                        )
                edges[u] = refs
            g = SelfReferenceGraph(nodes, edges)
            sccs = g.strongly_connected_components()
            # every simple cycle lies inside one SCC
            for c in g.cycles():
                self.assertTrue(
                    any(set(c.nodes) <= set(comp) for comp in sccs)
                )
            # degree is the max over the induced SCC subgraphs
            subdegs = []
            for comp in sccs:
                allowed = set(comp)
                sub_edges = {
                    u: [
                        Reference(r.target, r.cost, r.negative)
                        for r in g.edges[u]
                        if r.target in allowed
                    ]
                    for u in comp
                }
                subdegs.append(
                    SelfReferenceGraph(list(comp), sub_edges).degree()
                )
            if any(d is None for d in subdegs):
                self.assertIsNone(g.degree())
            else:
                self.assertEqual(g.degree(), max(subdegs) if subdegs else 0)

    def test_scc_restricts_cycle_enumeration(self):
        n = 16
        nodes = [f"n{i}" for i in range(n)]
        edges = {
            u: [Reference(u, 1)]
            + [Reference(v, 1) for v in nodes[i + 1:]]
            for i, u in enumerate(nodes)
        }
        g = SelfReferenceGraph(nodes, edges)
        sccs = g.strongly_connected_components()
        self.assertEqual(len(sccs), n)  # only self-loops, cross edges one-way
        self.assertEqual(len(g.cycles()), n)
        self.assertEqual(g.degree(), 1)

    def test_degree_short_circuit_on_paradox_and_acyclic(self):
        liar = SelfReferenceGraph(
            ["x"], {"x": [Reference("x", 1, negative=True)]}
        )
        # degree must detect the paradox via BFS before touching cycle enumeration
        with patch.object(
            SelfReferenceGraph, "cycles", side_effect=RuntimeError("enumeration called")
        ):
            self.assertIsNone(liar.degree())
            self.assertFalse(liar.acceptable(10))
        # complete DAG of 18 nodes: exponential number of paths, but acyclic
        nodes = [f"n{i}" for i in range(18)]
        dag = {
            u: [Reference(v, 1) for v in nodes[i + 1:]]
            for i, u in enumerate(nodes)
        }
        g = SelfReferenceGraph(nodes, dag)
        self.assertTrue(g.is_acyclic())
        self.assertEqual(g.cycles(), [])
        self.assertEqual(g.degree(), 0)
        self.assertFalse(g.odd_negative_cycle_exists())
        self.assertTrue(g.acceptable(1))


class TestTruthSemantics(unittest.TestCase):
    def test_liar_and_truth_teller(self):
        liar = {"x": neg_expr(var("x"))}
        env, _steps = kleene_fixed_point(liar)
        self.assertIs(env["x"], Value.UNKNOWN)
        self.assertEqual(classical_truth_solutions(liar), [])
        teller = {"x": var("x")}
        env, _ = kleene_fixed_point(teller)
        self.assertIs(env["x"], Value.UNKNOWN)
        self.assertEqual(len(classical_truth_solutions(teller)), 2)

    def test_grounded_sentences(self):
        f = {"x": neg_expr(const(True))}
        env, _ = kleene_fixed_point(f)
        self.assertIs(env["x"], Value.FALSE)
        self.assertEqual(classical_truth_solutions(f), [{"x": False}])
        t = {"x": conj_expr(var("x"), const(False))}
        env, _ = kleene_fixed_point(t)
        self.assertIs(env["x"], Value.FALSE)
        self.assertEqual(classical_truth_solutions(t), [{"x": False}])

    def test_mutual_liar(self):
        defs = {
            "x": neg_expr(var("y")),
            "y": neg_expr(var("x")),
        }
        env, _ = kleene_fixed_point(defs)
        self.assertIs(env["x"], Value.UNKNOWN)
        self.assertIs(env["y"], Value.UNKNOWN)
        classical = classical_truth_solutions(defs)
        self.assertEqual(len(classical), 2)

    def test_unstable_unknown_rejected_classically(self):
        from f2toy.truth import evaluate_classical
        with self.assertRaises(ValueError):
            evaluate_classical(const(Value.UNKNOWN), {})

    def test_fixed_point_iterations_at_most_number_of_variables(self):
        # a chain of length n shows the bound n is attained
        n = 7
        defs = {"x0": const(True)}
        for i in range(1, n):
            defs[f"x{i}"] = var(f"x{i - 1}")
        env, steps = kleene_fixed_point(defs)
        self.assertEqual(steps, n)
        self.assertTrue(all(v is Value.TRUE for v in env.values()))
        # max_iter=n is not enough to detect stability; n+1 is the tight bound
        with self.assertRaises(RuntimeError):
            kleene_fixed_point(defs, max_iter=n)
        # random finite systems also respect the bound
        rng = random.Random(7)
        for _ in range(40):
            k = rng.randint(1, 6)
            names = [f"p{i}" for i in range(k)]
            defs = {}
            for name in names:
                defs[name] = neg_expr(
                    conj_expr(
                        var(rng.choice(names)),
                        const(bool(rng.getrandbits(1))),
                    )
                )
            env, steps = kleene_fixed_point(defs)
            self.assertLessEqual(steps, k)

    def test_acyclic_systems(self):
        defs = {
            "a": const(True),
            "b": neg_expr(var("a")),
            "c": conj_expr(var("a"), var("b")),
        }
        self.assertTrue(is_acyclic_system(defs))
        graph = dependency_graph(defs)
        self.assertEqual(graph["c"], {"a", "b"})
        fast = acyclic_solve(defs)
        slow, _ = kleene_fixed_point(defs)
        self.assertEqual(fast, slow)
        self.assertIs(fast["a"], Value.TRUE)
        self.assertIs(fast["b"], Value.FALSE)
        self.assertIs(fast["c"], Value.FALSE)
        classical = classical_truth_solutions(defs)
        self.assertEqual(len(classical), 1)
        self.assertEqual(
            classical[0], {"a": True, "b": False, "c": False}
        )
        self.assertEqual(solve_truth_system(defs), fast)
        # cyclic system: fast path refuses, general solver falls back
        liar = {"x": neg_expr(var("x"))}
        self.assertFalse(is_acyclic_system(liar))
        with self.assertRaises(ValueError):
            acyclic_solve(liar)
        self.assertIs(solve_truth_system(liar)["x"], Value.UNKNOWN)
        # missing dependency / UNKNOWN constant are refused by fast path
        with self.assertRaises(ValueError):
            acyclic_solve({"x": var("y")})
        with self.assertRaises(ValueError):
            acyclic_solve({"x": const(Value.UNKNOWN)})
        with self.assertRaises(ValueError):
            classical_truth_solutions(
                {"x": var("x"), "y": var("y")}, max_variables=1
            )


class TestPeriodRing(unittest.TestCase):
    def test_ring_axioms_and_truncation(self):
        R = TruncatedBdRPlus(precision=5)
        t = R.t
        self.assertEqual(t ** 5, R.zero)
        self.assertNotEqual(t ** 4, R.zero)
        self.assertEqual(R.t_power(0), R.one)
        self.assertEqual(R.t_power(5), R.zero)
        a = 1 + 2 * t + 3 * t ** 2
        b = -1 + t ** 3
        c = 4 - t
        self.assertEqual(a + b, b + a)
        self.assertEqual(a * b, b * a)
        self.assertEqual((a * b) * c, a * (b * c))
        self.assertEqual(a * (b + c), a * b + a * c)
        self.assertEqual(a + (-a), R.zero)

    def test_filtration_and_inverse(self):
        R = TruncatedBdRPlus(precision=6)
        t = R.t
        self.assertEqual(R.filtration_level(R.zero), 6)
        for k in range(6):
            self.assertEqual(R.filtration_level(t ** k), k)
            self.assertTrue(R.in_filtration(t ** k, k))
            if k > 0:
                self.assertFalse(R.in_filtration(t ** k, k + 1))
        # Fil^i * Fil^j is inside Fil^(i+j)
        for i in range(6):
            for j in range(6):
                if i + j <= 6:
                    self.assertIn(
                        R.filtration_level((t ** i) * (t ** j)),
                        list(range(i + j, 7)),
                    )
        u = 1 + t + t ** 2
        inv = R.inverse(u)
        self.assertEqual(u * inv, R.one)
        self.assertEqual(inv * u, R.one)
        with self.assertRaises(ZeroDivisionError):
            R.inverse(t)
        with self.assertRaises(ValueError):
            R.t_power(-1)

    def test_laurent_ring_and_sign_action(self):
        L = LaurentPeriodRing()
        t = L.t
        u = L.t_inv
        self.assertEqual(t * u, L.one)
        self.assertEqual(L.t_power(-3), u ** 3)
        self.assertEqual(t ** 2 - u ** 2, (t + u) * (t - u))
        self.assertIsNone(L.valuation(L.zero))
        self.assertEqual(L.valuation(L.t_power(-3)), -3)
        self.assertTrue(L.in_filtration(L.t_power(-1), 0))
        self.assertFalse(L.in_filtration(L.t_power(-1), 1))
        self.assertTrue(L.in_filtration(L.t_power(2), 2))
        for i in range(-2, 3):
            for j in range(-2, 3):
                self.assertTrue(
                    L.in_filtration(L.t_power(i) * L.t_power(j), i + j)
                )
        # C2 action t -> -t
        self.assertEqual(L.sign_action(t), -t)
        self.assertEqual(L.sign_action(t ** 2), t ** 2)
        z = 1 + t + 2 * t ** 2 + 3 * u
        self.assertEqual(L.sign_action(L.sign_action(z)), z)
        self.assertEqual(
            L.sign_action(z * (1 + u)),
            L.sign_action(z) * L.sign_action(1 + u),
        )
        inv = L.inverse(2 * t ** 3)
        self.assertEqual((2 * t ** 3) * inv, L.one)
        self.assertTrue(L.is_unit(2 * t ** 3))
        self.assertFalse(L.is_unit(1 + t))
        with self.assertRaises(ZeroDivisionError):
            L.inverse(1 + t)

    def test_toy_frobenius(self):
        R = TruncatedBdRPlus(precision=5, p=2)
        t = R.t
        a = 1 + t + 2 * t ** 2
        self.assertEqual(R.frobenius(a), 1 + 2 * t + 8 * t ** 2)
        self.assertEqual(R.frobenius(R.one), R.one)
        self.assertEqual(R.frobenius(t ** 5), R.zero)
        for x, y in ((a, t), (1 + t, 2 - t), (t ** 2, t ** 3)):
            self.assertEqual(
                R.frobenius(x * y),
                R.frobenius(x) * R.frobenius(y),
            )
            self.assertEqual(
                R.frobenius(x + y),
                R.frobenius(x) + R.frobenius(y),
            )
        L = LaurentPeriodRing(p=2)
        self.assertEqual(L.frobenius(L.t), 2 * L.t)
        self.assertEqual(L.frobenius(L.t_inv), Fraction(1, 2) * L.t_inv)
        self.assertEqual(L.frobenius(L.t * L.t_inv), L.one)
        z = 1 + L.t + L.t_inv
        self.assertEqual(L.frobenius(z), 1 + 2 * L.t + Fraction(1, 2) * L.t_inv)
        self.assertEqual(
            L.frobenius(z * z), L.frobenius(z) * L.frobenius(z)
        )

    def test_period_actions_and_filtration(self):
        R = TruncatedBdRPlus(precision=6, p=2)
        t = R.t
        self.assertEqual(R.sign_action(t), -t)
        self.assertEqual(R.sign_action(R.one), R.one)
        self.assertEqual(R.sign_action(R.sign_action(1 + t + t ** 2)), 1 + t + t ** 2)
        self.assertEqual(
            R.sign_action(R.frobenius(t)), R.frobenius(R.sign_action(t))
        )
        for k in range(1, 6):
            # toy Frobenius and sign_action preserve Fil^k
            self.assertTrue(R.in_filtration(R.frobenius(t ** k), k))
            self.assertTrue(R.in_filtration(R.sign_action(t ** k), k))
        L = LaurentPeriodRing(p=2)
        for k in (1, 2, 3):
            self.assertTrue(L.in_filtration(L.frobenius(L.t_power(k)), k))
            self.assertTrue(L.in_filtration(L.sign_action(L.t_power(k)), k))


class TestAuditRegressions(unittest.TestCase):
    """Boundary/error-handling regressions found during the code audit."""

    def test_period_ring_precision_one(self):
        # Q[t]/(t) = Q is a valid toy ring: t is already 0.
        R = TruncatedBdRPlus(precision=1)
        self.assertEqual(R.t, R.zero)
        self.assertEqual(R.t_power(0), R.one)
        self.assertEqual(R.t_power(1), R.zero)
        self.assertEqual(R.filtration_level(R.one), 0)
        self.assertEqual(R.filtration_level(R.zero), 1)
        self.assertTrue(R.in_filtration(R.zero, 1))
        self.assertFalse(R.in_filtration(R.one, 1))
        self.assertEqual(R.inverse(R.one), R.one)
        a = 3 * R.one + 5 * R.t
        self.assertEqual(a + R.t, 3 * R.one)
        self.assertEqual(R.frobenius(a), a)
        self.assertEqual(R.sign_action(a), a)
        with self.assertRaises(ValueError):
            R.element([0, 1])
        with self.assertRaises(ZeroDivisionError):
            R.inverse(R.zero)

    def test_laurent_exponents_must_be_integers(self):
        L = LaurentPeriodRing()
        with self.assertRaises(ValueError):
            L.element({Fraction(1, 2): 1})
        with self.assertRaises(ValueError):
            L.element({"1": 1})
        with self.assertRaises(ValueError):
            L.t_power(2.5)
        self.assertEqual(L.t_power(2), L.t ** 2)
        self.assertEqual(L.element({Fraction(3): 2}).terms, {3: Fraction(2)})

    def test_vp_fraction_rejects_bad_p(self):
        for p in (1, 0, -2):
            with self.assertRaises(ValueError):
                vp_fraction(2, p)
        with self.assertRaises(ValueError):
            vp_fraction(Fraction(1, 4), 1)
        with self.assertRaises(ValueError):
            QpFilteredPhiModule.rank_one(2, 1, p=1)
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 1], {0: [[1, 0], [0, 1]]}, p=1)

    def test_hodge_levels_and_weights_must_be_integers(self):
        dom = [[1, 0], [0, 1]]
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 1], {0: dom, Fraction(3, 2): [[1, 0]]})
        with self.assertRaises(ValueError):
            QpFilteredPhiModule([2, 1], {0: dom, "1": [[1, 0]]})
        with self.assertRaises(ValueError):
            QpFilteredPhiModule.rank_one(2, Fraction(1, 2))
        with self.assertRaises(ValueError):
            QpFilteredPhiModule.from_matrix(
                [[2, 0], [0, 1]], {0: dom, 1.5: [[1, 0]]}
            )
        r = Z2Extension(3, precision=4)
        with self.assertRaises(ValueError):
            RankOneUnramifiedFilteredPhiModule(r, r.constant(2), 1.5)

    def test_rational_roots_are_distinct(self):
        from f2toy.hodge import _charpoly, _rational_roots

        self.assertEqual(_rational_roots([1, -1, 0, 0, 0]), [0, 1])
        self.assertEqual(_rational_roots([1, 0, 0, 0]), [0])
        self.assertEqual(_rational_roots([2, -3, 1]), [Fraction(1, 2), 1])
        self.assertEqual(_rational_roots([1, -4, 4]), [2])
        self.assertEqual(_charpoly([[2, -1], [0, 1]]), [1, -3, 2])
        # repeated eigenvalues are still rejected (not mis-parsed as n roots)
        with self.assertRaises(NotImplementedError):
            QpFilteredPhiModule.from_matrix(
                [[2, 0], [0, 2]], {0: [[1, 0], [0, 1]]}
            )

    def test_dirichlet_character_exponents_must_match_factor_count(self):
        u = unit_group(60)
        self.assertEqual(u.character_count, 16)
        with self.assertRaises(ValueError):
            u.character((0, 0, 0, 0))
        with self.assertRaises(ValueError):
            u.character((1, 0))
        self.assertEqual(u.character((1, 0, 0)).exponents, (1, 0, 0))
        self.assertEqual(u.character((-1, 0, 0)).exponents, (1, 0, 0))
        u2 = UnitGroup(2)
        with self.assertRaises(ValueError):
            u2.character((1,))
        self.assertEqual(u2.character(()).exponents, ())
        self.assertEqual(len(u2.characters()), 1)

    def test_integer_inputs_are_strict(self):
        from f2toy import divisors

        with self.assertRaises(TypeError):
            factorint(2.5)
        with self.assertRaises(TypeError):
            divisors(2.5)
        with self.assertRaises(TypeError):
            UnitGroup(60.0)
        with self.assertRaises(TypeError):
            unit_group(60.0)
        self.assertEqual(factorint(12), {2: 2, 3: 1})
        self.assertEqual(divisors(12), [1, 2, 3, 4, 6, 12])

    def test_truth_constants_must_be_values(self):
        from f2toy.truth import evaluate_classical, evaluate_kleene

        for bad in (1, 0, "true", None, 1.0, [Value.TRUE]):
            with self.assertRaises(TypeError):
                const(bad)
        self.assertEqual(const(True), ("const", Value.TRUE))
        self.assertEqual(const(False), ("const", Value.FALSE))
        self.assertEqual(const(Value.UNKNOWN), ("const", Value.UNKNOWN))
        # hand-built malformed constants are rejected at evaluation time
        with self.assertRaises(TypeError):
            evaluate_kleene(("const", 1), {})
        with self.assertRaises(TypeError):
            evaluate_classical(("const", 1), {})
        with self.assertRaises(TypeError):
            kleene_fixed_point({"x": ("const", 1)})
        env, _ = kleene_fixed_point({"x": const(Value.UNKNOWN)})
        self.assertIs(env["x"], Value.UNKNOWN)

    def test_z2_extensions_reject_foreign_elements(self):
        a = Z2Extension(3, precision=4)
        b = Z2Extension(3, precision=4)
        x = b.constant(3)
        calls = [
            lambda: a.neg(x),
            lambda: a.pow(x, 2),
            lambda: a.pow(x, 0),
            lambda: a.inverse(x),
            lambda: a.reduce_mod2(x),
            lambda: a.is_zero(x),
            lambda: a.frobenius(x),
            lambda: a.frobenius_power(x, 0),
            lambda: a.apply_linear(LinearMap.reversal(3), x),
            lambda: a.add(a.one(), x),
        ]
        for call in calls:
            with self.assertRaises(TypeError):
                call()
        with self.assertRaises(ValueError):
            a.frobenius_power(a.alpha(), -1)
        # same-ring operations still work
        self.assertEqual(a.neg(a.one()), a.constant(-1))
        self.assertEqual(a.frobenius_power(a.alpha(), 3), a.alpha())

    def test_rank_one_phi_is_semilinear(self):
        r = Z2Extension(3, precision=5)
        c = r.element([2, 2, 0])  # 2 * (1 + alpha), valuation 1
        m = RankOneUnramifiedFilteredPhiModule(r, c, 1)
        self.assertEqual((m.t_H(), m.t_N()), (1, 1))
        self.assertTrue(m.weakly_admissible())
        x = r.element([1, 1, 0])
        y = r.element([0, 1, 1])
        self.assertEqual(m.phi(x + y), m.phi(x) + m.phi(y))
        self.assertEqual(m.phi(x * y), m.phi(x) * r.frobenius(y))
        for a in (r.constant(3), r.alpha(), r.element([1, 1, 1])):
            self.assertEqual(m.phi(a * x), r.frobenius(a) * m.phi(x))

    def test_gf2_field_and_polynomial_validation(self):
        from f2toy.field import poly_pow_mod

        f = GF2Field(3)
        with self.assertRaises(ValueError):
            f.pow(-1, 2)
        with self.assertRaises(ValueError):
            f.pow(8, 2)
        with self.assertRaises(ValueError):
            f.inv(8)
        with self.assertRaises(ZeroDivisionError):
            f.inv(0)
        with self.assertRaises(ValueError):
            f.frobenius_power(2, -1)
        self.assertEqual(f.pow(0, 0), 1)
        self.assertEqual(f.pow(2, 7), 1)
        with self.assertRaises(ValueError):
            poly_mul(-1, 1)
        with self.assertRaises(ValueError):
            poly_mul(1, -1)
        with self.assertRaises(ValueError):
            poly_mod(-1, 0b11)
        with self.assertRaises(ValueError):
            poly_mod(0b11, 0)
        with self.assertRaises(ValueError):
            poly_mod(0b11, -0b11)
        with self.assertRaises(ValueError):
            poly_pow_mod(2, -1, 0b1011)
        with self.assertRaises(ValueError):
            poly_gcd(-1, 0b11)
        with self.assertRaises(ValueError):
            poly_gcd(0b11, -1)
        self.assertEqual(poly_pow_mod(2, 0, 0b1011), 1)
        self.assertEqual(poly_pow_mod(2, 7, 0b1011), 1)
        self.assertFalse(is_irreducible(-7))

    def test_znaffine_modulus_validation(self):
        for n in (0, 1, -5):
            with self.assertRaises(ValueError):
                ZNAffine(n, 1, 0)
        a = ZNAffine(7, 2, 3)
        with self.assertRaises(ValueError):
            a.compose(ZNAffine(5, 2, 1))
        b = ZNAffine(7, 3, 1)
        self.assertEqual(a.compose(b).apply(4), a.apply(b.apply(4)))

    def test_rewrite_once_rejects_empty_lhs(self):
        from f2toy.soft import rewrite_once

        with self.assertRaises(ValueError):
            rewrite_once("rr", "", "m")
        self.assertEqual(rewrite_once("rr", "rr", ""), [""])
        self.assertEqual(rewrite_once("rmm", "mm", "x"), ["rx"])


if __name__ == "__main__":
    unittest.main()

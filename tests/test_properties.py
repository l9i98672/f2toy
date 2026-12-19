"""Property-based checks for the core toy structures.

Run with the ``dev`` extra installed (``pip install -e ".[dev]"``).
"""

import unittest

try:
    from hypothesis import given, settings
    from hypothesis import strategies as st
except ImportError:  # core tests stay runnable without the dev extra
    raise unittest.SkipTest("install the dev extra to run property tests")

from f2toy import (
    GF2Field,
    LaurentPeriodRing,
    TruncatedBdRPlus,
    dirichlet_characters,
    primitive_character_count,
    totient,
)

FIELD = GF2Field(6)
TRUNCATED = TruncatedBdRPlus(precision=5)
LAURENT = LaurentPeriodRing()

small_fraction = st.fractions(min_value=-3, max_value=3, max_denominator=6)


class TestFieldProperties(unittest.TestCase):
    @settings(max_examples=40, deadline=None)
    @given(st.integers(0, 63), st.integers(0, 63), st.integers(0, 63))
    def test_field_axioms(self, a, b, c):
        f = FIELD
        self.assertEqual(f.add(a, b), f.add(b, a))
        self.assertEqual(f.mul(a, b), f.mul(b, a))
        self.assertEqual(f.add(f.add(a, b), c), f.add(a, f.add(b, c)))
        self.assertEqual(f.mul(f.mul(a, b), c), f.mul(a, f.mul(b, c)))
        self.assertEqual(f.mul(a, f.add(b, c)), f.add(f.mul(a, b), f.mul(a, c)))
        if a:
            self.assertEqual(f.mul(a, f.inv(a)), f.one)

    @settings(max_examples=30, deadline=None)
    @given(st.integers(0, 63), st.integers(0, 63))
    def test_frobenius_is_ring_homomorphism(self, a, b):
        f = FIELD
        self.assertEqual(f.frobenius(f.add(a, b)), f.add(f.frobenius(a), f.frobenius(b)))
        self.assertEqual(f.frobenius(f.mul(a, b)), f.mul(f.frobenius(a), f.frobenius(b)))


class TestPeriodRingProperties(unittest.TestCase):
    @settings(max_examples=40, deadline=None)
    @given(
        st.lists(small_fraction, max_size=5),
        st.lists(small_fraction, max_size=5),
        st.lists(small_fraction, max_size=5),
    )
    def test_truncated_ring_axioms(self, ca, cb, cc):
        r = TRUNCATED
        a, b, c = r.element(ca), r.element(cb), r.element(cc)
        self.assertEqual(a + b, b + a)
        self.assertEqual((a + b) + c, a + (b + c))
        self.assertEqual(a * b, b * a)
        self.assertEqual((a * b) * c, a * (b * c))
        self.assertEqual(a * (b + c), a * b + a * c)
        self.assertEqual(r.t ** r.precision, r.zero)
        self.assertEqual(a - a, r.zero)

    @settings(max_examples=40, deadline=None)
    @given(
        st.dictionaries(
            st.integers(-3, 3), small_fraction, max_size=5
        ),
        st.dictionaries(
            st.integers(-3, 3), small_fraction, max_size=5
        ),
    )
    def test_laurent_ring_and_c2_action(self, ta, tb):
        r = LAURENT
        a, b = r.element(ta), r.element(tb)
        self.assertEqual(a + b, b + a)
        self.assertEqual(a * b, b * a)
        self.assertEqual(r.t * r.t_inv, r.one)
        self.assertEqual(r.sign_action(a + b), r.sign_action(a) + r.sign_action(b))
        self.assertEqual(r.sign_action(a * b), r.sign_action(a) * r.sign_action(b))
        self.assertEqual(r.sign_action(r.sign_action(a)), a)


class TestArithmeticProperties(unittest.TestCase):
    @settings(max_examples=20, deadline=None)
    @given(st.integers(2, 60))
    def test_dirichlet_count_matches_totient(self, n):
        self.assertEqual(len(dirichlet_characters(n)), totient(n))
        count = primitive_character_count(n)
        self.assertGreaterEqual(count, 0)
        self.assertLessEqual(count, totient(n))


if __name__ == "__main__":
    unittest.main()

"""Offline tests against published external reference snapshots.

Reference values were fetched on 2026-12-17 and embedded here, so the test
suite stays offline and deterministic. External data is used only as expected
values, never executed.

Sources:
- OEIS A000010 (Euler phi) b-file: https://oeis.org/A000010/b000010.txt
- OEIS A008683 (Mobius) b-file: https://oeis.org/A008683/b008683.txt
- OEIS A007431 (primitive Dirichlet character counts) b-file:
  https://oeis.org/A007431/b007431.txt
- UNB ECE4253 GF(2^m) tables, GF(64) with P(x)=x^6+x+1:
  http://www.ee.unb.ca/cgi-bin/tervo/galois3.pl?p=12&A=0
- docs.rs anyd gf.rs (GF(64), primitive polynomial x^6+x+1, generator 2):
  https://docs.rs/anyd/0.1.1/src/anyd/codes/maxicode/gf.rs.html
"""

import unittest

from f2toy import GF2Field, mobius, primitive_character_count, totient


class TestExternalReferenceData(unittest.TestCase):
    def test_oeis_a000010_totient_prefix(self):
        # b-file values A000010(n), n=1..60
        expected = [
            1, 1, 2, 2, 4, 2, 6, 4, 6, 4,
            10, 4, 12, 6, 8, 8, 16, 6, 18, 8,
            12, 10, 22, 8, 20, 12, 18, 12, 28, 8,
            30, 16, 20, 16, 24, 12, 36, 18, 24, 16,
            40, 12, 42, 20, 24, 22, 46, 16, 42, 20,
            32, 24, 52, 18, 40, 24, 36, 28, 58, 16,
        ]
        actual = [totient(n) for n in range(1, 61)]
        self.assertEqual(actual, expected)

    def test_oeis_a008683_mobius_prefix(self):
        # b-file values A008683(n), n=1..60
        expected = [
            1, -1, -1, 0, -1, 1, -1, 0, 0, 1,
            -1, 0, -1, 1, 1, 0, -1, 0, -1, 0,
            1, 1, -1, 0, 0, 1, 0, 0, -1, -1,
            -1, 0, 1, 1, 1, 0, -1, 1, 1, 0,
            -1, -1, -1, 0, 0, 1, -1, 0, 0, 0,
            1, 0, -1, 0, 1, 0, 1, 1, -1, 0,
        ]
        actual = [mobius(n) for n in range(1, 61)]
        self.assertEqual(actual, expected)

    def test_oeis_a007431_primitive_dirichlet_character_counts(self):
        # b-file values A007431(n), n=2..60 (the code requires n >= 2)
        expected = [
            0, 1, 1, 3, 0, 5, 2, 4, 0, 9,
            1, 11, 0, 3, 4, 15, 0, 17, 3, 5,
            0, 21, 2, 16, 0, 12, 5, 27, 0, 29,
            8, 9, 0, 15, 4, 35, 0, 11, 6, 39,
            0, 41, 9, 12, 0, 45, 4, 36, 0, 15,
            11, 51, 0, 27, 10, 17, 0, 57, 3,
        ]
        actual = [primitive_character_count(n) for n in range(2, 61)]
        self.assertEqual(actual, expected)

    def test_unb_gf64_multiplication_vectors(self):
        # Snapshot from the UNB GF(64) multiplication table with x^6+x+1.
        field = GF2Field(6)
        pairs = [
            (2, 32, 3),
            (3, 3, 5),
            (3, 20, 60),
            (4, 4, 16),
            (4, 32, 6),
            (5, 5, 17),
            (5, 31, 32),
            (6, 6, 20),
        ]
        for a, b, expected in pairs:
            with self.subTest(a=a, b=b):
                self.assertEqual(field.mul(a, b), expected)
        # The same page cites P(x)=x^6+x+1; check the encoder uses it.
        self.assertEqual(field.modulus, 0b1000011)


if __name__ == "__main__":
    unittest.main()

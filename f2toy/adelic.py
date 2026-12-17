"""Tiny rational adele / height layer.

This is not the full adele ring.  It provides the finite computational pieces
that the earlier discussion kept pointing at:

* the normalized absolute values |x|_v of a nonzero rational x at a prime v
  (v_p(x) with |p|_p = 1/p) and at the archimedean place;
* the product formula prod_v |x|_v = 1 over all relevant places;
* the standard multiplicative height H(x) = max(|a|, |b|) for x = a/b in
  lowest terms, and the local formula H(x) = prod_v max(1, |x|_v).
"""

from __future__ import annotations

from fractions import Fraction

from .abelian import factorint


def vp(x, p: int) -> int:
    """p-adic valuation of a nonzero rational."""
    x = Fraction(x)
    if x == 0:
        raise ZeroDivisionError("v_p(0) is not finite")
    if p < 2:
        raise ValueError("p must be a prime")
    n, d = abs(x.numerator), x.denominator
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    while d % p == 0:
        d //= p
        v -= 1
    return v


def abs_at_prime(x, p: int) -> Fraction:
    """Normalized p-adic absolute value |x|_p = p^{-v_p(x)}."""
    return Fraction(p) ** (-vp(x, p))


def abs_at_inf(x) -> Fraction:
    """Archimedean absolute value."""
    return abs(Fraction(x))


def support_primes(x) -> list[int]:
    """Primes dividing the numerator or denominator of nonzero x."""
    x = Fraction(x)
    if x == 0:
        return []
    primes = set(factorint(abs(x.numerator))) | set(factorint(x.denominator))
    return sorted(primes)


def product_formula(x) -> Fraction:
    """Product of all normalized local absolute values of nonzero x."""
    x = Fraction(x)
    if x == 0:
        raise ZeroDivisionError("the product formula is for x != 0")
    prod = abs_at_inf(x)
    for p in support_primes(x):
        prod *= abs_at_prime(x, p)
    return prod


def height(x) -> int:
    """Multiplicative height H(x) = max(|a|, |b|) for reduced x = a/b."""
    x = Fraction(x)
    return max(abs(x.numerator), x.denominator)


def local_height_factors(x) -> dict:
    """The local factors max(1, |x|_v), keyed by place ('inf' or prime)."""
    x = Fraction(x)
    factors: dict = {"inf": max(Fraction(1), abs_at_inf(x))}
    for p in support_primes(x):
        factors[p] = max(Fraction(1), abs_at_prime(x, p))
    return factors


def height_via_places(x) -> Fraction:
    """prod_v max(1, |x|_v) over the relevant places; equals height(x)."""
    prod = Fraction(1)
    for v in local_height_factors(x).values():
        prod *= v
    return prod


def log_height(x) -> float:
    import math

    if Fraction(x) == 0:
        return 0.0
    return math.log(height(x))

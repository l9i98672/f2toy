"""Truncated de Rham-plus toy period ring.

This is a finite, purely algebraic toy: the ring

    R_N = Q[t] / (t^N)

with filtration Fil^k R_N = t^k R_N (0 <= k <= N).  The formal generator t
plays the role of the de Rham period/uniformizer; t^N = 0.  It captures the
t-adic filtration and ring arithmetic, but **not** the actual field
`B_dR`: no C_p coefficients, no topology/completeness, no Galois action, no
Frobenius, no `B_cris` / `B_st`, and no comparison theorem.
"""

from __future__ import annotations

from fractions import Fraction


class PeriodElement:
    """Element of Q[t]/(t^N), truncated at t^N."""

    __slots__ = ("coeffs", "ring")

    def __init__(self, ring: TruncatedBdRPlus, coeffs):
        vals = [c if isinstance(c, Fraction) else Fraction(c) for c in coeffs]
        if len(vals) > ring.precision:
            raise ValueError("too many coefficients for precision")
        vals += [Fraction(0)] * (ring.precision - len(vals))
        self.ring = ring
        self.coeffs = tuple(vals)

    def _coerce(self, other):
        if isinstance(other, PeriodElement):
            if other.ring is not self.ring:
                raise TypeError("elements belong to different period rings")
            return other
        if isinstance(other, (int, Fraction)):
            return self.ring.scalar(other)
        raise TypeError(f"cannot combine PeriodElement with {type(other)!r}")

    def __add__(self, other):
        other = self._coerce(other)
        return self.ring.add(self, other)

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        other = self._coerce(other)
        return self.ring.sub(self, other)

    def __rsub__(self, other):
        other = self._coerce(other)
        return self.ring.sub(other, self)

    def __neg__(self):
        return self.ring.neg(self)

    def __mul__(self, other):
        other = self._coerce(other)
        return self.ring.mul(self, other)

    def __rmul__(self, other):
        return self.__mul__(other)

    def __pow__(self, n: int):
        return self.ring.pow(self, n)

    def __eq__(self, other):
        if isinstance(other, PeriodElement):
            return self.ring is other.ring and self.coeffs == other.coeffs
        return NotImplemented

    def __hash__(self):
        return hash((id(self.ring), self.coeffs))

    def __repr__(self):
        terms = []
        for i, c in enumerate(self.coeffs):
            if c:
                terms.append(f"{c}*t^{i}")
        return "PeriodElement(" + (" + ".join(terms) if terms else "0") + ")"


class TruncatedBdRPlus:
    """Toy ring Q[t]/(t^N) with t-adic filtration."""

    def __init__(self, precision: int = 8, p: int = 2):
        if precision < 1:
            raise ValueError("precision must be >= 1")
        if p < 2:
            raise ValueError("p must be >= 2")
        self.precision = precision
        self.p = p
        self.zero = self.element([])
        self.one = self.element([1])
        # For N = 1 the ring is Q[t]/(t) = Q, so t is already 0.
        self.t = self.zero if precision == 1 else self.element([0, 1])
        p_frac = Fraction(p)
        self._p_powers = tuple(p_frac ** i for i in range(precision))

    def element(self, coeffs) -> PeriodElement:
        return PeriodElement(self, coeffs)

    def scalar(self, c) -> PeriodElement:
        c = c if isinstance(c, Fraction) else Fraction(c)
        return _fast_period(self, (c,) + (Fraction(0),) * (self.precision - 1))

    def add(self, a: PeriodElement, b: PeriodElement) -> PeriodElement:
        self._check(a, b)
        return _fast_period(
            self, tuple(x + y for x, y in zip(a.coeffs, b.coeffs))
        )

    def sub(self, a: PeriodElement, b: PeriodElement) -> PeriodElement:
        self._check(a, b)
        return _fast_period(
            self, tuple(x - y for x, y in zip(a.coeffs, b.coeffs))
        )

    def neg(self, a: PeriodElement) -> PeriodElement:
        self._check(a)
        return _fast_period(self, tuple(-x for x in a.coeffs))

    def mul(self, a: PeriodElement, b: PeriodElement) -> PeriodElement:
        self._check(a, b)
        n = self.precision
        out = [Fraction(0)] * n
        for i, ai in enumerate(a.coeffs):
            if not ai:
                continue
            for j, bj in enumerate(b.coeffs):
                if i + j >= n:
                    break
                if bj:
                    out[i + j] += ai * bj
        return _fast_period(self, tuple(out))

    def pow(self, a: PeriodElement, n: int) -> PeriodElement:
        self._check(a)
        if n < 0:
            return self.pow(self.inverse(a), -n)
        out = self.one
        base = a
        while n:
            if n & 1:
                out = self.mul(out, base)
            base = self.mul(base, base)
            n >>= 1
        return out

    def inverse(self, a: PeriodElement) -> PeriodElement:
        """Inverse when the constant coefficient is nonzero."""
        self._check(a)
        a0 = a.coeffs[0]
        if a0 == 0:
            raise ZeroDivisionError("element is not invertible in Q[t]/(t^N)")
        n = self.precision
        inv = [Fraction(0)] * n
        inv[0] = Fraction(1) / a0
        for k in range(1, n):
            s = Fraction(0)
            for i in range(1, k + 1):
                s += a.coeffs[i] * inv[k - i]
            inv[k] = -s / a0
        return _fast_period(self, tuple(inv))

    def _check(self, *els):
        for el in els:
            if el.ring is not self:
                raise TypeError("element belongs to a different period ring")

    def t_power(self, k: int) -> PeriodElement:
        if not isinstance(k, int):
            raise ValueError("t_power expects an integer")
        if k < 0:
            raise ValueError("t_power expects k >= 0")
        if k >= self.precision:
            return self.zero
        return _fast_period(
            self, (Fraction(0),) * k + (Fraction(1),) + (Fraction(0),) * (self.precision - k - 1)
        )

    def filtration_level(self, a: PeriodElement) -> int:
        """Smallest i with coefficient of t^i nonzero; precision for zero."""
        self._check(a)
        for i, c in enumerate(a.coeffs):
            if c != 0:
                return i
        return self.precision

    def in_filtration(self, a: PeriodElement, k: int) -> bool:
        k = max(k, 0)
        return self.filtration_level(a) >= min(k, self.precision)

    def frobenius(self, a: PeriodElement) -> PeriodElement:
        """Toy Frobenius scaling t -> p*t, coefficients fixed.

        This is a ring automorphism of the truncated toy ring over Q.  It is
        not the Frobenius of B_cris/B_st (no sigma-semilinearity, no divided
        powers, no crystalline comparison).
        """
        self._check(a)
        return _fast_period(
            self, tuple(c * power for c, power in zip(a.coeffs, self._p_powers))
        )

    def sign_action(self, a: PeriodElement) -> PeriodElement:
        """C2-action t -> -t on the truncated ring."""
        self._check(a)
        return _fast_period(
            self, tuple(-c if i % 2 else c for i, c in enumerate(a.coeffs))
        )


class LaurentPeriodElement:
    """Finite Laurent polynomial in Q[t, t^{-1}]."""

    __slots__ = ("ring", "terms")

    def __init__(self, ring: LaurentPeriodRing, terms):
        if isinstance(terms, dict):
            items = terms.items()
        else:
            items = terms
        vals = {}
        for exp, coeff in items:
            try:
                e = int(exp)
            except (TypeError, ValueError, OverflowError) as exc:
                raise ValueError("exponents must be integers") from exc
            if e != exp:
                raise ValueError("exponents must be integers")
            c = coeff if isinstance(coeff, Fraction) else Fraction(coeff)
            if c:
                vals[e] = c
        self.ring = ring
        self.terms = vals

    def _coerce(self, other):
        if isinstance(other, LaurentPeriodElement):
            if other.ring is not self.ring:
                raise TypeError("elements belong to different period rings")
            return other
        if isinstance(other, (int, Fraction)):
            return self.ring.scalar(other)
        raise TypeError(f"cannot combine LaurentPeriodElement with {type(other)!r}")

    def __add__(self, other):
        return self.ring.add(self, self._coerce(other))

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        return self.ring.sub(self, self._coerce(other))

    def __rsub__(self, other):
        return self.ring.sub(self._coerce(other), self)

    def __neg__(self):
        return self.ring.neg(self)

    def __mul__(self, other):
        return self.ring.mul(self, self._coerce(other))

    def __rmul__(self, other):
        return self.__mul__(other)

    def __pow__(self, n: int):
        return self.ring.pow(self, n)

    def __eq__(self, other):
        if isinstance(other, LaurentPeriodElement):
            return self.ring is other.ring and self.terms == other.terms
        return NotImplemented

    def __repr__(self):
        if not self.terms:
            return "LaurentPeriodElement(0)"
        body = " + ".join(
            f"{c}*t^{e}" for e, c in sorted(self.terms.items())
        )
        return f"LaurentPeriodElement({body})"


class LaurentPeriodRing:
    """Toy Laurent period ring Q[t, t^{-1}] with t-adic filtration.

    Fil^k = t^k R for k in Z; for k <= 0, this is all of R.  It is not
    complete (finite Laurent polynomials only) and has no C_p coefficients,
    topology or genuine Galois action.
    """

    def __init__(self, p: int = 2):
        if p < 2:
            raise ValueError("p must be >= 2")
        self.p = p
        self.zero = self.element({})
        self.one = self.element({0: 1})
        self.t = self.element({1: 1})
        self.t_inv = self.element({-1: 1})

    def element(self, terms) -> LaurentPeriodElement:
        return LaurentPeriodElement(self, terms)

    def scalar(self, c) -> LaurentPeriodElement:
        c = c if isinstance(c, Fraction) else Fraction(c)
        return _fast_laurent(self, {} if c == 0 else {0: c})

    def _check(self, *els):
        for el in els:
            if el.ring is not self:
                raise TypeError("element belongs to a different Laurent period ring")

    def add(self, a: LaurentPeriodElement, b: LaurentPeriodElement) -> LaurentPeriodElement:
        self._check(a, b)
        out = dict(a.terms)
        for e, c in b.terms.items():
            out[e] = out.get(e, Fraction(0)) + c
            if out[e] == 0:
                del out[e]
        return _fast_laurent(self, out)

    def sub(self, a: LaurentPeriodElement, b: LaurentPeriodElement) -> LaurentPeriodElement:
        self._check(a, b)
        return self.add(a, self.neg(b))

    def neg(self, a: LaurentPeriodElement) -> LaurentPeriodElement:
        self._check(a)
        return _fast_laurent(self, {e: -c for e, c in a.terms.items()})

    def mul(self, a: LaurentPeriodElement, b: LaurentPeriodElement) -> LaurentPeriodElement:
        self._check(a, b)
        out: dict[int, Fraction] = {}
        for i, ai in a.terms.items():
            for j, bj in b.terms.items():
                e = i + j
                out[e] = out.get(e, Fraction(0)) + ai * bj
        return _fast_laurent(
            self, {e: c for e, c in out.items() if c}
        )

    def pow(self, a: LaurentPeriodElement, n: int) -> LaurentPeriodElement:
        self._check(a)
        if n < 0:
            return self.pow(self.inverse(a), -n)
        out = self.one
        base = a
        while n:
            if n & 1:
                out = self.mul(out, base)
            base = self.mul(base, base)
            n >>= 1
        return out

    def inverse(self, a: LaurentPeriodElement) -> LaurentPeriodElement:
        """Inverse of a unit; in Q[t,t^{-1}] the units are exactly monomials c*t^n."""
        self._check(a)
        if not self.is_unit(a):
            raise ZeroDivisionError(
                "non-monomial Laurent polynomials are not units in Q[t,t^{-1}]"
            )
        (e, c), = a.terms.items()
        return _fast_laurent(self, {-e: Fraction(1) / c})

    def is_unit(self, a: LaurentPeriodElement) -> bool:
        self._check(a)
        return len(a.terms) == 1 and next(iter(a.terms.values())) != 0

    def t_power(self, k: int) -> LaurentPeriodElement:
        if not isinstance(k, int):
            raise ValueError("t_power expects an integer")
        return _fast_laurent(self, {k: Fraction(1)})

    def valuation(self, a: LaurentPeriodElement) -> int | None:
        self._check(a)
        return min(a.terms) if a.terms else None

    def in_filtration(self, a: LaurentPeriodElement, k: int) -> bool:
        """Fil^k = t^k R; for k <= 0 this is the whole ring."""
        self._check(a)
        if k <= 0:
            return True
        v = self.valuation(a)
        return v is None or v >= k

    def sign_action(self, a: LaurentPeriodElement) -> LaurentPeriodElement:
        """C2-action t -> -t.  A toy finite group action, not a Galois action."""
        self._check(a)
        return _fast_laurent(
            self,
            {e: (-c if e % 2 else c) for e, c in a.terms.items()}
        )

    def frobenius(self, a: LaurentPeriodElement) -> LaurentPeriodElement:
        """Toy Frobenius scaling t -> p*t, coefficients fixed."""
        self._check(a)
        p = Fraction(self.p)
        return _fast_laurent(
            self, {e: c * (p ** e) for e, c in a.terms.items()}
        )


def _fast_period(
    ring: TruncatedBdRPlus, coeffs: tuple[Fraction, ...]
) -> PeriodElement:
    """Internal constructor for already-normalized coefficients."""
    el = object.__new__(PeriodElement)
    el.ring = ring
    el.coeffs = coeffs
    return el


def _fast_laurent(
    ring: LaurentPeriodRing, terms: dict[int, Fraction]
) -> LaurentPeriodElement:
    """Internal constructor for already-normalized Laurent terms."""
    el = object.__new__(LaurentPeriodElement)
    el.ring = ring
    el.terms = terms
    return el

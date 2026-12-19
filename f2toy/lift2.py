"""2-adic arithmetic layer.

For a monic irreducible f in F2[x] (degree d), the ring

    R_k = (Z / 2^k Z)[x] / (f)

is the ring of integers of the unramified extension of Q_2 of degree d,
truncated modulo 2^k.  Reduction modulo 2 identifies R_k / 2 R_k with
GF(2^d).  This module implements R_k for small degrees and precisions,
including its Frobenius automorphism (the unique automorphism fixed on
Z_2 and lifting x -> x^2 on the residue field).
"""

from __future__ import annotations

from .field import GF2Field


class Z2Element:
    """Element of a truncated unramified extension ring."""

    __slots__ = ("c", "ring")

    def __init__(self, ring: Z2Extension, coeffs):
        coeffs = [int(v) % ring.modulus for v in coeffs]
        if len(coeffs) > ring.degree:
            raise ValueError("too many coefficients")
        coeffs += [0] * (ring.degree - len(coeffs))
        self.ring = ring
        self.c = tuple(coeffs)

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

    def _coerce(self, other):
        if isinstance(other, Z2Element):
            if other.ring is not self.ring:
                raise TypeError("elements belong to different rings")
            return other
        if isinstance(other, int):
            return self.ring.constant(other)
        raise TypeError(f"cannot combine Z2Element with {type(other)!r}")

    def __eq__(self, other):
        if isinstance(other, Z2Element):
            return self.ring is other.ring and self.c == other.c
        return NotImplemented

    def __hash__(self):
        return hash((id(self.ring), self.c))

    def __repr__(self):
        return f"Z2Element({self.c})"


class Z2Extension:
    """R_k = (Z/2^k)[x]/(f)."""

    def __init__(
        self,
        degree: int = 6,
        precision: int = 8,
        polynomial: int | None = None,
        field: GF2Field | None = None,
    ):
        if precision < 1:
            raise ValueError("precision must be >= 1")
        self.precision = precision
        self.modulus = 1 << precision
        self.field = field if field is not None else GF2Field(degree, polynomial)
        self.degree = self.field.degree
        self.poly_mask = self.field.modulus
        self._sigma_alpha: Z2Element | None = None
        # In degree 1 the only irreducible polynomial is x + 1, so x = -1
        # in (Z/2^k)[x]/(x + 1); for k >= 2 this is not the same as 1.
        self._alpha = (
            self.element([0, 1] + [0] * (self.degree - 2))
            if self.degree >= 2
            else self.constant(-1)
        )

    # ---------- basic ring operations ----------
    def element(self, coeffs) -> Z2Element:
        return Z2Element(self, coeffs)

    def constant(self, n: int) -> Z2Element:
        return self.element([n % self.modulus])

    def zero(self) -> Z2Element:
        return self.constant(0)

    def one(self) -> Z2Element:
        return self.constant(1)

    def alpha(self) -> Z2Element:
        return self._alpha

    def lift_residue(self, v: int) -> Z2Element:
        """Lift the F2-vector v (integer bitmask) to the 0/1 polynomial."""
        return self.element([(v >> i) & 1 for i in range(self.degree)])

    def reduce_mod2(self, el: Z2Element) -> int:
        if el.ring is not self:
            raise TypeError("element belongs to a different ring")
        out = 0
        for i, c in enumerate(el.c):
            if c & 1:
                out |= 1 << i
        return out

    def is_zero(self, el: Z2Element) -> bool:
        if el.ring is not self:
            raise TypeError("element belongs to a different ring")
        return all(c == 0 for c in el.c)

    def add(self, a: Z2Element, b: Z2Element) -> Z2Element:
        if a.ring is not self or b.ring is not self:
            raise TypeError("elements belong to different rings")
        return Z2Element(self, [(x + y) % self.modulus for x, y in zip(a.c, b.c)])

    def sub(self, a: Z2Element, b: Z2Element) -> Z2Element:
        if a.ring is not self or b.ring is not self:
            raise TypeError("elements belong to different rings")
        return Z2Element(self, [(x - y) % self.modulus for x, y in zip(a.c, b.c)])

    def neg(self, a: Z2Element) -> Z2Element:
        if a.ring is not self:
            raise TypeError("elements belong to different rings")
        return Z2Element(self, [(-x) % self.modulus for x in a.c])

    def _mul_coeffs(self, a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
        d = self.degree
        mod = self.modulus
        tmp = [0] * (2 * d - 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    if bj:
                        tmp[i + j] = (tmp[i + j] + ai * bj) % mod
        # f(x) = x^d + sum_{j<d} f_j x^j = 0  =>  x^d = -sum f_j x^j
        for i in range(2 * d - 2, d - 1, -1):
            c = tmp[i]
            if c:
                tmp[i] = 0
                for j in range(d):
                    if (self.poly_mask >> j) & 1:
                        tmp[i - d + j] = (tmp[i - d + j] - c) % mod
        return tuple(tmp[:d])

    def mul(self, a: Z2Element, b: Z2Element) -> Z2Element:
        if a.ring is not self or b.ring is not self:
            raise TypeError("elements belong to different rings")
        return Z2Element(self, self._mul_coeffs(a.c, b.c))

    def pow(self, a: Z2Element, n: int) -> Z2Element:
        if a.ring is not self:
            raise TypeError("elements belong to different rings")
        if n < 0:
            return self.pow(self.inverse(a), -n)
        out = self.one()
        base = a
        while n:
            if n & 1:
                out = self.mul(out, base)
            base = self.mul(base, base)
            n >>= 1
        return out

    def inverse(self, a: Z2Element) -> Z2Element:
        if a.ring is not self:
            raise TypeError("elements belong to different rings")
        a0 = self.reduce_mod2(a)
        if a0 == 0:
            raise ZeroDivisionError("element is not a unit")
        b = self.lift_residue(self.field.inv(a0))
        # Newton lifting of the inverse: b <- b * (2 - a b)
        two = self.constant(2)
        for _ in range(self.precision.bit_length() + 3):
            b = self.mul(b, self.sub(two, self.mul(a, b)))
        if not self.is_zero(self.sub(self.mul(a, b), self.one())):
            raise ArithmeticError("inverse lifting failed")
        return b

    # ---------- polynomial evaluation ----------
    def _eval_low(self, coeffs_low_to_high: list[int], el: Z2Element) -> Z2Element:
        out = self.zero()
        for c in reversed(coeffs_low_to_high):
            out = self.add(self.mul(out, el), self.constant(c))
        return out

    def _f_coeffs(self) -> list[int]:
        return [(self.poly_mask >> i) & 1 for i in range(self.degree + 1)]

    def _df_coeffs(self) -> list[int]:
        d = self.degree
        out = [0] * d
        for i in range(1, d + 1):
            out[i - 1] = (i * ((self.poly_mask >> i) & 1)) % self.modulus
        return out

    def eval_f(self, el: Z2Element) -> Z2Element:
        return self._eval_low(self._f_coeffs(), el)

    def eval_df(self, el: Z2Element) -> Z2Element:
        return self._eval_low(self._df_coeffs(), el)

    # ---------- Frobenius ----------
    def frobenius_alpha(self) -> Z2Element:
        """Return the Frobenius image of alpha = x.

        It is the unique root of f congruent to alpha^2 modulo 2, computed by
        Hensel/Newton lifting from its reduction.  For degree 1 the ring is
        Z/2^k and the Frobenius lift is the identity, so alpha maps to itself.
        """
        if self._sigma_alpha is not None:
            return self._sigma_alpha
        if self.degree < 2:
            return self.alpha()
        alpha_mod2 = 0b10  # x
        alpha2_mod2 = self.field.mul(alpha_mod2, alpha_mod2)
        beta = self.lift_residue(alpha2_mod2)
        for _ in range(self.precision.bit_length() + 3):
            fb = self.eval_f(beta)
            if self.is_zero(fb):
                break
            dfb = self.eval_df(beta)
            beta = self.sub(beta, self.mul(fb, self.inverse(dfb)))
        if not self.is_zero(self.eval_f(beta)):
            raise ArithmeticError("Hensel lifting of the Frobenius root failed")
        if self.reduce_mod2(beta) != alpha2_mod2:
            raise ArithmeticError("Frobenius root has wrong residue")
        self._sigma_alpha = beta
        return beta

    def frobenius(self, el: Z2Element) -> Z2Element:
        """Apply the lifted Frobenius automorphism."""
        if el.ring is not self:
            raise TypeError("element belongs to a different ring")
        beta = self.frobenius_alpha()
        out = self.zero()
        for c in reversed(el.c):
            out = self.add(self.mul(out, beta), self.constant(c))
        return out

    def frobenius_power(self, el: Z2Element, k: int) -> Z2Element:
        if el.ring is not self:
            raise TypeError("element belongs to a different ring")
        if k < 0:
            raise ValueError("k must be non-negative")
        for _ in range(k):
            el = self.frobenius(el)
        return el

    def frobenius_order(self) -> int:
        """Order of the Frobenius automorphism on the ring (equals degree)."""
        a = self.alpha()
        for k in range(1, self.degree + 1):
            if self.frobenius_power(a, k) == a:
                return k
        raise RuntimeError("Frobenius order not found")

    # ---------- lifting finite maps ----------
    def apply_linear(self, lin, el: Z2Element) -> Z2Element:
        """Apply the Z/2^k-linear lift of an F2-linear map (same 0/1 matrix)."""
        if el.ring is not self:
            raise TypeError("element belongs to a different ring")
        d = self.degree
        out = []
        for i in range(d):
            s = 0
            for j in range(d):
                if (lin.images[j] >> i) & 1:
                    s += el.c[j]
            out.append(s % self.modulus)
        return Z2Element(self, out)

    def translate(self, el: Z2Element, v: int) -> Z2Element:
        """Lift the F2 translation by v to addition with its 0/1 polynomial lift."""
        return self.add(el, self.lift_residue(v))

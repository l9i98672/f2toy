"""Finite field layer: GF(2^d) with polynomial-basis representation.

Elements are integers 0..2^d-1 whose bits are the coefficients of a
polynomial in x modulo a fixed monic irreducible polynomial.  Addition is
XOR; multiplication is polynomial multiplication followed by reduction.
"""

from __future__ import annotations


def poly_mul(a: int, b: int) -> int:
    """Carry-less multiplication of polynomials over F2 (bitmasks)."""
    if a < 0 or b < 0:
        raise ValueError("polynomial bitmasks must be non-negative")
    out = 0
    while b:
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
    return out


def poly_mod(a: int, modulus: int) -> int:
    """Remainder of a modulo a monic polynomial (bitmask, top bit set)."""
    if a < 0:
        raise ValueError("polynomial bitmask must be non-negative")
    if modulus < 1:
        raise ValueError("modulus must have degree >= 1")
    dm = modulus.bit_length() - 1
    if dm == 0:
        # modulus is the constant 1
        return 0
    while a.bit_length() - 1 >= dm:
        a ^= modulus << (a.bit_length() - 1 - dm)
    return a


def poly_gcd(a: int, b: int) -> int:
    if a < 0 or b < 0:
        raise ValueError("polynomial bitmasks must be non-negative")
    while b:
        a, b = b, poly_mod(a, b)
    return a


def poly_pow_mod(base: int, exponent: int, modulus: int) -> int:
    if exponent < 0:
        raise ValueError("exponent must be non-negative")
    result = 1
    base = poly_mod(base, modulus)
    while exponent:
        if exponent & 1:
            result = poly_mod(poly_mul(result, base), modulus)
        base = poly_mod(poly_mul(base, base), modulus)
        exponent >>= 1
    return result


def is_irreducible(modulus: int) -> bool:
    """Rabin irreducibility test for a monic polynomial over F2."""
    d = modulus.bit_length() - 1
    if modulus < 1 or d <= 0 or (modulus & 1) == 0:
        return False
    if d == 1:
        return True
    x = 0b10
    t = x  # x^(2^i) mod modulus
    for i in range(1, d // 2 + 1):
        t = poly_mod(poly_mul(t, t), modulus)  # x^(2^i)
        if poly_gcd(modulus, t ^ x) != 1:
            return False
    for _ in range(d - d // 2):
        t = poly_mod(poly_mul(t, t), modulus)
    return t == x


def find_irreducible(degree: int) -> int:
    """Smallest monic irreducible polynomial of the given degree over F2."""
    if degree < 1:
        raise ValueError("degree must be >= 1")
    if degree == 1:
        return 0b11
    for low in range(1, 1 << degree, 2):
        modulus = (1 << degree) | low
        if is_irreducible(modulus):
            return modulus
    raise RuntimeError("no irreducible polynomial found")


class GF2Field:
    """The field GF(2^degree).

    Default degree 6 uses x^6 + x + 1 (0b1000011), a primitive polynomial.
    """

    def __init__(self, degree: int = 6, modulus: int | None = None):
        if degree < 1:
            raise ValueError("degree must be >= 1")
        if modulus is None:
            modulus = 0b1000011 if degree == 6 else find_irreducible(degree)
        if modulus.bit_length() - 1 != degree:
            raise ValueError("modulus degree does not match degree")
        if not is_irreducible(modulus):
            raise ValueError("modulus is not irreducible")
        self.degree = degree
        self.modulus = modulus
        self.size = 1 << degree
        self.zero = 0
        self.one = 1
        # Inverses are cached on demand so that larger degrees do not
        # require an O(4^d) multiplication table in memory.
        self._inv_cache: dict[int, int] = {}
        self._exp: tuple[int, ...] | None = None
        self._log: tuple[int, ...] | None = None
        if 2 <= degree <= 12:
            self._build_tables()

    def _build_tables(self) -> None:
        """Build log/antilog tables when x=2 generates the whole group."""
        order = self.size - 1
        log = [-1] * self.size
        exp: list[int] = []
        x = 1
        for i in range(order):
            if log[x] != -1:
                return
            exp.append(x)
            log[x] = i
            x = self._raw_mul(x, 2)
        if x != 1 or any(v < 0 for v in log[1:]):
            return
        self._exp = tuple(exp)
        self._log = tuple(log)

    def _raw_mul(self, a: int, b: int) -> int:
        return poly_mod(poly_mul(a, b), self.modulus)

    def _raw_pow(self, a: int, n: int) -> int:
        out = 1
        base = a
        while n:
            if n & 1:
                out = self._raw_mul(out, base)
            base = self._raw_mul(base, base)
            n >>= 1
        return out

    def add(self, a: int, b: int) -> int:
        if not (0 <= a < self.size and 0 <= b < self.size):
            raise ValueError("element out of range")
        return a ^ b

    def sub(self, a: int, b: int) -> int:
        if not (0 <= a < self.size and 0 <= b < self.size):
            raise ValueError("element out of range")
        return a ^ b

    def neg(self, a: int) -> int:
        if not (0 <= a < self.size):
            raise ValueError("element out of range")
        return a

    def mul(self, a: int, b: int) -> int:
        if not (0 <= a < self.size and 0 <= b < self.size):
            raise ValueError("element out of range")
        if self._exp is not None:
            if a == 0 or b == 0:
                return 0
            log = self._log
            assert log is not None
            return self._exp[(log[a] + log[b]) % (self.size - 1)]
        return self._raw_mul(a, b)

    def pow(self, a: int, n: int) -> int:
        if not (0 <= a < self.size):
            raise ValueError("element out of range")
        if n < 0:
            if a == 0:
                raise ZeroDivisionError
            return self.pow(self.inv(a), -n)
        if a == 0:
            if n == 0:
                return 1
            return 0
        if self._exp is not None:
            log = self._log
            assert log is not None
            return self._exp[(log[a] * n) % (self.size - 1)]
        return self._raw_pow(a, n)

    def inv(self, a: int) -> int:
        if not (0 <= a < self.size):
            raise ValueError("element out of range")
        if a == 0:
            raise ZeroDivisionError("zero has no inverse")
        out = self._inv_cache.get(a)
        if out is None:
            if self._exp is not None:
                log = self._log
                assert log is not None
                out = self._exp[(-log[a]) % (self.size - 1)]
            else:
                out = self._raw_pow(a, self.size - 2)
            self._inv_cache[a] = out
        return out

    def div(self, a: int, b: int) -> int:
        if b == 0:
            raise ZeroDivisionError
        return self.mul(a, self.inv(b))

    def frobenius(self, a: int) -> int:
        return self.mul(a, a)

    def frobenius_power(self, a: int, k: int) -> int:
        if k < 0:
            raise ValueError("k must be non-negative")
        if not (0 <= a < self.size):
            raise ValueError("element out of range")
        for _ in range(k):
            a = self.frobenius(a)
        return a

    def frobenius_order(self) -> int:
        for k in range(1, self.degree + 1):
            if all(self.frobenius_power(a, k) == a for a in range(self.size)):
                return k
        raise RuntimeError("Frobenius order not found")

    def frobenius_images(self) -> tuple[int, ...]:
        """Images of the standard basis under Frobenius, as F2-vectors."""
        return tuple(self.frobenius(1 << j) for j in range(self.degree))

    def multiplicative_order(self, a: int) -> int:
        if a == 0:
            raise ValueError("0 has no multiplicative order")
        for k in range(1, self.size):
            if self.pow(a, k) == 1:
                return k
        raise RuntimeError("order not found")

    def fixed_field_size(self, k: int) -> int:
        """Number of elements fixed by Frobenius^k, i.e. 2^gcd(degree, k)."""
        return sum(
            1
            for a in range(self.size)
            if self.frobenius_power(a, k) == a
        )

    def subfield(self, k: int) -> list[int]:
        """Elements of the subfield fixed by Frobenius^k."""
        return [
            a
            for a in range(self.size)
            if self.frobenius_power(a, k) == a
        ]

    def to_poly(self, a: int) -> list[int]:
        return [(a >> i) & 1 for i in range(self.degree)]

    def from_poly(self, coeffs: list[int]) -> int:
        if len(coeffs) > self.degree:
            raise ValueError("too many coefficients")
        return sum((c & 1) << i for i, c in enumerate(coeffs))

"""Finite abelian arithmetic: factorization, CRT, unit groups, Dirichlet characters.

For the cyclic label layer we need more than Z/nZ itself:

* the Chinese remainder decomposition of Z/nZ and of its unit group U(n);
* the decomposition of U(n) into cyclic factors with explicit generators;
* all Dirichlet characters modulo n, represented exactly as exponent data and
  with complex values available for tables.

This is a finite, self-contained layer (no field/character tables imported).
"""

from __future__ import annotations

import cmath
import math
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import product


def factorint(n: int) -> dict[int, int]:
    """Prime factorization of a positive integer."""
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 1:
        raise ValueError("n must be positive")
    out: dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def crt(residues, moduli) -> int:
    """Chinese remainder theorem for (not necessarily coprime) moduli.

    Returns the smallest nonnegative solution mod lcm(moduli).  Raises
    ValueError when the system is inconsistent.
    """
    residues = [int(a) for a in residues]
    moduli = [int(n) for n in moduli]
    if len(residues) != len(moduli) or not moduli:
        raise ValueError("residues and moduli must be nonempty and of equal length")
    if any(n < 1 for n in moduli):
        raise ValueError("moduli must be positive")
    x, m = 0, 1
    for a, n in zip(residues, moduli):
        a %= n
        g = math.gcd(m, n)
        if (a - x) % g:
            raise ValueError("inconsistent CRT system")
        m1, n1 = m // g, n // g
        if n1 > 1:
            t = ((a - x) // g * pow(m1, -1, n1)) % n1
        else:
            t = 0
        x += m * t
        m *= n1
        x %= m
    return x


def divisors(n: int) -> list[int]:
    """Positive divisors of n, sorted."""
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 1:
        raise ValueError("n must be positive")
    out = []
    i = 1
    while i * i <= n:
        if n % i == 0:
            out.append(i)
            if i * i != n:
                out.append(n // i)
        i += 1
    return sorted(out)


def mobius(n: int) -> int:
    """Möbius function μ(n)."""
    fac = factorint(n)
    if any(e > 1 for e in fac.values()):
        return 0
    return -1 if len(fac) % 2 else 1


def totient(n: int) -> int:
    """Euler phi(n)."""
    out = n
    for p in factorint(n):
        out = out // p * (p - 1)
    return out


def primitive_character_count(n: int) -> int:
    """Number of primitive Dirichlet characters modulo n (n >= 2).

    Formula: sum_{d|n} mu(n/d) phi(d).
    """
    if n < 2:
        raise ValueError("n must be >= 2")
    return sum(mobius(n // d) * totient(d) for d in divisors(n))


def _order_mod(a: int, mod: int, phi: int, prime_factors: list[int]) -> int:
    order = phi
    for q in prime_factors:
        while order % q == 0 and pow(a, order // q, mod) == 1:
            order //= q
    return order


def _local_unit_data(p: int, e: int) -> tuple[int, list[tuple[int, int]]]:
    """Cyclic factors of U(p^e): (modulus, [(generator, order), ...])."""
    mod = p ** e
    if p == 2:
        if e == 1:
            return mod, []
        if e == 2:
            return mod, [(3, 2)]
        # U(2^e) = <-1> x <5>, e >= 3
        return mod, [(mod - 1, 2), (5, 2 ** (e - 2))]
    phi = (p - 1) * (p ** (e - 1))
    pf = list(factorint(phi))
    for a in range(2, mod):
        if math.gcd(a, mod) == 1 and _order_mod(a, mod, phi, pf) == phi:
            return mod, [(a, phi)]
    raise RuntimeError(f"no generator found for U({p}^{e})")


class UnitGroup:
    """The unit group U(n) with a cyclic-factor decomposition.

    Attributes:
        n, elements, generators, orders, index (element -> exponent tuple).
    """

    def __init__(self, n: int):
        if not isinstance(n, int):
            raise TypeError("n must be an integer")
        if n < 2:
            raise ValueError("n must be >= 2")
        self.n = n
        factors = factorint(n)
        local: list[tuple[int, list[tuple[int, int]]]] = []
        for p, e in factors.items():
            local.append(_local_unit_data(p, e))
        moduli = [m for m, _ in local]
        # Lift each local generator to an element of U(n) via CRT.
        self.generators: list[int] = []
        self.orders: list[int] = []
        for idx, (_, gens) in enumerate(local):
            for g, order in gens:
                residues = [
                    g if j == idx else 1 for j in range(len(local))
                ]
                lifted = crt(residues, moduli) % n
                self.generators.append(lifted)
                self.orders.append(order)
        order = 1
        for o in self.orders:
            order *= o
        self.order = order
        self.index: dict[int, tuple[int, ...]] = {}
        ranges = [range(o) for o in self.orders]
        for exps in product(*ranges):
            value = 1
            for g, a in zip(self.generators, exps):
                value = value * pow(g, a, n) % n
            if value in self.index:
                raise RuntimeError("cyclic-factor decomposition is not unique")
            self.index[value] = exps
        self.elements = sorted(self.index)
        units = [a for a in range(n) if math.gcd(a, n) == 1]
        if self.elements != units:
            raise RuntimeError("cyclic-factor decomposition does not cover U(n)")
        self._characters: list[DirichletCharacter] | None = None
        self._primitive_characters: list[DirichletCharacter] | None = None

    def __repr__(self):
        return (
            f"UnitGroup({self.n}) order={self.order} "
            f"generators={self.generators} orders={self.orders}"
        )

    def log(self, a: int) -> tuple[int, ...]:
        a %= self.n
        try:
            return self.index[a]
        except KeyError:
            raise ValueError(f"{a} is not a unit mod {self.n}") from None

    @property
    def character_count(self) -> int:
        """Number of Dirichlet characters mod n (= |U(n)|)."""
        return self.order

    def character(self, exponents) -> DirichletCharacter:
        return DirichletCharacter(self, tuple(exponents))

    def characters(self) -> list[DirichletCharacter]:
        if self._characters is None:
            self._characters = [
                DirichletCharacter(self, exps)
                for exps in product(*[range(o) for o in self.orders])
            ]
        return list(self._characters)

    def primitive_characters(self) -> list[DirichletCharacter]:
        if self._primitive_characters is None:
            self._primitive_characters = [
                c for c in self.characters() if c.is_primitive()
            ]
        return list(self._primitive_characters)

    def character_table(self, exact: bool = False):
        """Character table of this unit group (rows characters, columns units)."""
        chars = self.characters()
        if exact:
            return [
                [c.exponent_on(a) for a in self.elements] for c in chars
            ]
        return [[c.value(a) for a in self.elements] for c in chars]


@dataclass(frozen=True)
class DirichletCharacter:
    """A Dirichlet character modulo n, encoded by exponents on cyclic factors.

    Its value at a unit u is exp(2*pi*i * exponent_on(u)); the latter is exact
    (a Fraction in [0,1)), so homomorphism identities can be checked without
    floating point.
    """

    group: UnitGroup
    exponents: tuple[int, ...]

    def __post_init__(self):
        raw = tuple(self.exponents)
        if len(raw) != len(self.group.orders):
            raise ValueError("wrong number of character exponents")
        exps = tuple(int(e) % o for e, o in zip(raw, self.group.orders))
        object.__setattr__(self, "exponents", exps)

    def exponent_on(self, a: int) -> Fraction:
        log = self.group.log(a)
        total = Fraction(0)
        for e, k, o in zip(self.exponents, log, self.group.orders):
            total += Fraction(e * k, o)
        return total % 1

    def value(self, a: int) -> complex:
        return cmath.exp(2j * math.pi * float(self.exponent_on(a)))

    def __call__(self, a: int) -> complex:
        return self.value(a)

    def order(self) -> int:
        out = 1
        for e, o in zip(self.exponents, self.group.orders):
            if e:
                out = math.lcm(out, o // math.gcd(e, o))
        return out

    def is_principal(self) -> bool:
        return all(e == 0 for e in self.exponents)

    def __mul__(self, other: DirichletCharacter) -> DirichletCharacter:
        if self.group.n != other.group.n:
            raise ValueError("characters must have the same modulus")
        return DirichletCharacter(
            self.group,
            tuple(
                (a + b) % o
                for a, b, o in zip(
                    self.exponents, other.exponents, self.group.orders
                )
            ),
        )

    def inverse(self) -> DirichletCharacter:
        return DirichletCharacter(
            self.group,
            tuple((-e) % o for e, o in zip(self.exponents, self.group.orders)),
        )

    def __pow__(self, k: int) -> DirichletCharacter:
        if k < 0:
            return self.inverse() ** (-k)
        return DirichletCharacter(
            self.group,
            tuple((e * k) % o for e, o in zip(self.exponents, self.group.orders)),
        )

    def __invert__(self) -> DirichletCharacter:
        return self.inverse()

    @cache  # one cache per immutable character instance
    def conductor(self) -> int:
        """Conductor: least divisor d of n through which this character factors."""
        n = self.group.n
        units = self.group.elements
        for d in divisors(n):
            target = 1 % d
            if all(
                self.exponent_on(a) == 0
                for a in units
                if a % d == target
            ):
                return d
        return n

    def is_primitive(self) -> bool:
        return self.conductor() == self.group.n

    def __repr__(self):
        return (
            f"DirichletCharacter(mod {self.group.n}, exponents={self.exponents})"
        )


def dirichlet_characters(n: int) -> list[DirichletCharacter]:
    return unit_group(n).characters()


def primitive_characters(n: int) -> list[DirichletCharacter]:
    return unit_group(n).primitive_characters()


def character_table(n: int, exact: bool = False):
    """Character table of U(n): rows are characters, columns are units.

    With exact=True entries are Fractions in [0,1) (the exponent theta of
    exp(2*pi*i*theta)); otherwise entries are complex values.
    """
    return unit_group(n).character_table(exact=exact)


_UNIT_GROUPS: dict[int, UnitGroup] = {}


def unit_group(n: int) -> UnitGroup:
    """Cached U(n) construction (safe: instances are not mutated after init)."""
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n not in _UNIT_GROUPS:
        _UNIT_GROUPS[n] = UnitGroup(n)
    return _UNIT_GROUPS[n]


def cyclotomic_data(n: int) -> dict:
    """Basic data of Q(zeta_n): degree and Galois group U(n)."""
    u = unit_group(n)
    return {
        "n": n,
        "degree": u.order,                    # phi(n)
        "unit_group_order": u.order,
        "generators": list(zip(u.generators, u.orders)),
        "character_count": u.order,
        "unit_group": u,
    }

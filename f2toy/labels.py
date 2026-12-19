"""Cyclic label layer: Z/nZ and its affine maps."""

from __future__ import annotations

from dataclasses import dataclass
from math import gcd


class CyclicRing:
    """The ring Z/nZ."""

    def __init__(self, n: int):
        if n < 2:
            raise ValueError("n must be >= 2")
        self.n = n

    def __repr__(self):
        return f"Z/{self.n}Z"

    def add(self, a: int, b: int) -> int:
        return (a + b) % self.n

    def sub(self, a: int, b: int) -> int:
        return (a - b) % self.n

    def mul(self, a: int, b: int) -> int:
        return (a * b) % self.n

    def neg(self, a: int) -> int:
        return (-a) % self.n

    def elements(self):
        return range(self.n)

    def is_unit(self, a: int) -> bool:
        return gcd(a, self.n) == 1

    def units(self) -> list[int]:
        return [a for a in range(self.n) if gcd(a, self.n) == 1]

    def unit_group_order(self) -> int:
        return len(self.units())


@dataclass(frozen=True)
class ZNAffine:
    """Affine map x -> a*x + b on Z/nZ."""

    n: int
    a: int = 1
    b: int = 0

    def __post_init__(self):
        if self.n < 2:
            raise ValueError("n must be >= 2")
        object.__setattr__(self, "a", self.a % self.n)
        object.__setattr__(self, "b", self.b % self.n)

    def apply(self, x: int) -> int:
        return (self.a * x + self.b) % self.n

    def compose(self, other: ZNAffine) -> ZNAffine:
        if self.n != other.n:
            raise ValueError("modulus mismatch")
        return ZNAffine(
            self.n,
            self.a * other.a,
            self.a * other.b + self.b,
        )

    def iterates(self, x: int, k: int) -> list[int]:
        out = []
        for _ in range(k):
            out.append(x)
            x = self.apply(x)
        return out

    def cycle(self, x: int) -> list[int]:
        seen = []
        cur = x
        while cur not in seen:
            seen.append(cur)
            cur = self.apply(cur)
        return seen


def five_element_maps() -> dict[str, ZNAffine]:
    """The two cyclic maps on the five-element order.

    Identify 0,1,2,3,4 with 木,火,土,金,水.  Then generation (生) is
    i -> i+1 and conquest (克) is i -> i+2 modulo 5.
    """
    return {
        "sheng": ZNAffine(5, 1, 1),
        "ke": ZNAffine(5, 1, 2),
    }


def sexagenary_ring() -> CyclicRing:
    """The 60-cycle ring Z/60Z."""
    return CyclicRing(60)


def quotient_map(n: int, m: int):
    """Map Z/nZ -> Z/mZ when m divides n."""
    if n < 1 or m <= 0 or n % m:
        raise ValueError("m must divide n")
    return lambda x: x % m

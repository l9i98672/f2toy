"""Finite F2 layer.

States live in V = F2^d.  Maps are represented by the images of the standard
basis.  The default d=6 reproduces the six-coordinate toy of the earlier
discussion (coordinates x1..x6 in bit positions 0..5).
"""

from __future__ import annotations

from dataclasses import dataclass


def _all_ones(d: int) -> int:
    return (1 << d) - 1


@dataclass(frozen=True)
class LinearMap:
    """An F2-linear endomorphism of F2^d.

    ``images[j]`` is the image of the basis vector ``1 << j``.
    """

    images: tuple[int, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "images", tuple(int(v) for v in self.images))

    @property
    def d(self) -> int:
        return len(self.images)

    def apply(self, x: int) -> int:
        out = 0
        for j in range(self.d):
            if (x >> j) & 1:
                out ^= self.images[j]
        return out

    def compose(self, other: "LinearMap") -> "LinearMap":
        """Return ``self ∘ other`` (apply ``other`` first)."""
        if self.d != other.d:
            raise ValueError("dimension mismatch")
        return LinearMap(tuple(self.apply(im) for im in other.images))

    def __matmul__(self, other: "LinearMap") -> "LinearMap":
        return self.compose(other)

    @classmethod
    def identity(cls, d: int) -> "LinearMap":
        return cls(tuple(1 << j for j in range(d)))

    @classmethod
    def reversal(cls, d: int = 6) -> "LinearMap":
        """x_i -> x_{d+1-i} (coordinates are bit positions 0..d-1)."""
        return cls(tuple(1 << (d - 1 - j) for j in range(d)))

    @classmethod
    def mu(cls, d: int = 6) -> "LinearMap":
        """The copy map (x1,...,x6) -> (x2,x3,x4,x3,x4,x5).

        Coordinates are read in the order x1..x6; bit 0 is x1.
        Only defined for d=6 in this toy.
        """
        if d != 6:
            raise ValueError("mu is defined for d=6")

        def img(x: int) -> int:
            b = [(x >> i) & 1 for i in range(6)]
            out = (b[1], b[2], b[3], b[2], b[3], b[4])
            return sum(v << i for i, v in enumerate(out))

        return cls(tuple(img(1 << j) for j in range(6)))

    @classmethod
    def from_rows(cls, rows: list[int], d: int | None = None) -> "LinearMap":
        if d is None:
            d = len(rows)
        images = []
        for j in range(d):
            v = 0
            for i in range(d):
                if (rows[i] >> j) & 1:
                    v |= 1 << i
            images.append(v)
        return cls(tuple(images))

    def rows(self) -> list[int]:
        d = self.d
        rows = [0] * d
        for j, im in enumerate(self.images):
            for i in range(d):
                if (im >> i) & 1:
                    rows[i] |= 1 << j
        return rows

    def rank(self) -> int:
        _, pivots = _rref(self.rows(), self.d)
        return len(pivots)

    def kernel_basis(self) -> list[int]:
        return _nullspace_from_rows(self.rows(), self.d)

    def image_size(self) -> int:
        return 1 << self.rank()

    def is_invertible(self) -> bool:
        return self.rank() == self.d

    def is_idempotent(self) -> bool:
        return self.compose(self) == self

    def fixed_point_count(self) -> int:
        images = tuple(im ^ (1 << j) for j, im in enumerate(self.images))
        res = solve_linear(images, 0, self.d)
        if res is None:
            return 0
        _, basis = res
        return 1 << len(basis)

    def fixed_points(self) -> list[int]:
        images = tuple(im ^ (1 << j) for j, im in enumerate(self.images))
        res = solve_linear(images, 0, self.d)
        if res is None:
            return []
        x0, basis = res
        sols = [x0]
        for v in basis:
            sols += [s ^ v for s in sols]
        return sorted(sols)

    def is_equal(self, other: "LinearMap") -> bool:
        return self.images == other.images


@dataclass(frozen=True)
class AffineMap:
    """x -> linear(x) XOR shift."""

    linear: LinearMap
    shift: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "shift", int(self.shift))

    @property
    def d(self) -> int:
        return self.linear.d

    def apply(self, x: int) -> int:
        return self.linear.apply(x) ^ self.shift

    def compose(self, other: "AffineMap") -> "AffineMap":
        return AffineMap(
            self.linear.compose(other.linear),
            self.linear.apply(other.shift) ^ self.shift,
        )

    def __matmul__(self, other: "AffineMap") -> "AffineMap":
        return self.compose(other)

    @classmethod
    def translation(cls, d: int, shift: int) -> "AffineMap":
        return cls(LinearMap.identity(d), shift)


def _rref(rows: list[int], d: int) -> tuple[list[int], list[int]]:
    rows = list(rows)
    pivots: list[int] = []
    r = 0
    for c in range(d):
        pivot = None
        for i in range(r, len(rows)):
            if (rows[i] >> c) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= rows[r]
        pivots.append(c)
        r += 1
        if r == len(rows):
            break
    return rows, pivots


def _nullspace_from_rows(rows: list[int], d: int) -> list[int]:
    rows_r, pivots = _rref(rows, d)
    free = [c for c in range(d) if c not in pivots]
    basis = []
    for f in free:
        x = 1 << f
        for i, pc in enumerate(pivots):
            if (rows_r[i] >> f) & 1:
                x |= 1 << pc
        basis.append(x)
    return basis


def solve_linear(images: tuple[int, ...], rhs: int, d: int | None = None):
    """Solve sum_j x_j images[j] = rhs over F2.

    Returns ``(particular_solution, kernel_basis)`` or ``None`` if no solution.
    """
    if d is None:
        d = len(images)
    rows = [0] * d
    for j, im in enumerate(images):
        for i in range(d):
            if (im >> i) & 1:
                rows[i] |= 1 << j
    rhs_bits = [(rhs >> i) & 1 for i in range(d)]
    r = 0
    pivots: list[int] = []
    for c in range(d):
        pivot = None
        for i in range(r, d):
            if (rows[i] >> c) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        rhs_bits[r], rhs_bits[pivot] = rhs_bits[pivot], rhs_bits[r]
        for i in range(d):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= rows[r]
                rhs_bits[i] ^= rhs_bits[r]
        pivots.append(c)
        r += 1
    for i in range(r, d):
        if rhs_bits[i]:
            return None
    x0 = 0
    for i, pc in enumerate(pivots):
        if rhs_bits[i]:
            x0 |= 1 << pc
    free = [c for c in range(d) if c not in pivots]
    basis: list[int] = []
    for f in free:
        x = 1 << f
        for i, pc in enumerate(pivots):
            if (rows[i] >> f) & 1:
                x |= 1 << pc
        basis.append(x)
    return x0, basis


def affine_fixed_points(aff: AffineMap) -> list[int]:
    """All fixed points of an affine map."""
    d = aff.d
    images = tuple(im ^ (1 << j) for j, im in enumerate(aff.linear.images))
    res = solve_linear(images, aff.shift, d)
    if res is None:
        return []
    x0, basis = res
    sols = [x0]
    for v in basis:
        sols += [s ^ v for s in sols]
    return sorted(sols)


def affine_fixed_point_count(aff: AffineMap) -> int:
    d = aff.d
    images = tuple(im ^ (1 << j) for j, im in enumerate(aff.linear.images))
    res = solve_linear(images, aff.shift, d)
    if res is None:
        return 0
    _, basis = res
    return 1 << len(basis)


def generated_linear_monoid(
    generators: list[LinearMap], limit: int = 1_000_000
) -> list[LinearMap]:
    """Closure of the generators under composition (a finite monoid)."""
    if not generators:
        return []
    d = generators[0].d
    identity = LinearMap.identity(d)
    seen = {identity}
    stack = [identity]
    while stack:
        cur = stack.pop()
        for g in generators:
            nxt = g.compose(cur)
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
                if len(seen) > limit:
                    raise RuntimeError("monoid closure exceeds limit")
    return sorted(seen, key=lambda m: m.images)


def affine_monoid(
    d: int = 6,
    linear_monoid: list[LinearMap] | None = None,
) -> list[AffineMap]:
    """The affine monoid generated by all translations and the given linear part."""
    if linear_monoid is None:
        gens = [LinearMap.reversal(d)]
        if d == 6:
            gens.append(LinearMap.mu(d))
        linear_monoid = generated_linear_monoid(gens)
    return [
        AffineMap(A, b)
        for A in linear_monoid
        for b in range(1 << d)
    ]


def generated_affine_monoid(
    generators: list[AffineMap], limit: int = 1_000_000
) -> list[AffineMap]:
    """Closure of affine generators under composition (a finite monoid)."""
    if not generators:
        return []
    d = generators[0].d
    identity = AffineMap(LinearMap.identity(d), 0)
    seen = {identity}
    stack = [identity]
    while stack:
        cur = stack.pop()
        for g in generators:
            nxt = g.compose(cur)
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
                if len(seen) > limit:
                    raise RuntimeError("affine monoid closure exceeds limit")
    return sorted(seen, key=lambda m: (m.linear.images, m.shift))


def describe_finite_layer(d: int = 6) -> dict:
    """Compute a compact dictionary of invariants of the finite layer."""
    ident = LinearMap.identity(d)
    rho = LinearMap.reversal(d)
    mu = LinearMap.mu(d) if d == 6 else None
    gens = [rho] + ([mu] if mu is not None else [])
    linear = generated_linear_monoid(gens)
    all_ones = _all_ones(d)
    complement = AffineMap(ident, all_ones)
    result = {
        "d": d,
        "state_count": 1 << d,
        "linear_monoid_size": len(linear),
        "affine_monoid_size": len(linear) * (1 << d),
        "linear_monoid": [m.images for m in linear],
        "rho_squared_is_id": rho.compose(rho) == ident,
        "rho_fixed_points": rho.fixed_point_count(),
        "complement_fixed_points": affine_fixed_point_count(complement),
        "complement_rho_fixed_points": affine_fixed_point_count(
            AffineMap(rho, all_ones)
        ),
        "idempotents": [
            m.images for m in linear if m.is_idempotent()
        ],
        "invertibles": [
            m.images for m in linear if m.is_invertible()
        ],
    }
    if mu is None:
        result.update(
            {
                "mu_available": False,
                "mu_rank": None,
                "mu_kernel_dim": None,
                "mu_kernel_basis": None,
                "mu_image_size": None,
                "mu_fixed_points": None,
            }
        )
    else:
        result.update(
            {
                "mu_available": True,
                "mu_rank": mu.rank(),
                "mu_kernel_dim": len(mu.kernel_basis()),
                "mu_kernel_basis": mu.kernel_basis(),
                "mu_image_size": mu.image_size(),
                "mu_fixed_points": mu.fixed_point_count(),
            }
        )
    return result

"""A minimal filtered phi-module layer.

This is deliberately small and honest about its restrictions.

Two computable classes are provided:

1. ``QpFilteredPhiModule``: filtered phi-modules over Q_p (K = K_0 = Q_p,
   phi Q_p-linear) where phi is diagonal in the standard basis with
   **pairwise distinct eigenvalues** (slopes may repeat).  The filtration is
   an arbitrary rational flag.  Weak admissibility is checked exhaustively
   over all phi-stable subspaces; for a diagonalizable operator with distinct
   eigenvalues these are exactly the coordinate subspaces.

2. ``RankOneUnramifiedFilteredPhiModule``: rank-one filtered phi-modules over
   an unramified extension K/Q_2 of degree d (K = K_0, phi(x) = c * sigma(x))
   with a one-step filtration.  Weak admissibility is equivalent to
   weight = v_2(c); this is proved in NOTES.md.

This is not full p-adic Hodge theory: general semilinear phi over ramified K,
general filtrations over K, admissible representations and period rings are
not implemented.
"""

from __future__ import annotations

import math
from fractions import Fraction

from .lift2 import Z2Element, Z2Extension


def vp_fraction(x, p: int = 2) -> int:
    """p-adic valuation v_p(x) of a nonzero rational x."""
    if p < 2:
        raise ValueError("p must be >= 2")
    x = Fraction(x)
    if x == 0:
        raise ZeroDivisionError("v_p(0) is not finite")
    n, d = abs(x.numerator), x.denominator
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    while d % p == 0:
        d //= p
        v -= 1
    return v


def _rank(rows) -> int:
    """Rank of a list of rational row vectors (Gaussian elimination)."""
    rows = [
        [Fraction(x) for x in row]
        for row in rows
        if any(Fraction(x) != 0 for x in row)
    ]
    if not rows:
        return 0
    n = len(rows[0])
    r = 0
    for c in range(n):
        pivot = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        r += 1
        if r == len(rows):
            break
    return r


def _mat_mul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[Fraction(0) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            if A[i][t]:
                for j in range(m):
                    out[i][j] += A[i][t] * B[t][j]
    return out


def _mat_inv(A):
    n = len(A)
    M = [
        [Fraction(A[i][j]) for j in range(n)]
        + [Fraction(1 if i == j else 0) for j in range(n)]
        for i in range(n)
    ]
    r = 0
    for c in range(n):
        pivot = next((i for i in range(r, n) if M[i][c] != 0), None)
        if pivot is None:
            raise ValueError("matrix is singular")
        M[r], M[pivot] = M[pivot], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return [row[n:] for row in M]


def _nullspace(M):
    rows = [[Fraction(x) for x in row] for row in M]
    if not rows:
        return []
    n = len(rows[0])
    r = 0
    pivots: list[int] = []
    for c in range(n):
        pivot = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        pivots.append(c)
        r += 1
        if r == len(rows):
            break
    free = [c for c in range(n) if c not in pivots]
    basis = []
    for f in free:
        v = [Fraction(0)] * n
        v[f] = Fraction(1)
        for i, pc in enumerate(pivots):
            v[pc] = -rows[i][f]
        basis.append(v)
    return basis


def _charpoly(A):
    """Characteristic polynomial (high-to-low coefficients) over Q."""
    n = len(A)
    B = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    coeffs = [Fraction(1)]
    for k in range(1, n + 1):
        AB = _mat_mul(A, B)
        c = -sum((AB[i][i] for i in range(n)), Fraction(0)) / k
        coeffs.append(c)
        B = [
            [AB[i][j] + (c if i == j else 0) for j in range(n)]
            for i in range(n)
        ]
    return coeffs


def _poly_eval(coeffs, x: Fraction) -> Fraction:
    out = Fraction(0)
    for c in coeffs:
        out = out * x + c
    return out


def _integer(value, name: str) -> int:
    """Coerce an integer-like value, rejecting silent truncation."""
    try:
        out = int(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if out != value:
        raise ValueError(f"{name} must be an integer")
    return out


def _divisors(n: int) -> list[int]:
    out = []
    i = 1
    while i * i <= n:
        if n % i == 0:
            out.append(i)
            if i * i != n:
                out.append(n // i)
        i += 1
    return sorted(out)


def _rational_roots(coeffs) -> list[Fraction]:
    """Distinct rational roots of a polynomial with rational coefficients."""
    coeffs = [Fraction(c) for c in coeffs]
    while len(coeffs) > 1 and coeffs[0] == 0:
        coeffs = coeffs[1:]
    if len(coeffs) <= 1:
        return []
    lcm = 1
    for c in coeffs:
        lcm = math.lcm(lcm, c.denominator)
    ints = [int(c * lcm) for c in coeffs]
    g = 0
    for v in ints:
        g = math.gcd(g, abs(v))
    if g:
        ints = [v // g for v in ints]
    if ints[0] < 0:
        ints = [-v for v in ints]
    roots: list[Fraction] = []
    # zero roots
    stripped = ints[:]
    while len(stripped) > 1 and stripped[-1] == 0:
        roots.append(Fraction(0))
        stripped.pop()
    if len(stripped) <= 1:
        return sorted(set(roots))
    const = abs(stripped[-1])
    lead = abs(stripped[0])
    for p in _divisors(const):
        for q in _divisors(lead):
            if math.gcd(p, q) != 1:
                continue
            for sign in (1, -1):
                r = Fraction(sign * p, q)
                if _poly_eval(coeffs, r) == 0 and r not in roots:
                    roots.append(r)
    return sorted(set(roots))


class QpFilteredPhiModule:
    """Filtered phi-module over Q_p with diagonal phi and distinct eigenvalues.

    ``phi_entries`` are the diagonal entries of phi in the standard basis;
    they must be pairwise distinct (their p-adic valuations need not be).
    ``filtration`` maps an integer level i to a basis (list of row vectors) of
    Fil^i D.  Levels supplied must be consecutive; below the lowest level the
    filtration defaults to D, above the highest to 0.

    The class checks weak admissibility:
    t_H(D') <= t_N(D') for every phi-stable subspace D', with equality for D.
    """

    def __init__(self, phi_entries, filtration: dict[int, list[list]], p: int = 2):
        self.p = p
        self.phi = [Fraction(c) for c in phi_entries]
        if not self.phi or any(c == 0 for c in self.phi):
            raise ValueError("phi entries must be nonzero")
        self.n = len(self.phi)
        if len(set(self.phi)) != self.n:
            raise ValueError(
                "this toy implementation requires pairwise distinct eigenvalues"
            )
        self.slopes = [vp_fraction(c, p) for c in self.phi]
        if not filtration:
            raise ValueError("filtration must not be empty")
        self.fil = {}
        for level, rows in filtration.items():
            lev = _integer(level, "filtration level")
            self.fil[lev] = [[Fraction(x) for x in row] for row in rows]
        levels = sorted(self.fil)
        if levels != list(range(levels[0], levels[-1] + 1)):
            raise ValueError("filtration levels must be consecutive")
        for level in levels:
            for row in self.fil[level]:
                if len(row) != self.n:
                    raise ValueError("filtration row has wrong length")
        for level in range(levels[0], levels[-1]):
            if _rank(self.fil[level] + self.fil[level + 1]) != _rank(
                self.fil[level]
            ):
                raise ValueError("filtration must be decreasing")
        self._min, self._max = levels[0], levels[-1]
        self._identity = [
            [Fraction(1 if i == j else 0) for j in range(self.n)]
            for i in range(self.n)
        ]
        # Cache filtration dimensions: they are independent of the tested
        # coordinate subspace and would otherwise be recomputed for every one
        # of the 2^n subsets in weakly_admissible().
        self._fil_dims = {
            i: _rank(self._fil_basis(i))
            for i in range(self._min - 1, self._max + 2)
        }

    @classmethod
    def rank_one(cls, entry, weight: int, p: int = 2):
        """Rank-one module: phi = entry, Fil^weight = D, Fil^(weight+1) = 0."""
        return cls([entry], {weight: [[1]]}, p=p)

    @classmethod
    def from_matrix(cls, matrix, filtration: dict[int, list[list]], p: int = 2):
        """Build from a matrix diagonalizable over Q with distinct rational eigenvalues.

        The matrix is given in the standard basis.  Eigenvalues are found as
        rational roots of the characteristic polynomial; the filtration is
        transformed to the eigenbasis.  Matrices with repeated or irrational
        eigenvalues are rejected (NotImplementedError).
        """
        A = [[Fraction(x) for x in row] for row in matrix]
        n = len(A)
        if n == 0 or any(len(row) != n for row in A):
            raise ValueError("matrix must be nonempty square")
        roots = _rational_roots(_charpoly(A))
        if len(roots) != n or len(set(roots)) != n:
            raise NotImplementedError(
                "from_matrix currently needs n distinct rational eigenvalues"
            )
        # rows of E are eigenvectors, in the same order as sorted roots
        E = []
        for lam in roots:
            M = [
                [A[i][j] - (lam if i == j else 0) for j in range(n)]
                for i in range(n)
            ]
            ns = _nullspace(M)
            if len(ns) != 1:
                raise NotImplementedError("eigenvector is not unique")
            E.append(ns[0])
        E_inv = _mat_inv(E)  # raises if not independent
        new_filtration: dict[int, list[list[Fraction]]] = {}
        for level, rows in filtration.items():
            new_rows: list[list[Fraction]] = []
            for row in rows:
                if len(row) != n:
                    raise ValueError("filtration row has wrong length")
                r = [Fraction(x) for x in row]
                # row vector in new basis = r * E^{-1}
                new_rows.append(
                    [
                        sum((r[k] * E_inv[k][j] for k in range(n)), Fraction(0))
                        for j in range(n)
                    ]
                )
            new_filtration[level] = new_rows
        return cls(roots, new_filtration, p=p)

    def _fil_basis(self, level: int) -> list[list[Fraction]]:
        if level < self._min:
            return self._identity
        if level > self._max:
            return []
        return self.fil[level]

    def _fil_dim(self, level: int) -> int:
        return self._fil_dims.get(level, _rank(self._fil_basis(level)))

    def _hodge_trace(self, basis: list[list[Fraction]]) -> Fraction:
        if not basis:
            return Fraction(0)
        rW = _rank(basis)
        total = Fraction(0)
        for i in range(self._min - 1, self._max + 1):
            b_i = self._fil_basis(i)
            b_next = self._fil_basis(i + 1)
            d_i = rW + self._fil_dims[i] - _rank(basis + b_i)
            d_next = rW + self._fil_dims[i + 1] - _rank(basis + b_next)
            total += i * (d_i - d_next)
        return total

    def t_H(self) -> Fraction:
        return self._hodge_trace(self._identity)

    def t_N(self) -> Fraction:
        return Fraction(sum(self.slopes))

    def twist(self, lam) -> "QpFilteredPhiModule":
        """Twist by a rational scalar lambda (with its p-adic valuation).

        phi' = lambda * phi, and filtration levels are shifted up by
        w = v_p(lambda): Fil'^i = Fil^(i-w).  Weak admissibility is invariant;
        t_H and t_N of every subspace both increase by w * dimension.
        """
        lam = Fraction(lam)
        if lam == 0:
            raise ValueError("twist scalar must be nonzero")
        w = vp_fraction(lam, self.p)
        return QpFilteredPhiModule(
            [c * lam for c in self.phi],
            {level + w: rows for level, rows in self.fil.items()},
            p=self.p,
        )

    def weakly_admissible(self) -> bool:
        if self.t_H() != self.t_N():
            return False
        for mask in range(1 << self.n):
            rows = [
                self._identity[i] for i in range(self.n) if (mask >> i) & 1
            ]
            tH = self._hodge_trace(rows)
            tN = Fraction(sum(self.slopes[i] for i in range(self.n) if (mask >> i) & 1))
            if tH > tN:
                return False
        return True


class RankOneUnramifiedFilteredPhiModule:
    """Rank-one filtered phi-module over an unramified K/Q_2.

    D = K (one-dimensional over K = K_0), phi(x) = c * sigma(x), with a
    one-step filtration: Fil^w = D, Fil^(w+1) = 0.  ``c`` is a nonzero element
    of the truncated integer ring R_k; its valuation must be < k to be known.
    """

    def __init__(self, ring: Z2Extension, c: Z2Element, weight: int):
        if c.ring is not ring:
            raise TypeError("c belongs to a different ring")
        if all(coef == 0 for coef in c.c):
            raise ValueError("c is 0 mod 2^k; increase precision or change c")
        self.ring = ring
        self.c = c
        self.weight = _integer(weight, "weight")

    def _v2(self, n: int) -> int:
        n = abs(int(n))
        if n == 0:
            return self.ring.precision
        v = 0
        while n % 2 == 0:
            n //= 2
            v += 1
        return v

    def determinant_valuation(self) -> int:
        """v_2(det phi) = v_2(c) for rank one."""
        return min(self._v2(coef) for coef in self.c.c)

    def t_H(self) -> int:
        return self.weight

    def t_N(self) -> int:
        return self.determinant_valuation()

    def weakly_admissible(self) -> bool:
        return self.t_H() == self.t_N()

    def phi(self, x: Z2Element) -> Z2Element:
        """Apply phi(x) = c * sigma(x) to an element of the truncated ring."""
        return self.ring.mul(self.c, self.ring.frobenius(x))

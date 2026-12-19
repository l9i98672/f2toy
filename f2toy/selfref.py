"""A finite cost model for self-reference.

This is a soft, operational model rather than a semantic theory of truth:

* a system is a finite directed graph of definitions/references;
* each reference edge has a nonnegative rational cost and a polarity
  (positive or negative);
* a self-reference is a directed simple cycle;
* an odd number of negative edges in a cycle marks it as paradoxical
  (effective cost = infinity);
* the degree of self-reference of the system is the maximum effective cost
  over its simple cycles (0 if acyclic);
* a system is acceptable at threshold theta when degree < theta.

Costs can encode whatever the modeler wants: cycle length, nesting depth,
number of unguarded steps, etc.  Guarded (decreasing-recursion) references
can be given cost 0; unguarded ones default to 1.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Reference:
    """One reference edge u -> target."""

    target: str
    cost: Fraction = Fraction(1)
    negative: bool = False

    def __post_init__(self):
        object.__setattr__(self, "target", str(self.target))
        object.__setattr__(self, "cost", Fraction(self.cost))
        object.__setattr__(self, "negative", bool(self.negative))
        if self.cost < 0:
            raise ValueError("reference cost must be nonnegative")


@dataclass(frozen=True)
class Cycle:
    """A directed simple cycle and its self-reference cost."""

    nodes: tuple[str, ...]
    weight: Fraction
    odd_negative: bool

    @property
    def effective_cost(self) -> Fraction | None:
        """None denotes infinity (a paradoxical negative-odd cycle)."""
        return None if self.odd_negative else self.weight


class SelfReferenceGraph:
    """Finite reference graph with self-reference degree and acceptance."""

    def __init__(
        self,
        nodes,
        edges: dict[str, list[Reference]],
        cycle_limit: int | None = 10_000,
    ):
        if cycle_limit is not None and cycle_limit < 0:
            raise ValueError("cycle_limit must be nonnegative or None")
        self.cycle_limit = cycle_limit
        self.nodes = tuple(nodes)
        if len(set(self.nodes)) != len(self.nodes):
            raise ValueError("nodes must be unique")
        node_set = set(self.nodes)
        self.edges: dict[str, tuple[Reference, ...]] = {}
        for source in self.nodes:
            refs = tuple(edges.get(source, ()))
            seen_targets = set()
            for ref in refs:
                if not isinstance(ref, Reference):
                    raise TypeError("edges must contain Reference objects")
                if ref.target not in node_set:
                    raise ValueError(f"unknown target {ref.target!r}")
                if ref.target in seen_targets:
                    raise ValueError("at most one edge per ordered pair")
                seen_targets.add(ref.target)
            self.edges[source] = refs
        unknown = set(edges) - node_set
        if unknown:
            raise ValueError(f"edges refer to unknown sources: {sorted(unknown)}")
        self._adj = {
            u: {ref.target: ref for ref in self.edges[u]} for u in self.nodes
        }
        self._cycles: list[Cycle] | None = None
        self._odd_negative: bool | None = None
        self._acyclic: bool | None = None
        self._sccs: list[tuple[str, ...]] | None = None
        self._degree_done = False
        self._degree_cache: Fraction | None = None

    @staticmethod
    def _canonical_cycle(path: list[str]) -> tuple[str, ...]:
        rotations = [
            tuple(path[i:] + path[:i]) for i in range(len(path))
        ]
        return min(rotations)

    def cycles(self) -> list[Cycle]:
        """All directed simple cycles, deduplicated up to rotation."""
        if self._cycles is not None:
            return self._cycles
        if self.is_acyclic():
            self._cycles = []
            return self._cycles
        found: set[tuple[str, ...]] = set()

        def dfs(
            start: str,
            current: str,
            path: list[str],
            visited: set[str],
            allowed: set[str],
        ):
            for ref in self.edges[current]:
                nxt = ref.target
                if nxt not in allowed:
                    continue
                if nxt == start:
                    found.add(self._canonical_cycle(path))
                    if (
                        self.cycle_limit is not None
                        and len(found) > self.cycle_limit
                    ):
                        raise RuntimeError(
                            "simple-cycle limit exceeded; raise cycle_limit "
                            "or set it to None"
                        )
                elif nxt not in visited:
                    visited.add(nxt)
                    path.append(nxt)
                    dfs(start, nxt, path, visited, allowed)
                    path.pop()
                    visited.remove(nxt)

        # Every simple cycle lies in one strongly connected component, so
        # restrict DFS to SCCs.  This also avoids exploring exponentially many
        # acyclic paths that leave an SCC and never return.
        for comp in self.strongly_connected_components():
            allowed = set(comp)
            if len(comp) == 1:
                only = comp[0]
                if not any(ref.target == only for ref in self.edges[only]):
                    continue
            for start in comp:
                dfs(start, start, [start], {start}, allowed)
        out: list[Cycle] = []
        for cyc in sorted(found):
            weight = Fraction(0)
            negative_parity = False
            for i, u in enumerate(cyc):
                v = cyc[(i + 1) % len(cyc)]
                ref = self._adj[u][v]
                weight += ref.cost
                negative_parity ^= ref.negative
            out.append(Cycle(cyc, weight, negative_parity))
        out.sort(key=lambda c: (c.nodes, c.weight, c.odd_negative))
        self._cycles = out
        return out

    def strongly_connected_components(self) -> list[tuple[str, ...]]:
        """SCCs via iterative Kosaraju; cached and deterministically sorted."""
        if self._sccs is not None:
            return list(self._sccs)
        adj = {u: [ref.target for ref in self.edges[u]] for u in self.nodes}
        rev: dict[str, list[str]] = {u: [] for u in self.nodes}
        for u in self.nodes:
            for v in adj[u]:
                rev[v].append(u)
        visited: set[str] = set()
        order: list[str] = []
        for start in self.nodes:
            if start in visited:
                continue
            visited.add(start)
            dfs_stack = [(start, 0)]
            while dfs_stack:
                u, idx = dfs_stack[-1]
                if idx < len(adj[u]):
                    v = adj[u][idx]
                    dfs_stack[-1] = (u, idx + 1)
                    if v not in visited:
                        visited.add(v)
                        dfs_stack.append((v, 0))
                else:
                    order.append(u)
                    dfs_stack.pop()
        visited.clear()
        comps: list[tuple[str, ...]] = []
        for start in reversed(order):
            if start in visited:
                continue
            comp: list[str] = []
            comp_stack = [start]
            visited.add(start)
            while comp_stack:
                u = comp_stack.pop()
                comp.append(u)
                for v in rev[u]:
                    if v not in visited:
                        visited.add(v)
                        comp_stack.append(v)
            comps.append(tuple(sorted(comp)))
        comps.sort()
        self._sccs = comps
        return list(comps)

    def is_acyclic(self) -> bool:
        """Kahn topological test; linear time, cached."""
        if self._acyclic is not None:
            return self._acyclic
        indeg = {v: 0 for v in self.nodes}
        for u in self.nodes:
            for ref in self.edges[u]:
                indeg[ref.target] += 1
        queue = deque(v for v in self.nodes if indeg[v] == 0)
        visited = 0
        while queue:
            u = queue.popleft()
            visited += 1
            for ref in self.edges[u]:
                indeg[ref.target] -= 1
                if indeg[ref.target] == 0:
                    queue.append(ref.target)
        self._acyclic = visited == len(self.nodes)
        return self._acyclic

    def degree(self) -> Fraction | None:
        """Maximum effective cycle cost; None denotes infinity.

        An acyclic graph has degree 0.  A paradox (negative-odd cycle) makes
        the degree infinite.
        """
        if self._degree_done:
            return self._degree_cache
        if self.is_acyclic():
            self._degree_done = True
            self._degree_cache = Fraction(0)
            return self._degree_cache
        # Detect paradoxes by the parity double cover before paying for
        # simple-cycle enumeration (which can be exponential).
        if self._odd_negative is None:
            self.odd_negative_cycle_exists()
        if self._odd_negative:
            self._degree_done = True
            self._degree_cache = None
            return None
        cycles = self.cycles()
        if not cycles:
            result = Fraction(0)
        else:
            values = [c.effective_cost for c in cycles]
            result = max(
                (value for value in values if value is not None),
                default=Fraction(0),
            )
        self._degree_done = True
        self._degree_cache = result
        return result

    def odd_negative_cycle_exists(self) -> bool:
        """Detect a negative-odd cycle via the parity double cover.

        Vertices of the cover are (v, parity).  An edge u -> v with negative
        flag e lifts to (u,p) -> (v,p XOR e).  A negative-odd cycle through v
        exists iff (v,0) can reach (v,1).  This avoids enumerating all cycles.
        """
        if self._odd_negative is not None:
            return self._odd_negative
        if self.is_acyclic():
            self._odd_negative = False
            return False
        for start in self.nodes:
            queue = deque([(start, False)])
            seen = {(start, False)}
            while queue:
                u, parity = queue.popleft()
                for ref in self.edges[u]:
                    nxt = (ref.target, parity ^ ref.negative)
                    if nxt == (start, True):
                        self._odd_negative = True
                        return True
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append(nxt)
        self._odd_negative = False
        return False

    def acceptable(self, threshold) -> bool:
        """Accept iff degree < threshold (strict)."""
        threshold = Fraction(threshold)
        deg = self.degree()
        if deg is None:
            return False
        return deg < threshold

    def profile(self) -> list[Cycle]:
        return list(self.cycles())

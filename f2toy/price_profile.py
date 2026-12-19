"""Price-family profiles of a TensorGraph: what prices can and cannot see.

The scalar total price of a :class:`~f2toy.tensor_graph.TensorGraph` is not a
graph invariant.  This module computes several natural "price families" on
small graphs, all from the cached data of a ``TensorGraph``:

* :func:`price_multiset` -- the sorted multiset of per-index prices;
* :func:`subset_price_multiset` -- total prices of all subsets of indices;
* :func:`cut_capacity` / :func:`cut_capacity_spectrum` -- capacities of
  nontrivial bipartitions, using ``bits`` as capacities (the cut function of
  :mod:`f2toy.layout`, not the geometric prices);
* :func:`induced_price` / :func:`induced_price_profile` /
  :func:`induced_price_multiset` -- total prices of induced subgraphs, the
  profile being the only labelled object here;
* :func:`connected_price_multiset` -- induced prices of the vertex subsets
  whose induced subgraph is connected via two-party indices.

Every "multiset" function returns a sorted tuple of floats, so it is invariant
under renaming vertices and indices.  The induced-price multiset and the
connected one are strictly stronger than the per-index price multiset on
small graphs, while the cut-capacity spectrum ignores the layout entirely.
None of them is a complete graph invariant: see ``docs/math/price-profile.md``
and ``PRICE_PROFILE_RESEARCH.md`` for the proved statements, the explicit
counterexamples and the boundaries.

All enumerations are exponential (in the number of vertices or indices) and
are meant for small toy graphs.  Floating-point sums use :func:`math.fsum`;
spectra are compared as exact tuples of floats, with no tolerance built in.
"""

from __future__ import annotations

import math
from collections.abc import Hashable, Iterable, Mapping
from itertools import combinations

from .tensor_graph import TensorGraph

__all__ = [
    "connected_price_multiset",
    "cut_capacity",
    "cut_capacity_spectrum",
    "induced_price",
    "induced_price_multiset",
    "induced_price_profile",
    "price_multiset",
    "subset_price_multiset",
]


def _first_unknown(unknown: set[Hashable]) -> Hashable:
    """Pick a deterministic representative of a mixed-type set of names."""
    return min(unknown, key=repr)


def price_multiset(graph: TensorGraph) -> tuple[float, ...]:
    """Sorted multiset of all per-index prices of ``graph``.

    Every index counts, including singleton, multi-party and zero-width ones;
    index names and parties are forgotten.  The tuple therefore determines the
    number of indices, the total price (its sum) and the distribution of the
    prices, but carries no adjacency information.  The path on four vertices
    and the three-leaf star with unit edges both give ``(1.0, 1.0, 1.0)``.
    """
    return tuple(sorted(graph.prices().values()))


def subset_price_multiset(graph: TensorGraph) -> tuple[float, ...]:
    """Sorted multiset of ``sum(prices[e] for e in chosen)`` over all subsets.

    The subsets range over the indices of ``graph`` (all of them: two-party,
    multi-party, singleton and zero-width alike); the empty subset contributes
    ``0.0``, so there are ``2**m`` entries for ``m = len(graph.indices)``.
    This is the "edge-subset price family" for the inherited layout.

    It is determined by :func:`price_multiset` alone, since the generating
    function is ``prod_e (1 + x**prices[e])``; no incidence information is
    used.  Cost and output size are exponential in ``m``.
    """
    prices = list(graph.prices().values())
    totals = [
        math.fsum(chosen)
        for size in range(len(prices) + 1)
        for chosen in combinations(prices, size)
    ]
    return tuple(sorted(totals))


def cut_capacity(graph: TensorGraph, side: Iterable[Hashable]) -> float:
    """Capacity of the bipartition ``(side, V - side)``.

    An index contributes its ``bits`` exactly when it has at least one party
    in ``side`` and at least one party outside.  This is the hypergraph cut
    function used by :mod:`f2toy.layout`: singleton indices and zero-width
    indices never contribute, while parallel indices add their widths.
    ``side`` is an iterable of vertex names (duplicates are ignored, a single
    name must be wrapped, e.g. ``[name]``); it must be a nonempty proper
    subset of the graph's vertices.  Unknown names raise ``KeyError`` and an
    empty or full side raises ``ValueError``.
    """
    vertices = set(graph.layout)
    chosen = set(side)
    unknown = chosen - vertices
    if unknown:
        raise KeyError(_first_unknown(unknown))
    if not chosen or chosen == vertices:
        raise ValueError("a cut needs a nonempty side and a nonempty complement")
    return _cut_capacity_of(graph, chosen)


def _cut_capacity_of(graph: TensorGraph, chosen: set[Hashable]) -> float:
    parts: list[float] = []
    for spec in graph.indices.values():
        if len(spec.parties) < 2 or spec.bits == 0.0:
            continue
        first_inside = spec.parties[0] in chosen
        if any((party in chosen) != first_inside for party in spec.parties[1:]):
            parts.append(spec.bits)
    return math.fsum(parts)


def cut_capacity_spectrum(graph: TensorGraph) -> tuple[float, ...]:
    """Sorted multiset of cut capacities over all unordered nontrivial cuts.

    Every bipartition ``{S, V - S}`` with both sides nonempty is counted once:
    the representatives are the subsets containing the first vertex of
    ``graph.layout``.  The result has ``2**(n - 1) - 1`` entries for
    ``n = len(graph.layout)`` vertices, and is empty for ``n < 2``.  It depends
    only on party sets and ``bits`` -- not on vertex positions -- and is
    invariant under renaming vertices and indices.

    Its smallest entry is the global minimum cut of :mod:`f2toy.layout`, its
    largest is the maximum cut, and for two-party indices the sum of all
    entries is ``2**(n - 2)`` times the total bit weight.  For a tree the
    multiset is exactly that of the nonempty subset sums of the edge widths,
    so the spectrum only sees the multiset of widths, not the tree shape.
    Cost is exponential in ``n``.
    """
    vertices = list(graph.layout)
    n = len(vertices)
    if n < 2:
        return ()
    root = vertices[0]
    rest = vertices[1:]
    values: list[float] = []
    # Exclude mask == (1 << (n - 1)) - 1, which would make S equal to V.
    for mask in range((1 << (n - 1)) - 1):
        chosen = {root}
        for i, vertex in enumerate(rest):
            if mask >> i & 1:
                chosen.add(vertex)
        values.append(_cut_capacity_of(graph, chosen))
    return tuple(sorted(values))


def induced_price(graph: TensorGraph, vertices: Iterable[Hashable]) -> float:
    """Total price of the subgraph of ``graph`` induced by ``vertices``.

    Sum of the cached prices of all indices whose parties all lie in the given
    vertex set; an index with a party outside contributes nothing.  The layout
    is inherited unchanged, so this is the total price of the induced
    ``TensorGraph``.  The empty set has price ``0.0``; unknown names raise
    ``KeyError``.
    """
    all_vertices = set(graph.layout)
    chosen = set(vertices)
    unknown = chosen - all_vertices
    if unknown:
        raise KeyError(_first_unknown(unknown))
    return _induced_price_of(graph, graph.prices(), chosen)


def _induced_price_of(
    graph: TensorGraph,
    prices: Mapping[Hashable, float],
    chosen: set[Hashable] | frozenset[Hashable],
) -> float:
    return math.fsum(
        prices[name]
        for name, spec in graph.indices.items()
        if all(party in chosen for party in spec.parties)
    )


def induced_price_profile(
    graph: TensorGraph,
) -> dict[frozenset[Hashable], float]:
    """Labelled induced-price profile: ``S -> induced_price(graph, S)``.

    Keys are ``frozenset`` instances of vertex names and every one of the
    ``2**n`` vertex subsets is present, including the empty set and the full
    set.  This is the only labelled object of the module: after a relabelling
    ``pi`` the key ``S`` becomes ``pi(S)`` with the same value.

    The labelled profile is strong.  Writing ``F(S)`` for the profile value
    and ``g(T)`` for the summed price of all indices whose party set is
    exactly ``T``, one has ``F(S) = sum_{T subset S} g(T)``, so Moebius
    inversion over the subset lattice recovers every ``g(T)``.  When every
    two-party index has positive price, ``F({u, v}) > 0`` exactly for adjacent
    pairs.  What is lost even here is the split among parallel indices sharing
    the same party set.  Sorting the values forgets the subsets and gives the
    much weaker :func:`induced_price_multiset`.
    """
    vertices = list(graph.layout)
    n = len(vertices)
    prices = graph.prices()
    profile: dict[frozenset[Hashable], float] = {}
    for mask in range(1 << n):
        chosen = frozenset(
            vertices[i] for i in range(n) if mask >> i & 1
        )
        profile[chosen] = _induced_price_of(graph, prices, chosen)
    return profile


def induced_price_multiset(graph: TensorGraph) -> tuple[float, ...]:
    """Sorted multiset of induced prices over all vertex subsets.

    Includes the empty subset (price ``0.0``), so there are ``2**n`` entries.
    This is the unlabelled version of :func:`induced_price_profile`: it is
    invariant under relabelling but loses the subsets.  It separates the path
    on four vertices from the three-leaf star, yet not every pair of
    non-isomorphic trees: see the explicit ten-vertex counterexample in the
    documentation.  Cost is exponential in ``n``.
    """
    return tuple(sorted(induced_price_profile(graph).values()))


def connected_price_multiset(graph: TensorGraph) -> tuple[float, ...]:
    """Sorted induced prices of all nonempty connected vertex subsets.

    Connectivity is that of ``TensorGraph.adjacency()``: paths use two-party
    indices only, so hyperedges do not connect vertices.  A single vertex is
    connected.  The price of a subset ``S`` is :func:`induced_price` (all
    indices whose parties lie wholly inside ``S``, hyperedges included), so
    for a unit-price tree on ``k`` vertices it equals ``k - 1``.  Empty for
    the empty graph; cost is exponential in ``n``.
    """
    vertices = list(graph.layout)
    n = len(vertices)
    if n == 0:
        return ()
    index = {vertex: i for i, vertex in enumerate(vertices)}
    neighbour_masks = [0] * n
    for vertex, adjacent in graph.adjacency().items():
        mask = 0
        for other in adjacent:
            mask |= 1 << index[other]
        neighbour_masks[index[vertex]] = mask

    prices = graph.prices()
    values: list[float] = []
    for subset_mask in range(1, 1 << n):
        start_bit = subset_mask & -subset_mask
        reached = start_bit
        frontier = start_bit
        while frontier:
            bit = frontier & -frontier
            frontier ^= bit
            new = neighbour_masks[bit.bit_length() - 1] & subset_mask & ~reached
            reached |= new
            frontier |= new
        if reached != subset_mask:
            continue
        chosen = frozenset(
            vertices[i] for i in range(n) if subset_mask >> i & 1
        )
        values.append(_induced_price_of(graph, prices, chosen))
    return tuple(sorted(values))

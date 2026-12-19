"""Minimum layout prices for TensorGraphs and their cut formulas.

All prices are the ones of :class:`f2toy.tensor_graph.TensorGraph`: an index
``e`` contributes ``1/2 * perimeter(conv(points of e)) * bits``, which for a
two-party index is ``distance * bits``.  Three exactly solvable cases live
here.

* Two-party indices, two fixed anchors at distance 1: the minimum total price
  is the minimum weighted source-sink cut (:func:`anchored_min_cut`).
* Indices of any arity, two fixed anchors at distance 1: the minimum is the
  minimum hypergraph source-sink cut, i.e. the least total ``bits`` of
  indices meeting both sides (:func:`anchored_hypergraph_min_cut`).
* Indices of any arity, no fixed anchors, only the point-set diameter is
  pinned to 1: the minimum is the minimum over all nontrivial cuts
  (:func:`global_min_cut`, :func:`minimum_diameter_price`).

The cuts are computed by Edmonds-Karp max-flow on a directed network;
hyperedges use the standard node-splitting gadget.  These are statements
about this toy price functional only; see ``docs/math/layout.md`` and
``LAYOUT_RESEARCH.md`` for the proofs, the boundaries and open questions.
"""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Hashable, Iterable, Sequence

from .tensor_graph import TensorGraph


def _binary_capacities(
    graph: TensorGraph,
) -> dict[frozenset[Hashable], float]:
    capacities: dict[frozenset[Hashable], float] = {}
    for name, spec in graph.indices.items():
        if len(spec.parties) > 2:
            raise ValueError(
                f"index {name!r} has {len(spec.parties)} parties; "
                "anchored min price handles only two-party indices"
            )
        if len(spec.parties) == 2 and spec.bits > 0:
            left, right = spec.parties
            key = frozenset((left, right))
            capacities[key] = capacities.get(key, 0.0) + spec.bits
    return capacities


def _max_flow(
    nodes: Sequence[Hashable],
    arcs: Iterable[tuple[Hashable, Hashable, float]],
    source: Hashable,
    sink: Hashable,
) -> tuple[float, frozenset[Hashable]]:
    """Edmonds-Karp on a directed network with nonnegative capacities.

    ``arcs`` lists directed arcs ``(tail, head, capacity)``; parallel arcs add
    their capacities.  Returns ``(maximum flow, source side of the residual
    minimum cut)``.  Every arc is assumed to start with nonnegative residual
    capacity; a reversed arc is grown as flow is pushed.
    """
    adjacency: dict[Hashable, set[Hashable]] = {v: set() for v in nodes}
    residual: dict[Hashable, dict[Hashable, float]] = {v: {} for v in nodes}
    for tail, head, capacity in arcs:
        adjacency[tail].add(head)
        adjacency[head].add(tail)
        residual[tail][head] = residual[tail].get(head, 0.0) + capacity

    flow = 0.0
    while True:
        parent: dict[Hashable, Hashable | None] = {source: None}
        queue: deque[Hashable] = deque([source])
        while queue and sink not in parent:
            current = queue.popleft()
            for nxt in adjacency[current]:
                if nxt not in parent and residual[current].get(nxt, 0.0) > 0:
                    parent[nxt] = current
                    queue.append(nxt)
        if sink not in parent:
            break
        bottleneck = float("inf")
        current = sink
        while current != source:
            previous = parent[current]
            assert previous is not None
            bottleneck = min(bottleneck, residual[previous][current])
            current = previous
        current = sink
        while current != source:
            previous = parent[current]
            assert previous is not None
            residual[previous][current] -= bottleneck
            residual[current][previous] = (
                residual[current].get(previous, 0.0) + bottleneck
            )
            current = previous
        flow += bottleneck

    reachable: set[Hashable] = {source}
    queue = deque([source])
    while queue:
        current = queue.popleft()
        for nxt in adjacency[current]:
            if nxt not in reachable and residual[current].get(nxt, 0.0) > 0:
                reachable.add(nxt)
                queue.append(nxt)
    return flow, frozenset(reachable)


def anchored_min_cut(
    graph: TensorGraph, source: Hashable, sink: Hashable
) -> tuple[float, frozenset[Hashable]]:
    """Return ``(minimum cut value, source side of a min cut)``.

    The graph is interpreted as an undirected weighted graph; parallel
    two-party indices add their bit widths.  Singleton indices have price
    zero and are ignored.  A hyperedge with three or more parties raises
    ``ValueError``.
    """
    if source not in graph.layout:
        raise KeyError(source)
    if sink not in graph.layout:
        raise KeyError(sink)
    if source == sink:
        raise ValueError("source and sink must be distinct")

    capacities = _binary_capacities(graph)
    vertices = list(graph.layout)
    arcs: list[tuple[Hashable, Hashable, float]] = []
    for pair, capacity in capacities.items():
        left, right = tuple(pair)
        arcs.append((left, right, capacity))
        arcs.append((right, left, capacity))
    return _max_flow(vertices, arcs, source, sink)


def minimum_anchored_price(
    graph: TensorGraph, source: Hashable, sink: Hashable
) -> float:
    """Minimum total price with ``source`` and ``sink`` fixed at distance 1."""
    return anchored_min_cut(graph, source, sink)[0]


def anchored_hypergraph_min_cut(
    graph: TensorGraph, source: Hashable, sink: Hashable
) -> tuple[float, frozenset[Hashable]]:
    """Return ``(minimum price, source side of a min cut)`` with two anchors.

    Indices may have any number of parties; ``source`` and ``sink`` are fixed
    at Euclidean distance 1 and every other vertex is free.  The minimum
    total price equals the hypergraph source-sink cut value

        min over S containing source, not sink, of
            sum of bits_e over indices e meeting both S and its complement.

    The returned side places its vertices at one anchor and the rest at the
    other, realizing the value exactly.  Singleton indices and zero-bit
    indices never contribute.  ``source`` and ``sink`` must be distinct
    vertices of the graph.
    """
    if source not in graph.layout:
        raise KeyError(source)
    if sink not in graph.layout:
        raise KeyError(sink)
    if source == sink:
        raise ValueError("source and sink must be distinct")

    vertices = list(graph.layout)
    position = {vertex: i for i, vertex in enumerate(vertices)}
    node_count = len(vertices)
    arcs: list[tuple[int, int, float]] = []
    for spec in graph.indices.values():
        if len(spec.parties) < 2 or spec.bits <= 0:
            continue
        gate_in, gate_out = node_count, node_count + 1
        node_count += 2
        arcs.append((gate_in, gate_out, spec.bits))
        for party in spec.parties:
            at = position[party]
            # An "infinite" capacity: no minimum cut can afford to cut it,
            # because every s-t path crosses at least one finite gate arc.
            arcs.append((at, gate_in, math.inf))
            arcs.append((gate_out, at, math.inf))

    flow, reachable = _max_flow(
        range(node_count), arcs, position[source], position[sink]
    )
    side = frozenset(
        vertices[node]
        for node in reachable
        if isinstance(node, int) and node < len(vertices)
    )
    return flow, side


def minimum_anchored_hypergraph_price(
    graph: TensorGraph, source: Hashable, sink: Hashable
) -> float:
    """Minimum price with two anchors at distance 1, allowing hyperedges."""
    return anchored_hypergraph_min_cut(graph, source, sink)[0]


def global_min_cut(graph: TensorGraph) -> tuple[float, frozenset[Hashable]]:
    """Return ``(minimum cut value, one side of a min cut)`` over all cuts.

    A cut is a nonempty proper subset ``S`` of the vertices and is charged the
    ``bits`` of every index having at least one party in ``S`` and at least
    one outside.  Indices of any arity are accepted.  The returned side
    contains the first vertex of ``graph.layout``; its complement is nonempty.
    The graph needs at least two vertices.
    """
    vertices = list(graph.layout)
    if len(vertices) < 2:
        raise ValueError("a global cut needs at least two vertices")
    root = vertices[0]
    best_value: float | None = None
    best_side: frozenset[Hashable] = frozenset()
    for other in vertices[1:]:
        value, side = anchored_hypergraph_min_cut(graph, root, other)
        if best_value is None or value < best_value:
            best_value, best_side = value, side
    assert best_value is not None
    return best_value, best_side


def minimum_diameter_price(graph: TensorGraph) -> float:
    """Minimum total price over layouts whose point-set diameter is exactly 1.

    The diameter is ``max |p_u - p_v|`` over all vertex pairs, so some pair
    sits at distance 1 and no pair is farther apart.  No anchor is fixed: the
    minimum equals :func:`global_min_cut` (the ordinary global min-cut value
    for a connected unweighted graph; 0 for a disconnected graph).  Requires
    at least two vertices and accepts indices of any arity.
    """
    return global_min_cut(graph)[0]

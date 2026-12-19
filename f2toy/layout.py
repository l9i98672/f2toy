"""Minimum anchored layout price for two-party TensorGraphs.

For a TensorGraph whose non-singleton indices are all two-party (ordinary
edges), fix two vertices ``source`` and ``sink`` at Euclidean distance 1 and
let all other vertices move freely in the plane.  Then the minimum total
1-bit-style price

    sum_e bits_e * distance(p_u, p_v)

equals the minimum weighted source-sink cut value.

The function :func:`anchored_min_cut` computes that value by Edmonds-Karp
max-flow and also returns the source side of a minimum cut.  Collapsing each
side of the cut to its anchor realizes the value exactly.  Hyperedges with
three or more parties are rejected because their perimeter term is not
covered by this theorem.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Hashable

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
    adjacency: dict[Hashable, set[Hashable]] = {v: set() for v in vertices}
    residual: dict[Hashable, dict[Hashable, float]] = {
        v: {} for v in vertices
    }
    for pair, capacity in capacities.items():
        left, right = tuple(pair)
        adjacency[left].add(right)
        adjacency[right].add(left)
        residual[left][right] = residual[left].get(right, 0.0) + capacity
        residual[right][left] = residual[right].get(left, 0.0) + capacity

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
            bottleneck = min(
                bottleneck, residual[previous].get(current, 0.0)
            )
            current = previous
        current = sink
        while current != source:
            previous = parent[current]
            assert previous is not None
            residual[previous][current] = (
                residual[previous].get(current, 0.0) - bottleneck
            )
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


def minimum_anchored_price(
    graph: TensorGraph, source: Hashable, sink: Hashable
) -> float:
    """Minimum total price with ``source`` and ``sink`` fixed at distance 1."""
    return anchored_min_cut(graph, source, sink)[0]

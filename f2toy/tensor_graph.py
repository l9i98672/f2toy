"""A minimal graph/hypergraph object with an ATG-style price.

The price alone is not a complete graph invariant.  This module keeps the
incidence structure in ``TensorGraph`` and computes the price as an additional
geometric/arithmetic invariant:

    price(index e) =
        1/2 * perimeter(conv({p_v : v in e.parties})) * e.bits

For a two-party index this is just ``distance * bits`` (the degenerate convex
hull has perimeter ``2 * distance``).  A graph is represented by two-party
indices; a hypergraph may use indices with three or more parties.

The object preserves which vertices share which index, the vertex layout and
the index widths.  The scalar total price alone does not; see the path/star
collision test in ``tests/test_tensor_graph.py``.
"""

from __future__ import annotations

import math
from collections.abc import Hashable, Mapping
from dataclasses import dataclass, field

from .cost import PriceModel

Point = tuple[float, float]


@dataclass(frozen=True)
class SharedIndex:
    """A label shared by a nonempty set of distinct vertices."""

    parties: tuple[Hashable, ...]
    bits: float = 1.0

    def __post_init__(self) -> None:
        parties = tuple(self.parties)
        if not parties:
            raise ValueError("a shared index needs at least one party")
        if len(set(parties)) != len(parties):
            raise ValueError("parties must be distinct")
        if not math.isfinite(self.bits) or self.bits < 0:
            raise ValueError("bits must be a finite nonnegative number")
        object.__setattr__(self, "parties", parties)


@dataclass
class TensorGraph:
    """Vertex layout plus shared indices preserving graph incidence."""

    layout: Mapping[Hashable, Point]
    indices: Mapping[Hashable, SharedIndex] = field(default_factory=dict)

    def __post_init__(self) -> None:
        normalized_layout: dict[Hashable, Point] = {}
        for vertex, point in self.layout.items():
            if len(point) != 2:
                raise ValueError("each layout point must have two coordinates")
            x, y = float(point[0]), float(point[1])
            if not (math.isfinite(x) and math.isfinite(y)):
                raise ValueError("layout coordinates must be finite")
            normalized_layout[vertex] = (x, y)
        self.layout = normalized_layout

        normalized_indices: dict[Hashable, SharedIndex] = {}
        for name, spec in self.indices.items():
            if not isinstance(spec, SharedIndex):
                raise TypeError("indices must map names to SharedIndex values")
            for party in spec.parties:
                if party not in normalized_layout:
                    raise ValueError(f"unknown party {party!r} in index {name!r}")
            normalized_indices[name] = spec
        self.indices = normalized_indices

    def index_price(self, name: Hashable) -> float:
        """ATG-style price of one shared index."""
        spec = self.indices[name]
        return PriceModel(self.layout).price(spec.parties, bits=spec.bits)

    def prices(self) -> dict[Hashable, float]:
        """Price of every shared index."""
        model = PriceModel(self.layout)
        return {
            name: model.price(spec.parties, bits=spec.bits)
            for name, spec in self.indices.items()
        }

    def total_price(self) -> float:
        """Sum of the per-index prices (the scalar ATG-style total)."""
        return math.fsum(self.prices().values())

    def hyperedges(self) -> tuple[tuple[Hashable, tuple[Hashable, ...], float], ...]:
        """All indices, including singleton and multi-party ones."""
        return tuple(
            (name, spec.parties, spec.bits) for name, spec in self.indices.items()
        )

    def binary_edges(self) -> tuple[tuple[Hashable, tuple[Hashable, Hashable]], ...]:
        """Only two-party indices, i.e. ordinary graph edges."""
        edges: list[tuple[Hashable, tuple[Hashable, Hashable]]] = []
        for name, spec in self.indices.items():
            if len(spec.parties) == 2:
                left, right = spec.parties
                edges.append((name, (left, right)))
        return tuple(edges)

    def adjacency(self) -> dict[Hashable, frozenset[Hashable]]:
        """Ordinary adjacency from two-party indices; hyperedges are excluded."""
        neighbours: dict[Hashable, set[Hashable]] = {
            vertex: set() for vertex in self.layout
        }
        for _, (left, right) in self.binary_edges():
            neighbours[left].add(right)
            neighbours[right].add(left)
        return {
            vertex: frozenset(values) for vertex, values in neighbours.items()
        }

    def neighbors(self, vertex: Hashable) -> frozenset[Hashable]:
        if vertex not in self.layout:
            raise KeyError(vertex)
        return self.adjacency()[vertex]

    def degree(self, vertex: Hashable) -> int:
        return len(self.neighbors(vertex))

    def degree_sequence(self) -> tuple[int, ...]:
        return tuple(sorted(len(values) for values in self.adjacency().values()))

    def incidence(self) -> dict[Hashable, tuple[Hashable, ...]]:
        """Map each vertex to the names of all indices containing it."""
        attached: dict[Hashable, list[Hashable]] = {
            vertex: [] for vertex in self.layout
        }
        for name, spec in self.indices.items():
            for party in spec.parties:
                attached[party].append(name)
        return {vertex: tuple(names) for vertex, names in attached.items()}

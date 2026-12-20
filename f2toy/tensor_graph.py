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
from types import MappingProxyType

from .cost import PriceModel

Point = tuple[float, float]


def _normalize_point(point: Point) -> Point:
    if len(point) != 2:
        raise ValueError("each layout point must have two coordinates")
    x, y = float(point[0]), float(point[1])
    if not (math.isfinite(x) and math.isfinite(y)):
        raise ValueError("layout coordinates must be finite")
    return x, y


@dataclass(frozen=True)
class SharedIndex:
    """A label shared by a nonempty set of distinct vertices.

    ``bits`` is the base-2 logarithm of the number of values.  For an
    arbitrary finite value set, pass ``values`` instead; ``bits`` is then
    set to ``log2(values)`` and the ATG-style price is
    ``half_perimeter * bits = half_perimeter * log2(values)``.
    """

    parties: tuple[Hashable, ...]
    bits: float = 1.0
    values: int | None = None

    def __post_init__(self) -> None:
        parties = tuple(self.parties)
        if not parties:
            raise ValueError("a shared index needs at least one party")
        if len(set(parties)) != len(parties):
            raise ValueError("parties must be distinct")
        if self.values is not None:
            if isinstance(self.values, bool) or not isinstance(self.values, int):
                raise ValueError("values must be a positive integer")
            if self.values <= 0:
                raise ValueError("values must be positive")
            if self.bits != 1.0:
                raise ValueError("give only one of bits and values")
            object.__setattr__(self, "bits", math.log2(self.values))
        if not math.isfinite(self.bits) or self.bits < 0:
            raise ValueError("bits must be a finite nonnegative number")
        object.__setattr__(self, "parties", parties)


@dataclass
class TensorGraph:
    """Vertex layout plus shared indices preserving graph incidence.

    Per-index prices and the total are cached.  Mutating a vertex or adding /
    removing an index recomputes only the affected index prices; the public
    ``layout`` and ``indices`` views are read-only.
    """

    layout: Mapping[Hashable, Point]
    indices: Mapping[Hashable, SharedIndex] = field(default_factory=dict)
    _layout: dict[Hashable, Point] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )
    _indices: dict[Hashable, SharedIndex] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )
    _index_prices: dict[Hashable, float] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )
    _total_price: float = field(
        default=0.0, init=False, repr=False, compare=False
    )
    _structure_dirty: bool = field(
        default=True, init=False, repr=False, compare=False
    )
    _adjacency_cache: dict[Hashable, frozenset[Hashable]] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )
    _incidence_cache: dict[Hashable, tuple[Hashable, ...]] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )
    _binary_edges_cache: tuple[
        tuple[Hashable, tuple[Hashable, Hashable]], ...
    ] = field(default_factory=tuple, init=False, repr=False, compare=False)
    _hyperedges_cache: tuple[
        tuple[Hashable, tuple[Hashable, ...], float], ...
    ] = field(default_factory=tuple, init=False, repr=False, compare=False)
    _degree_sequence_cache: tuple[int, ...] = field(
        default_factory=tuple, init=False, repr=False, compare=False
    )

    def __post_init__(self) -> None:
        normalized_layout: dict[Hashable, Point] = {}
        for vertex, point in self.layout.items():
            normalized_layout[vertex] = _normalize_point(point)
        self._layout = normalized_layout

        normalized_indices: dict[Hashable, SharedIndex] = {}
        for name, spec in self.indices.items():
            if not isinstance(spec, SharedIndex):
                raise TypeError("indices must map names to SharedIndex values")
            for party in spec.parties:
                if party not in normalized_layout:
                    raise ValueError(f"unknown party {party!r} in index {name!r}")
            normalized_indices[name] = spec
        self._indices = normalized_indices
        self.layout = MappingProxyType(self._layout)
        self.indices = MappingProxyType(self._indices)

        model = PriceModel(self._layout)
        self._index_prices = {
            name: model.price(spec.parties, bits=spec.bits)
            for name, spec in self._indices.items()
        }
        self._total_price = math.fsum(self._index_prices.values())

    def index_price(self, name: Hashable) -> float:
        """ATG-style price of one shared index."""
        return self._index_prices[name]

    def prices(self) -> dict[Hashable, float]:
        """Price of every shared index."""
        return dict(self._index_prices)

    def total_price(self) -> float:
        """Sum of the per-index prices (the scalar ATG-style total)."""
        return self._total_price

    def add_index(self, name: Hashable, spec: SharedIndex) -> float:
        """Add one index, compute only its price and update the total."""
        if name in self._indices:
            raise ValueError(f"index {name!r} already exists")
        if not isinstance(spec, SharedIndex):
            raise TypeError("spec must be a SharedIndex")
        for party in spec.parties:
            if party not in self._layout:
                raise ValueError(f"unknown party {party!r} in index {name!r}")
        price = PriceModel(self._layout).price(spec.parties, bits=spec.bits)
        self._indices[name] = spec
        self._index_prices[name] = price
        self._total_price = math.fsum(self._index_prices.values())
        self._structure_dirty = True
        return price

    def remove_index(self, name: Hashable) -> float:
        """Remove one index and return its removed price."""
        del self._indices[name]
        price = self._index_prices.pop(name)
        self._total_price = math.fsum(self._index_prices.values())
        self._structure_dirty = True
        return price

    def add_vertex(self, name: Hashable, point: Point) -> None:
        """Add an isolated vertex."""
        if name in self._layout:
            raise ValueError(f"vertex {name!r} already exists")
        self._layout[name] = _normalize_point(point)
        self._structure_dirty = True

    def move_vertex(self, name: Hashable, point: Point) -> None:
        """Move a vertex, recomputing only indices incident to it."""
        if name not in self._layout:
            raise KeyError(name)
        self._layout[name] = _normalize_point(point)
        model = PriceModel(self._layout)
        changed = [
            index_name
            for index_name, spec in self._indices.items()
            if name in spec.parties
        ]
        for index_name in changed:
            spec = self._indices[index_name]
            self._index_prices[index_name] = model.price(
                spec.parties, bits=spec.bits
            )
        self._total_price = math.fsum(self._index_prices.values())

    def remove_vertex(self, name: Hashable) -> None:
        """Remove an isolated vertex; remove its indices first."""
        if name not in self._layout:
            raise KeyError(name)
        if any(name in spec.parties for spec in self._indices.values()):
            raise ValueError("remove indices incident to this vertex first")
        del self._layout[name]
        self._structure_dirty = True

    def _ensure_structure(self) -> None:
        """Recompute cached structural views after a topology change."""
        if not self._structure_dirty:
            return
        adjacency: dict[Hashable, set[Hashable]] = {
            vertex: set() for vertex in self._layout
        }
        incidence: dict[Hashable, list[Hashable]] = {
            vertex: [] for vertex in self._layout
        }
        binary_edges: list[
            tuple[Hashable, tuple[Hashable, Hashable]]
        ] = []
        hyperedges: list[tuple[Hashable, tuple[Hashable, ...], float]] = []
        for name, spec in self._indices.items():
            hyperedges.append((name, spec.parties, spec.bits))
            if len(spec.parties) == 2:
                left, right = spec.parties
                binary_edges.append((name, (left, right)))
                adjacency[left].add(right)
                adjacency[right].add(left)
            for party in spec.parties:
                incidence[party].append(name)
        self._adjacency_cache = {
            vertex: frozenset(values) for vertex, values in adjacency.items()
        }
        self._incidence_cache = {
            vertex: tuple(names) for vertex, names in incidence.items()
        }
        self._binary_edges_cache = tuple(binary_edges)
        self._hyperedges_cache = tuple(hyperedges)
        self._degree_sequence_cache = tuple(
            sorted(len(values) for values in self._adjacency_cache.values())
        )
        self._structure_dirty = False

    def hyperedges(self) -> tuple[tuple[Hashable, tuple[Hashable, ...], float], ...]:
        """All indices, including singleton and multi-party ones."""
        self._ensure_structure()
        return self._hyperedges_cache

    def binary_edges(self) -> tuple[tuple[Hashable, tuple[Hashable, Hashable]], ...]:
        """Only two-party indices, i.e. ordinary graph edges."""
        self._ensure_structure()
        return self._binary_edges_cache

    def adjacency(self) -> dict[Hashable, frozenset[Hashable]]:
        """Ordinary adjacency from two-party indices; hyperedges are excluded."""
        self._ensure_structure()
        return dict(self._adjacency_cache)

    def neighbors(self, vertex: Hashable) -> frozenset[Hashable]:
        self._ensure_structure()
        if vertex not in self._adjacency_cache:
            raise KeyError(vertex)
        return self._adjacency_cache[vertex]

    def degree(self, vertex: Hashable) -> int:
        return len(self.neighbors(vertex))

    def degree_sequence(self) -> tuple[int, ...]:
        self._ensure_structure()
        return self._degree_sequence_cache

    def incidence(self) -> dict[Hashable, tuple[Hashable, ...]]:
        """Map each vertex to the names of all indices containing it."""
        self._ensure_structure()
        return dict(self._incidence_cache)

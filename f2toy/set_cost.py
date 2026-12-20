"""Finite toys for set-valued cost operators and their orbits.

This module formalises a simple form of the question "can the cost of a set
itself be a set, and can that cost set be costed again?"  A
``CostOperator`` maps a finite set to a finite set.  It need not return
numbers and need not preserve the type of the input elements: the rule is
user-supplied, as long as every output is a ``frozenset``.  Iterating the
operator produces a set-valued orbit.

The implementation is deliberately finite-state friendly: repetitions are
detected exactly and reported as a cycle.  An operator may also be used on an
infinite universe, in which case an orbit that does not repeat before the
step budget is reported as ``limit_reached=True``.
"""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable
from dataclasses import dataclass

Set = frozenset[Hashable]
Rule = Callable[[Set], Iterable[Hashable]]


@dataclass(frozen=True)
class OrbitResult:
    """A finite prefix of a set-valued orbit and repetition information."""

    states: tuple[Set, ...]
    cycle_start: int | None
    cycle_length: int | None
    limit_reached: bool

    @property
    def fixed_point(self) -> Set | None:
        """The fixed set when the orbit reaches one, otherwise ``None``."""
        if self.cycle_length == 1 and self.cycle_start is not None:
            return self.states[self.cycle_start]
        return None

    @property
    def converged(self) -> bool:
        return not self.limit_reached and self.cycle_start is not None


@dataclass(frozen=True)
class CostOperator:
    """A set-valued endomap on finite sets.

    ``rule`` receives a set and returns an iterable of elements of the next
    cost set.  The operator always materialises its input and output as
    ``frozenset``.  If ``universe`` is supplied, every output element must
    belong to it.
    """

    rule: Rule
    universe: Set | None = None
    name: str = "cost"

    def apply(self, state: Iterable[Hashable]) -> Set:
        current = frozenset(state)
        try:
            result = frozenset(self.rule(current))
        except TypeError as exc:
            raise TypeError("cost rule must return an iterable of hashable elements") from exc
        if self.universe is not None and not result <= self.universe:
            raise ValueError("cost result is outside the declared universe")
        return result

    def orbit(self, start: Iterable[Hashable], *, max_steps: int = 1024) -> OrbitResult:
        """Iterate from ``start`` and detect the first repeated set.

        ``states`` contains the initial set and each result before the first
        repetition (or before the step budget).  A finite universe guarantees
        repetition; an infinite universe may produce an unbounded tower.
        """
        if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 0:
            raise ValueError("max_steps must be a nonnegative integer")
        state = frozenset(start)
        states: list[Set] = []
        seen: dict[Set, int] = {}
        for step in range(max_steps + 1):
            if state in seen:
                cycle_start = seen[state]
                return OrbitResult(
                    states=tuple(states),
                    cycle_start=cycle_start,
                    cycle_length=len(states) - cycle_start,
                    limit_reached=False,
                )
            seen[state] = len(states)
            states.append(state)
            if step == max_steps:
                break
            state = self.apply(state)
        return OrbitResult(
            states=tuple(states),
            cycle_start=None,
            cycle_length=None,
            limit_reached=True,
        )

    def iterate(self, start: Iterable[Hashable], steps: int) -> Set:
        """Return the set after exactly ``steps`` applications."""
        if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
            raise ValueError("steps must be a nonnegative integer")
        state = frozenset(start)
        for _ in range(steps):
            state = self.apply(state)
        return state

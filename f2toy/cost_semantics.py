"""Canonical deterministic step-cost semantics.

The general ``CostOperator`` in :mod:`f2toy.set_cost` accepts an arbitrary
set-valued rule.  This module fixes one canonical semantics for a finite
set of states: a deterministic step ``T`` costs a set ``S`` by its image
``T(S) = {T(s) : s in S}``.  Thus the cost of a cost set is unambiguously
``T(T(S))``, and the n-th cost is ``T^n(S)``.

This is the semantics used by ``TuringMachine.parallel_operator`` once
configurations have been encoded as finite sets.
"""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable
from dataclasses import dataclass

from .set_cost import CostOperator, OrbitResult

CostSet = frozenset[Hashable]
Step = Callable[[Hashable], Hashable]


def step_cost(step: Step, state: Iterable[Hashable]) -> CostSet:
    """The canonical cost ``T(S)`` of a set under one deterministic step."""
    return frozenset(step(x) for x in state)


def step_cost_iterate(step: Step, state: Iterable[Hashable], n: int) -> CostSet:
    """The n-th cost ``T^n(S)`` (``n`` deterministic applications)."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n must be a nonnegative integer")
    current = frozenset(state)
    for _ in range(n):
        current = step_cost(step, current)
    return current


@dataclass(frozen=True)
class StepCost:
    """A deterministic ``(U, T)`` cost system with set-image semantics."""

    step: Step
    name: str = "step-cost"

    def cost(self, state: Iterable[Hashable]) -> CostSet:
        return step_cost(self.step, state)

    def cost_n(self, state: Iterable[Hashable], n: int) -> CostSet:
        return step_cost_iterate(self.step, state, n)

    def operator(self) -> CostOperator:
        return CostOperator(lambda state: self.cost(state), name=self.name)

    def orbit(self, state: Iterable[Hashable], *, max_steps: int = 1024) -> OrbitResult:
        return self.operator().orbit(state, max_steps=max_steps)

"""A small Turing-machine toy encoded through :class:`CostOperator`.

Configurations are finite sets: the internal state, the head position, and
the nonblank tape cells are encoded as tagged hashable tuples.  This shows
that the set-valued cost iteration from :mod:`f2toy.set_cost` can express a
standard deterministic Turing machine once configurations are encoded.

The runner uses ``CostOperator.orbit``, so halting is a fixed point and a
repeated configuration is reported as a cycle.  Only finite runs within a
step budget are decidable; the general halting problem remains undecidable.
"""

from __future__ import annotations

from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from typing import cast

from .set_cost import CostOperator, OrbitResult


@dataclass(frozen=True)
class TuringConfiguration:
    """A finite snapshot: state, head position, and nonblank tape cells."""

    state: str
    head: int
    tape: tuple[tuple[int, Hashable], ...] = ()

    def tape_dict(self) -> dict[int, Hashable]:
        return dict(self.tape)


@dataclass(frozen=True)
class TuringRunResult:
    """Result of running a machine through the set-valued operator."""

    history: tuple[TuringConfiguration, ...]
    halted: bool
    halt_step: int | None
    cycle_start: int | None
    cycle_length: int | None
    limit_reached: bool


@dataclass(frozen=True)
class TuringRunCost:
    """A completed run together with its history viewed as a cost set."""

    run: TuringRunResult
    cost_set: frozenset[Hashable]

    @property
    def steps(self) -> int | None:
        return self.run.halt_step

    def cost_orbit(
        self,
        operator: CostOperator,
        *,
        max_steps: int = 1024,
    ) -> OrbitResult:
        """Apply an arbitrary set-valued cost operator to the run history."""
        return operator.orbit(self.cost_set, max_steps=max_steps)


@dataclass(frozen=True)
class TuringMachine:
    """A deterministic Turing machine with a partial transition table.

    ``transitions[(state, read)] = (next_state, write, move)`` where
    ``move`` is -1, 0, or +1.  Missing transitions outside the halt state
    are an error; the halt state is an absorbing configuration.
    """

    states: frozenset[str]
    start: str
    halt: str
    blank: Hashable
    transitions: Mapping[tuple[str, Hashable], tuple[str, Hashable, int]]

    def __post_init__(self) -> None:
        if self.start not in self.states or self.halt not in self.states:
            raise ValueError("start and halt must be states")
        for (state, _), (next_state, _, move) in self.transitions.items():
            if state not in self.states or next_state not in self.states:
                raise ValueError("transition uses an unknown state")
            if move not in (-1, 0, 1):
                raise ValueError("move must be -1, 0, or 1")

    @staticmethod
    def _config_from_tape(
        state: str,
        tape: Mapping[int, Hashable] | str,
        head: int,
        blank: Hashable,
    ) -> TuringConfiguration:
        cells: dict[int, Hashable]
        if isinstance(tape, str):
            cells = {
                i: symbol for i, symbol in enumerate(tape) if symbol != blank
            }
        else:
            cells = {int(pos): symbol for pos, symbol in tape.items() if symbol != blank}
        return TuringConfiguration(
            state=state,
            head=head,
            tape=tuple(sorted(cells.items())),
        )

    def initial(
        self,
        tape: Mapping[int, Hashable] | str = "",
        *,
        head: int = 0,
    ) -> TuringConfiguration:
        return self._config_from_tape(self.start, tape, head, self.blank)

    def encode(self, config: TuringConfiguration) -> frozenset[Hashable]:
        """Encode a configuration as the finite set used by ``CostOperator``."""
        encoded: set[Hashable] = {
            ("state", config.state),
            ("head", config.head),
        }
        encoded.update(("tape", position, symbol) for position, symbol in config.tape)
        return frozenset(encoded)

    def decode(self, encoded: frozenset[Hashable]) -> TuringConfiguration:
        state: str | None = None
        head: int | None = None
        cells: list[tuple[int, Hashable]] = []
        for token in encoded:
            if not isinstance(token, tuple) or not token:
                raise ValueError("invalid encoded configuration token")
            if token[0] == "state" and len(token) == 2:
                state = token[1]
            elif token[0] == "head" and len(token) == 2:
                head = token[1]
            elif token[0] == "tape" and len(token) == 3:
                cells.append((int(token[1]), token[2]))
            else:
                raise ValueError("invalid encoded configuration token")
        if state is None or head is None:
            raise ValueError("encoded configuration lacks state or head")
        return TuringConfiguration(state=state, head=head, tape=tuple(sorted(cells)))

    def step(self, config: TuringConfiguration) -> TuringConfiguration:
        if config.state == self.halt:
            return config
        tape = config.tape_dict()
        read = tape.get(config.head, self.blank)
        try:
            next_state, write, move = self.transitions[(config.state, read)]
        except KeyError as exc:
            raise ValueError(f"no transition for {(config.state, read)!r}") from exc
        if write == self.blank:
            tape.pop(config.head, None)
        else:
            tape[config.head] = write
        return TuringConfiguration(
            state=next_state,
            head=config.head + move,
            tape=tuple(sorted(tape.items())),
        )

    def cost_operator(self) -> CostOperator:
        """Return the set-valued operator implementing one machine step."""
        return CostOperator(
            lambda encoded: self.encode(self.step(self.decode(encoded))),
            name=f"turing:{self.start}",
        )

    def parallel_operator(self) -> CostOperator:
        """Lift one machine step to a set of encoded configurations."""
        def advance(encoded_set: frozenset[Hashable]) -> set[Hashable]:
            result: set[Hashable] = set()
            for encoded in encoded_set:
                if not isinstance(encoded, frozenset):
                    raise ValueError("parallel operator expects a set of encoded configurations")
                result.add(self.encode(self.step(self.decode(cast(frozenset[Hashable], encoded)))))
            return result

        return CostOperator(
            advance,
            name=f"turing:{self.start}:parallel",
        )

    def step_n(self, config: TuringConfiguration, steps: int) -> TuringConfiguration:
        """Apply at most ``steps`` elementary transitions (stop at halt)."""
        if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
            raise ValueError("steps must be a nonnegative integer")
        current = config
        for _ in range(steps):
            if current.state == self.halt:
                break
            current = self.step(current)
        return current

    def accelerated_operator(self, macro_steps: int = 1) -> CostOperator:
        """Return an operator that batches ``macro_steps`` machine transitions.

        This reduces the number of *outer* orbit iterations, not the number of
        elementary machine steps: the batched rule still executes every
        transition.  Halt is absorbing, so a batch never runs past it.
        """
        if isinstance(macro_steps, bool) or not isinstance(macro_steps, int) or macro_steps < 1:
            raise ValueError("macro_steps must be a positive integer")
        return CostOperator(
            lambda encoded: self.encode(
                self.step_n(self.decode(encoded), macro_steps)
            ),
            name=f"turing:{self.start}:macro{macro_steps}",
        )

    def run(
        self,
        tape: Mapping[int, Hashable] | str = "",
        *,
        head: int = 0,
        max_steps: int = 1024,
    ) -> TuringRunResult:
        start = self.initial(tape, head=head)
        orbit = self.cost_operator().orbit(self.encode(start), max_steps=max_steps)
        history = tuple(self.decode(state) for state in orbit.states)
        halt_step = next(
            (i for i, config in enumerate(history) if config.state == self.halt),
            None,
        )
        return TuringRunResult(
            history=history,
            halted=halt_step is not None,
            halt_step=halt_step,
            cycle_start=orbit.cycle_start,
            cycle_length=orbit.cycle_length,
            limit_reached=orbit.limit_reached,
        )

    def run_cost(
        self,
        tape: Mapping[int, Hashable] | str = "",
        *,
        head: int = 0,
        max_steps: int = 1024,
    ) -> TuringRunCost:
        """Run the machine and return its run history as a finite cost set."""
        result = self.run(tape, head=head, max_steps=max_steps)
        history_set = frozenset(self.encode(config) for config in result.history)
        return TuringRunCost(run=result, cost_set=history_set)

    def tape_string(self, config: TuringConfiguration) -> str:
        cells = config.tape_dict()
        if not cells:
            return ""
        lo, hi = min(cells), max(cells)
        return "".join(str(cells.get(pos, self.blank)) for pos in range(lo, hi + 1))


def binary_increment_machine() -> TuringMachine:
    """Big-endian binary increment; put the head on the last input bit."""
    transitions: dict[tuple[str, Hashable], tuple[str, Hashable, int]] = {
        ("carry", "0"): ("done", "1", 0),
        ("carry", "1"): ("carry", "0", -1),
        ("carry", "_"): ("done", "1", 0),
    }
    return TuringMachine(
        states=frozenset({"carry", "done"}),
        start="carry",
        halt="done",
        blank="_",
        transitions=transitions,
    )


def busy_beaver_3() -> TuringMachine:
    """The standard 3-state, 2-symbol busy beaver (6 ones in 14 steps)."""
    transitions: dict[tuple[str, Hashable], tuple[str, Hashable, int]] = {
        ("A", "0"): ("B", "1", 1),
        ("A", "1"): ("H", "1", 1),
        ("B", "0"): ("C", "0", 1),
        ("B", "1"): ("B", "1", 1),
        ("C", "0"): ("C", "1", -1),
        ("C", "1"): ("A", "1", -1),
    }
    return TuringMachine(
        states=frozenset({"A", "B", "C", "H"}),
        start="A",
        halt="H",
        blank="0",
        transitions=transitions,
    )

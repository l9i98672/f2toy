"""Toy experiments in semantic self-reference.

Classical bivalent truth assignments satisfy T-schema equations
``x = not x`` in no consistent way (liar), while a partial three-valued
semantics (strong Kleene) gives a least fixed point.  This module implements
both for finite systems of named sentences, so the obstruction and the
partial alternative can be inspected side by side.

This is a finite semantic experiment, not a full truth theory and not a
replacement for Tarski's undefinability theorem / Gödel incompleteness.
"""

from __future__ import annotations

from collections import deque
from enum import Enum
from itertools import product


class Value(Enum):
    FALSE = 0
    UNKNOWN = 1
    TRUE = 2


def neg(v: Value) -> Value:
    if v is Value.TRUE:
        return Value.FALSE
    if v is Value.FALSE:
        return Value.TRUE
    return Value.UNKNOWN


def conj(a: Value, b: Value) -> Value:
    if a is Value.FALSE or b is Value.FALSE:
        return Value.FALSE
    if a is Value.TRUE and b is Value.TRUE:
        return Value.TRUE
    return Value.UNKNOWN


def disj(a: Value, b: Value) -> Value:
    if a is Value.TRUE or b is Value.TRUE:
        return Value.TRUE
    if a is Value.FALSE and b is Value.FALSE:
        return Value.FALSE
    return Value.UNKNOWN


def imp(a: Value, b: Value) -> Value:
    return disj(neg(a), b)


# expression constructors: expressions are nested tuples

def const(v) -> tuple:
    if isinstance(v, bool):
        v = Value.TRUE if v else Value.FALSE
    if not isinstance(v, Value):
        raise TypeError(
            f"const requires a Value or bool, got {type(v).__name__}"
        )
    return ("const", v)


def var(name: str) -> tuple:
    return ("var", name)


def neg_expr(e: tuple) -> tuple:
    return ("not", e)


def conj_expr(a: tuple, b: tuple) -> tuple:
    return ("and", a, b)


def disj_expr(a: tuple, b: tuple) -> tuple:
    return ("or", a, b)


def imp_expr(a: tuple, b: tuple) -> tuple:
    return ("imp", a, b)


def evaluate_kleene(expr: tuple, env: dict[str, Value]) -> Value:
    tag = expr[0]
    if tag == "const":
        val = expr[1]
        if not isinstance(val, Value):
            raise TypeError("constants must be Value instances")
        return val
    if tag == "var":
        return env.get(expr[1], Value.UNKNOWN)
    if tag == "not":
        return neg(evaluate_kleene(expr[1], env))
    if tag == "and":
        return conj(
            evaluate_kleene(expr[1], env), evaluate_kleene(expr[2], env)
        )
    if tag == "or":
        return disj(
            evaluate_kleene(expr[1], env), evaluate_kleene(expr[2], env)
        )
    if tag == "imp":
        return imp(
            evaluate_kleene(expr[1], env), evaluate_kleene(expr[2], env)
        )
    raise ValueError(f"unknown expression tag {tag!r}")


def kleene_fixed_point(
    definitions: dict[str, tuple], max_iter: int | None = None
) -> tuple[dict[str, Value], int]:
    """Least fixed point of a finite system over {FALSE, UNKNOWN, TRUE}.

    By the theorem in TRUTH.md, if there are n variables then at most n
    strict updates are needed; one extra pass detects stability.  The default
    bound is therefore n+1 (not a heuristic).
    """
    if max_iter is None:
        max_iter = max(1, len(definitions) + 1)
    env = {name: Value.UNKNOWN for name in definitions}
    for step in range(1, max_iter + 1):
        new_env = {
            name: evaluate_kleene(expr, env)
            for name, expr in definitions.items()
        }
        if new_env == env:
            return env, step - 1
        env = new_env
    raise RuntimeError("fixed-point iteration did not stabilize")


def variables_in(expr: tuple) -> set[str]:
    """Names of variables occurring in an expression."""
    tag = expr[0]
    if tag == "const":
        return set()
    if tag == "var":
        return {expr[1]}
    if tag == "not":
        return variables_in(expr[1])
    if tag in ("and", "or", "imp"):
        return variables_in(expr[1]) | variables_in(expr[2])
    raise ValueError(f"unknown expression tag {tag!r}")


def _constants_in(expr: tuple) -> list[Value]:
    tag = expr[0]
    if tag == "const":
        return [expr[1]]
    if tag == "var":
        return []
    if tag == "not":
        return _constants_in(expr[1])
    if tag in ("and", "or", "imp"):
        return _constants_in(expr[1]) + _constants_in(expr[2])
    raise ValueError(f"unknown expression tag {tag!r}")


def dependency_graph(definitions: dict[str, tuple]) -> dict[str, set[str]]:
    """Variable dependency graph: name -> variables it refers to."""
    return {name: variables_in(expr) for name, expr in definitions.items()}


def is_acyclic_system(definitions: dict[str, tuple]) -> bool:
    graph = dependency_graph(definitions)
    visited: set[str] = set()
    active: set[str] = set()

    def visit(u: str) -> bool:
        if u in visited:
            return True
        if u in active:
            return False
        active.add(u)
        for v in graph[u]:
            if v not in graph:
                continue
            if not visit(v):
                return False
        active.remove(u)
        visited.add(u)
        return True

    return all(visit(u) for u in graph)


def acyclic_solve(definitions: dict[str, tuple]) -> dict[str, Value]:
    """Fast topological evaluator for acyclic definite systems.

    Requires every referenced variable to be defined, no UNKNOWN constants,
    and an acyclic dependency graph.  Raises ValueError otherwise.
    """
    graph = dependency_graph(definitions)
    for name, deps in graph.items():
        missing = deps - set(definitions)
        if missing:
            raise ValueError(f"{name} refers to undefined variables {sorted(missing)}")
        if any(v is Value.UNKNOWN for v in _constants_in(definitions[name])):
            raise ValueError(f"{name} uses an UNKNOWN constant")
    dependents: dict[str, list[str]] = {name: [] for name in definitions}
    indeg = {name: len(graph[name]) for name in definitions}
    for name, deps in graph.items():
        for dep in deps:
            dependents[dep].append(name)
    queue = deque(name for name in definitions if indeg[name] == 0)
    order: list[str] = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for w in dependents[u]:
            indeg[w] -= 1
            if indeg[w] == 0:
                queue.append(w)
    if len(order) != len(definitions):
        raise ValueError("dependency graph has a cycle")
    env: dict[str, Value] = {}
    for name in order:
        value = evaluate_kleene(definitions[name], env)
        if value is Value.UNKNOWN:
            raise ValueError(f"{name} does not evaluate to a definite value")
        env[name] = value
    return env


def solve_truth_system(definitions: dict[str, tuple]) -> dict[str, Value]:
    """Use the linear-time topological path when valid, else fixed point."""
    try:
        return acyclic_solve(definitions)
    except ValueError:
        return kleene_fixed_point(definitions)[0]


def evaluate_classical(expr: tuple, env: dict[str, bool]) -> bool:
    tag = expr[0]
    if tag == "const":
        val = expr[1]
        if not isinstance(val, Value):
            raise TypeError("constants must be Value instances")
        if val is Value.UNKNOWN:
            raise ValueError("classical evaluation cannot use UNKNOWN")
        return val is Value.TRUE
    if tag == "var":
        return bool(env[expr[1]])
    if tag == "not":
        return not evaluate_classical(expr[1], env)
    if tag == "and":
        return evaluate_classical(expr[1], env) and evaluate_classical(expr[2], env)
    if tag == "or":
        return evaluate_classical(expr[1], env) or evaluate_classical(expr[2], env)
    if tag == "imp":
        return (not evaluate_classical(expr[1], env)) or evaluate_classical(
            expr[2], env
        )
    raise ValueError(f"unknown expression tag {tag!r}")


def classical_truth_solutions(
    definitions: dict[str, tuple], max_variables: int = 20
) -> list[dict[str, bool]]:
    """All bivalent assignments satisfying every definition equation.

    Exhaustive over 2^n assignments; max_variables guards against accidental
    exponential blow-up.
    """
    names = list(definitions)
    if len(names) > max_variables:
        raise ValueError(
            f"too many variables ({len(names)} > {max_variables}) for brute force"
        )
    out = []
    for bits in product([False, True], repeat=len(names)):
        env = dict(zip(names, bits))
        if all(
            evaluate_classical(expr, env) == env[name]
            for name, expr in definitions.items()
        ):
            out.append(env)
    return out

"""Soft, operational presentation of the finite core.

This module deliberately avoids starting from a set-theoretic or first-order
axiom system.  The object language is just:

* finite words over {r, m};
* finite rewrite rules for the monoid L = <rho, mu>;
* finite state words over {0,1}^6;
* observations: applying a word to a state and reducing it to a canonical form.

"Truth" here means *finite computation*: a word reaches one of six normal forms,
or two procedures produce the same output on every one of the 64 state words.
This is a soft (operational, revision-friendly, ultra-finite) presentation,
not a claim that any formalism can escape every meta-level assumption.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product

LETTERS = ("r", "m")
NORMAL_FORMS = ("", "r", "m", "rm", "mm", "mmm")
STATE_LENGTH = 6

# Equational presentation of L (oriented rules are used only for testing).
RELATIONS = (
    ("rr", ""),
    ("rm", "mr"),
    ("mmmm", "mm"),
    ("rmm", "mmm"),
)


@lru_cache(maxsize=4096)
def normal_form(word: str) -> str:
    """Reduce a word over {r, m} to one of the six normal forms.

    r^2 = 1, r and m commute, m^4 = m^2, r m^2 = m^3.
    The function is total on finite words (it counts letters rather than
    blindly rewriting), so it terminates by construction.
    """
    if any(ch not in LETTERS for ch in word):
        raise ValueError("word must use only 'r' and 'm'")
    r_odd = word.count("r") % 2
    m_count = word.count("m")
    if not r_odd:
        if m_count == 0:
            return ""
        if m_count == 1:
            return "m"
        return "mm" if m_count % 2 == 0 else "mmm"
    if m_count == 0:
        return "r"
    if m_count == 1:
        return "rm"
    return "mmm" if m_count % 2 == 0 else "mm"


def multiply(u: str, v: str) -> str:
    """Soft multiplication: concatenate words, then normalize."""
    return normal_form(u + v)


def soft_states() -> list[str]:
    """All six-bit state words, ordered lexicographically."""
    return ["".join(bits) for bits in product("01", repeat=STATE_LENGTH)]


def apply_letter(state: str, letter: str) -> str:
    """Apply r (reversal) or m (copy map) to a six-bit state word."""
    if len(state) != STATE_LENGTH or any(ch not in "01" for ch in state):
        raise ValueError("state must be a six-bit word")
    if letter == "r":
        return state[::-1]
    if letter == "m":
        # (x1,x2,x3,x4,x5,x6) -> (x2,x3,x4,x3,x4,x5)
        return "".join(state[i] for i in (1, 2, 3, 2, 3, 4))
    raise ValueError("letter must be 'r' or 'm'")


def apply_word(state: str, word: str) -> str:
    """Apply letters of ``word`` from left to right."""
    for ch in word:
        state = apply_letter(state, ch)
    return state


def rewrite_once(word: str, lhs: str, rhs: str) -> list[str]:
    """All words obtained by replacing one occurrence of lhs by rhs."""
    if not lhs:
        raise ValueError("lhs must be non-empty")
    out: list[str] = []
    start = 0
    while True:
        i = word.find(lhs, start)
        if i < 0:
            return out
        out.append(word[:i] + rhs + word[i + len(lhs):])
        start = i + 1


def words_up_to(length: int) -> list[str]:
    """All words over {r, m} of length 0..length."""
    out: list[str] = []
    for n in range(length + 1):
        out.extend("".join(w) for w in product(LETTERS, repeat=n))
    return out

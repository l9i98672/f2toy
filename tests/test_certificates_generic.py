"""Tests for the generic certificates in ``f2toy.certify``.

Covers the finite state machine pipeline (arbitrary ``Fin n`` state space,
transition tables, start state, BFS reachable set with witness words) and the
finite monoid / group pipeline (multiplication table, identity, generators,
generated submonoid / subgroup with witness words), including their Python
verifiers, Lean renderers, built-in examples and the opt-in Lean integration.
"""

from __future__ import annotations

import dataclasses
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import f2toy.certify as certify
from f2toy._certificate_checker import CHECKER_SOURCE, GENERIC_CHECKER_SOURCE
from f2toy.certify import (
    DEFAULT_MONOID_NAMESPACE,
    DEFAULT_STATE_MACHINE_NAMESPACE,
    GENERIC_CHECKER_PATH,
    CertificateError,
    FiniteMonoidCertificate,
    StateMachineCertificate,
    build_finite_group_certificate,
    build_finite_monoid_certificate,
    build_state_machine_certificate,
    certify_finite_group,
    certify_finite_monoid,
    certify_state_machine,
    cyclic_group_table,
    example_finite_monoids,
    example_state_machines,
    render_examples_lean,
    render_finite_monoid_lean,
    render_generic_examples_lean,
    render_state_machine_lean,
    verify_finite_monoid_certificate,
    verify_state_machine_certificate,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
BLOCK_COMMENT = re.compile(r"/-.*?-/", re.DOTALL)
LINE_COMMENT = re.compile(r"--[^\n]*")

COUNTER_TRANSITIONS = ((1, 2, 0), (0, 0, 0))
TRAP_TRANSITIONS = ((1, 2, 0, 3), (0, 0, 0, 3))


def _strip_lean_comments(source: str) -> str:
    return LINE_COMMENT.sub("", BLOCK_COMMENT.sub("", source))


def _assert_no_forbidden(test: unittest.TestCase, source: str) -> None:
    code = _strip_lean_comments(source)
    test.assertNotIn("native_decide", code)
    test.assertNotIn("sorry", code)
    test.assertNotIn("admit", code)
    test.assertIsNone(re.search(r"\baxiom\b", code))


def _simulate_states(
    transitions: tuple[tuple[int, ...], ...], start: int, word: tuple[int, ...]
) -> int:
    state = start
    for index in reversed(word):
        state = transitions[index][state]
    return state


def _evaluate_monoid_word(
    table: tuple[tuple[int, ...], ...],
    identity: int,
    generators: tuple[int, ...],
    word: tuple[int, ...],
) -> int:
    value = identity
    for index in reversed(word):
        value = table[generators[index]][value]
    return value


class MissingPath:
    """A Path-like object whose read_text fails like a wheel without lean/."""

    def read_text(self, *args, **kwargs):
        raise FileNotFoundError("no source-tree lean directory")


class StateMachineBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = certify_state_machine(COUNTER_TRANSITIONS, 0)

    def test_three_state_counter_entries(self) -> None:
        certificate = self.certificate
        self.assertEqual(certificate.state_count, 3)
        self.assertEqual(certificate.start, 0)
        self.assertEqual(certificate.transitions, COUNTER_TRANSITIONS)
        self.assertEqual(certificate.entries, ((0, ()), (1, (0,)), (2, (0, 0))))
        self.assertEqual(certificate.elements, (0, 1, 2))
        self.assertEqual(certificate.words, ((), (0,), (0, 0)))
        self.assertEqual(certificate.transition_names, ("t0", "t1"))
        self.assertEqual(certificate.namespace, DEFAULT_STATE_MACHINE_NAMESPACE)

    def test_words_reach_their_states_without_the_verifier(self) -> None:
        for state, word in self.certificate.entries:
            self.assertEqual(
                _simulate_states(COUNTER_TRANSITIONS, 0, word), state
            )
            for index in word:
                self.assertIn(index, (0, 1))

    def test_unreachable_state_is_excluded(self) -> None:
        certificate = certify_state_machine(TRAP_TRANSITIONS, 0)
        self.assertEqual(certificate.state_count, 4)
        self.assertEqual(certificate.entries, ((0, ()), (1, (0,)), (2, (0, 0))))
        self.assertNotIn(3, certificate.elements)
        verify_state_machine_certificate(certificate)

    def test_expected_reachable_size(self) -> None:
        certificate = certify_state_machine(
            TRAP_TRANSITIONS, 0, expected_reachable_size=3
        )
        self.assertEqual(len(certificate.entries), 3)
        with self.assertRaisesRegex(
            CertificateError, "expected 4 reachable states, got 3"
        ):
            certify_state_machine(TRAP_TRANSITIONS, 0, expected_reachable_size=4)
        with self.assertRaisesRegex(
            CertificateError, "expected_reachable_size must be a positive integer"
        ):
            certify_state_machine(TRAP_TRANSITIONS, 0, expected_reachable_size=0)

    def test_two_generators_reach_all_four_states(self) -> None:
        transitions = ((1, 0, 3, 2), (2, 3, 0, 1))
        certificate = certify_state_machine(transitions, 0)
        self.assertEqual(certificate.state_count, 4)
        self.assertEqual(
            certificate.entries,
            ((0, ()), (1, (0,)), (2, (1,)), (3, (1, 0))),
        )
        for state, word in certificate.entries:
            self.assertEqual(_simulate_states(transitions, 0, word), state)

    def test_duplicate_generators_do_not_change_the_closure(self) -> None:
        single = certify_state_machine(((1, 2, 0),), 0)
        duplicate = certify_state_machine(((1, 2, 0), (1, 2, 0)), 0)
        self.assertEqual(single.entries, ((0, ()), (1, (0,)), (2, (0, 0))))
        self.assertEqual(
            duplicate.entries, ((0, ()), (1, (0,)), (2, (0, 0)))
        )

    def test_start_other_than_zero(self) -> None:
        certificate = certify_state_machine(TRAP_TRANSITIONS, 1)
        self.assertEqual(certificate.start, 1)
        self.assertEqual(
            certificate.entries, ((0, (1,)), (1, ()), (2, (0,)))
        )
        for state, word in certificate.entries:
            self.assertEqual(_simulate_states(TRAP_TRANSITIONS, 1, word), state)

    def test_empty_transition_list(self) -> None:
        certificate = certify_state_machine([], 2, state_count=5)
        self.assertEqual(certificate.state_count, 5)
        self.assertEqual(certificate.transitions, ())
        self.assertEqual(certificate.entries, ((2, ()),))
        self.assertEqual(certificate.transition_names, ())
        verify_state_machine_certificate(certificate)
        source = render_state_machine_lean(certificate)
        self.assertIn("abbrev N : Nat := 5", source)
        self.assertIn("abbrev transitions : List (Trans N) := []", source)
        self.assertIn("def startState : Fin N := 2", source)
        self.assertIn("reachableStates_card : (stateFinset stateCertificate).card = 1", source)

    def test_empty_transition_list_requires_state_count(self) -> None:
        with self.assertRaisesRegex(CertificateError, "state_count is required"):
            certify_state_machine([], 0)
        with self.assertRaisesRegex(CertificateError, "start must be a state"):
            certify_state_machine([], 5, state_count=5)

    def test_transition_names_are_stored_and_validated(self) -> None:
        certificate = certify_state_machine(
            COUNTER_TRANSITIONS, 0, transition_names=("advance", "reset")
        )
        self.assertEqual(certificate.transition_names, ("advance", "reset"))
        with self.assertRaisesRegex(CertificateError, "got 2 transition names for 1 items"):
            certify_state_machine(((1, 2, 0),), 0, transition_names=("a", "b"))
        with self.assertRaisesRegex(CertificateError, "transition names must be distinct"):
            certify_state_machine(COUNTER_TRANSITIONS, 0, transition_names=("a", "a"))
        with self.assertRaisesRegex(CertificateError, "plain Lean identifier"):
            certify_state_machine(COUNTER_TRANSITIONS, 0, transition_names=("bad name", "ok"))
        with self.assertRaisesRegex(CertificateError, "sequence of identifiers"):
            certify_state_machine(COUNTER_TRANSITIONS, 0, transition_names="ab")

    def test_namespace_is_validated(self) -> None:
        with self.assertRaisesRegex(CertificateError, "namespace"):
            certify_state_machine(
                COUNTER_TRANSITIONS, 0, namespace="Bad Namespace"
            )

    def test_invalid_state_counts_are_rejected(self) -> None:
        for bad in (0, -1, True, 1.5, "3"):
            with self.assertRaisesRegex(CertificateError, "state_count must be a positive integer"):
                certify_state_machine(COUNTER_TRANSITIONS, 0, state_count=bad)  # type: ignore[arg-type]

    def test_invalid_transitions_are_rejected(self) -> None:
        with self.assertRaisesRegex(CertificateError, "transition 1 has 2 entries, expected 3"):
            certify_state_machine(((1, 2, 0), (0, 0)), 0)
        with self.assertRaisesRegex(CertificateError, r"entry 2=3 is outside 0\.\.2"):
            certify_state_machine(((1, 2, 3),), 0)
        with self.assertRaisesRegex(CertificateError, r"entry 0=-1 is outside 0\.\.2"):
            certify_state_machine(((-1, 0, 0),), 0)
        with self.assertRaisesRegex(CertificateError, "must be an integer state"):
            certify_state_machine(((1, True, 0),), 0)
        with self.assertRaisesRegex(CertificateError, "must be an integer state"):
            certify_state_machine(((1, "x", 0),), 0)
        with self.assertRaisesRegex(CertificateError, "must be a sequence of states"):
            certify_state_machine((5,), 0)  # type: ignore[arg-type]
        with self.assertRaisesRegex(CertificateError, "must be a sequence of states"):
            certify_state_machine(("abc",), 0)  # type: ignore[arg-type]
        with self.assertRaisesRegex(
            CertificateError, "state_count must be a positive integer, got 0"
        ):
            certify_state_machine(((),), 0)

    def test_invalid_start_is_rejected(self) -> None:
        for bad in (3, -1, True, 1.5, "0"):
            with self.assertRaisesRegex(CertificateError, r"start must be a state in 0\.\.2"):
                certify_state_machine(COUNTER_TRANSITIONS, bad)  # type: ignore[arg-type]

    def test_aliases(self) -> None:
        self.assertIs(build_state_machine_certificate, certify_state_machine)


class StateMachineVerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = certify_state_machine(COUNTER_TRANSITIONS, 0)
        cls.entries = cls.certificate.entries

    def _replace(self, **changes) -> StateMachineCertificate:
        return dataclasses.replace(self.certificate, **changes)

    def test_accepts_valid_certificate_and_explicit_machine(self) -> None:
        verify_state_machine_certificate(self.certificate)
        verify_state_machine_certificate(
            self.certificate, COUNTER_TRANSITIONS, 0
        )
        verify_state_machine_certificate(
            self.certificate, transitions=COUNTER_TRANSITIONS
        )
        verify_state_machine_certificate(self.certificate, start=0)

    def test_rejects_empty_certificate(self) -> None:
        with self.assertRaisesRegex(CertificateError, "empty"):
            verify_state_machine_certificate(self._replace(entries=()))

    def test_rejects_swapped_witness_words(self) -> None:
        corrupted = self._replace(
            entries=((0, ()), (1, (0, 0)), (2, (0,)))
        )
        with self.assertRaisesRegex(CertificateError, "ends at state 2, not 1"):
            verify_state_machine_certificate(corrupted)

    def test_rejects_unknown_transition_index(self) -> None:
        corrupted = self._replace(entries=((0, ()), (1, (5,))))
        with self.assertRaisesRegex(CertificateError, "unknown transition index 5"):
            verify_state_machine_certificate(corrupted)
        negative = self._replace(entries=((0, ()), (1, (-1,))))
        with self.assertRaisesRegex(CertificateError, "unknown transition index -1"):
            verify_state_machine_certificate(negative)

    def test_rejects_non_integer_transition_index(self) -> None:
        corrupted = self._replace(entries=((0, ()), (1, (True,))))
        with self.assertRaisesRegex(CertificateError, "integer transition indices"):
            verify_state_machine_certificate(corrupted)

    def test_rejects_non_sequence_word(self) -> None:
        corrupted = self._replace(entries=((0, ()), (1, 0)))
        with self.assertRaisesRegex(CertificateError, "word must be a sequence"):
            verify_state_machine_certificate(corrupted)  # type: ignore[arg-type]

    def test_rejects_duplicate_states(self) -> None:
        corrupted = self._replace(entries=self.entries + ((0, ()),))
        with self.assertRaisesRegex(CertificateError, "duplicate the same state"):
            verify_state_machine_certificate(corrupted)

    def test_rejects_missing_start(self) -> None:
        corrupted = self._replace(entries=((1, (0,)), (2, (0, 0))))
        with self.assertRaisesRegex(CertificateError, "start state is not listed"):
            verify_state_machine_certificate(corrupted)

    def test_rejects_list_that_is_not_closed(self) -> None:
        corrupted = self._replace(entries=((0, ()), (1, (0,))))
        with self.assertRaisesRegex(CertificateError, "not closed under transition 0"):
            verify_state_machine_certificate(corrupted)

    def test_rejects_out_of_range_states(self) -> None:
        corrupted = self._replace(entries=((0, ()), (7, (0,))))
        with self.assertRaisesRegex(CertificateError, r"state 7 outside 0\.\.2"):
            verify_state_machine_certificate(corrupted)

    def test_rejects_wrong_explicit_machine(self) -> None:
        with self.assertRaisesRegex(CertificateError, "ends at state 0, not 1"):
            verify_state_machine_certificate(
                self.certificate, ((0, 1, 2), (0, 0, 0)), 0
            )
        with self.assertRaisesRegex(CertificateError, "ends at state 2, not 0"):
            verify_state_machine_certificate(
                self.certificate, ((1, 2, 0), (0, 0, 0)), 2
            )
        with self.assertRaisesRegex(CertificateError, "unknown transition index 0"):
            verify_state_machine_certificate(self.certificate, (), 0)
        with self.assertRaisesRegex(CertificateError, "start must be a state"):
            verify_state_machine_certificate(self.certificate, start=7)

    def test_explicit_transitions_override_stored_ones(self) -> None:
        with self.assertRaisesRegex(CertificateError, "ends at state 2, not 1"):
            verify_state_machine_certificate(
                self.certificate, ((2, 0, 1), (0, 0, 0)), 0
            )

    def test_rejects_out_of_range_state_count_in_certificate(self) -> None:
        corrupted = self._replace(state_count=2)
        with self.assertRaisesRegex(CertificateError, "transition 0 has 3 entries, expected 2"):
            verify_state_machine_certificate(corrupted)

    def test_rejects_out_of_range_start_in_certificate(self) -> None:
        corrupted = self._replace(start=5)
        with self.assertRaisesRegex(CertificateError, r"start must be a state in 0\.\.2"):
            verify_state_machine_certificate(corrupted)


class StateMachineRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = certify_state_machine(
            COUNTER_TRANSITIONS,
            0,
            transition_names=("advance", "reset"),
            namespace="F2ToyGenericCertificates.Examples.ThreeStateCounter",
        )
        cls.source = render_state_machine_lean()

    def test_rendered_source_has_certificate_and_theorems(self) -> None:
        source = self.source
        for needle in (
            "namespace F2ToyGenericCertificates.Examples.ThreeStateCounter",
            "abbrev N : Nat := 3",
            "def advance : Trans N := ![1, 2, 0]",
            "def reset : Trans N := ![0, 0, 0]",
            "abbrev transitions : List (Trans N) := [advance, reset]",
            "def startState : Fin N := 0",
            "def stateCertificate : StateCert transitions :=",
            "  (0, []),\n  (1, [0]),\n  (2, [0, 0])",
            "theorem stateCertificate_check : checkSM transitions startState stateCertificate = true := by decide",
            "theorem reachableStates_card : (stateFinset stateCertificate).card = 3",
            "theorem reachableStates_iff (s : Fin N) :",
            "Reach transitions startState s ↔ s ∈ stateFinset stateCertificate",
            "exact (checkSM_sound stateCertificate_check).1 s",
            "end F2ToyGenericCertificates.Examples.ThreeStateCounter",
        ):
            self.assertIn(needle, source)

    def test_rendered_source_has_no_forbidden_constructs_in_code(self) -> None:
        _assert_no_forbidden(self, self.source)
        self.assertIn("by decide", _strip_lean_comments(self.source))

    def test_certificate_only_render_omits_checker(self) -> None:
        section = render_state_machine_lean(
            self.certificate, include_checker=False
        )
        self.assertTrue(section.startswith("/-! ## Generated finite state machine certificate"))
        self.assertNotIn("theorem checkSM_sound", section)
        self.assertIn("def stateCertificate : StateCert transitions :=", section)
        self.assertTrue(self.source.endswith(section))
        checker = GENERIC_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
        self.assertTrue(self.source.startswith(checker))

    def test_render_refuses_invalid_certificate(self) -> None:
        corrupted = StateMachineCertificate(
            state_count=3,
            transitions=COUNTER_TRANSITIONS,
            start=0,
            entries=((0, ()),),
        )
        with self.assertRaisesRegex(CertificateError, "not closed under transition 0"):
            render_state_machine_lean(corrupted)

    def test_unreachable_state_renders_only_reachable_entries(self) -> None:
        certificate = certify_state_machine(TRAP_TRANSITIONS, 0)
        source = render_state_machine_lean(certificate, include_checker=False)
        self.assertIn("abbrev N : Nat := 4", source)
        self.assertIn("reachableStates_card : (stateFinset stateCertificate).card = 3", source)
        self.assertNotIn("(3, [", source)

    def test_custom_names_and_namespace(self) -> None:
        certificate = certify_state_machine(
            ((1, 0, 3, 2), (2, 3, 0, 1)),
            0,
            transition_names=("flipLow", "flipHigh"),
            namespace="F2ToyGenericCertificates.CustomBits",
        )
        source = render_state_machine_lean(certificate)
        for needle in (
            "namespace F2ToyGenericCertificates.CustomBits",
            "def flipLow : Trans N := ![1, 0, 3, 2]",
            "def flipHigh : Trans N := ![2, 3, 0, 1]",
            "abbrev transitions : List (Trans N) := [flipLow, flipHigh]",
            "reachableStates_card : (stateFinset stateCertificate).card = 4",
            "end F2ToyGenericCertificates.CustomBits",
        ):
            self.assertIn(needle, source)

    def test_default_transition_names_when_absent(self) -> None:
        certificate = dataclasses.replace(
            certify_state_machine(((1, 2, 0),), 0), transition_names=None
        )
        source = render_state_machine_lean(certificate, include_checker=False)
        self.assertIn("def t0 : Trans N := ![1, 2, 0]", source)
        self.assertIn("abbrev transitions : List (Trans N) := [t0]", source)

    def test_render_refuses_bad_namespace(self) -> None:
        corrupted = dataclasses.replace(self.certificate, namespace="Bad Namespace")
        with self.assertRaisesRegex(CertificateError, "namespace"):
            render_state_machine_lean(corrupted)

    def test_embedded_checker_matches_source_tree(self) -> None:
        self.assertEqual(
            GENERIC_CHECKER_SOURCE,
            GENERIC_CHECKER_PATH.read_text(encoding="utf-8"),
        )

    def test_render_uses_embedded_checker_without_lean_tree(self) -> None:
        with patch.object(certify, "GENERIC_CHECKER_PATH", MissingPath()):
            rendered = render_state_machine_lean(self.certificate)
        self.assertTrue(
            rendered.startswith(GENERIC_CHECKER_SOURCE.rstrip("\n") + "\n")
        )

    def test_checker_source_contains_key_theorems_and_no_forbidden_constructs(self) -> None:
        source = GENERIC_CHECKER_PATH.read_text(encoding="utf-8")
        _assert_no_forbidden(self, source)
        for needle in (
            "theorem checkSM_sound",
            "theorem stateFinset_card",
            "theorem checkMon_sound",
            "theorem monFinset_card",
            "theorem isMonoidTable_sound",
            "theorem isGroupTable_sound",
            "theorem groupCert_is_subgroup",
            "inductive Reach",
            "inductive MonClosure",
        ):
            self.assertIn(needle, source)
        # The linear checker must be untouched by the generic work.
        self.assertEqual(
            CHECKER_SOURCE,
            (REPO_ROOT / "lean" / "CertificateChecker.lean").read_text(
                encoding="utf-8"
            ),
        )
class FiniteMonoidBuildTests(unittest.TestCase):
    def test_cyclic_six_with_two_generators(self) -> None:
        table = cyclic_group_table(6)
        certificate = certify_finite_group(
            table, (2, 3), identity=0, expected_size=6
        )
        self.assertEqual(certificate.kind, "group")
        self.assertEqual(certificate.size, 6)
        self.assertEqual(certificate.generators, (2, 3))
        self.assertEqual(certificate.identity, 0)
        self.assertEqual(certificate.elements, (0, 1, 2, 3, 4, 5))
        self.assertEqual(certificate.entries[0], (0, ()))
        self.assertEqual(certificate.generator_names, ("g0", "g1"))
        self.assertEqual(certificate.namespace, DEFAULT_MONOID_NAMESPACE)
        for element, word in certificate.entries:
            self.assertEqual(_evaluate_monoid_word(table, 0, (2, 3), word), element)

    def test_cyclic_table_and_proper_subgroup(self) -> None:
        table = cyclic_group_table(4)
        full = certify_finite_group(table, (1,), identity=0)
        self.assertEqual(len(full.entries), 4)
        subgroup = certify_finite_group(table, (2,), identity=0)
        self.assertEqual(subgroup.entries, ((0, ()), (2, (0,))))
        self.assertEqual(subgroup.elements, (0, 2))
        self.assertEqual(len(set(subgroup.elements)), 2)
        self.assertEqual(full.entries, ((0, ()), (1, (0,)), (2, (0, 0)), (3, (0, 0, 0))))

    def test_symmetric_three_is_nonabelian_and_generated_by_two_elements(self) -> None:
        table = cyclic_group_table(6)  # sanity: cyclic table is abelian
        self.assertTrue(all(table[a][b] == table[b][a] for a in range(6) for b in range(6)))
        certificate = certify_finite_group(
            example_finite_monoids()[2].mul_table, (1, 3), identity=0
        )
        self.assertEqual(certificate.kind, "group")
        self.assertEqual(len(certificate.entries), 6)
        self.assertEqual(sorted(certificate.elements), [0, 1, 2, 3, 4, 5])
        self.assertEqual(certificate.mul_table[1][3], 5)
        self.assertEqual(certificate.mul_table[3][1], 2)
        for element, word in certificate.entries:
            self.assertEqual(
                _evaluate_monoid_word(certificate.mul_table, 0, (1, 3), word), element
            )
        verify_finite_monoid_certificate(certificate)

    def test_truncated_addition_is_a_monoid_but_not_a_group(self) -> None:
        table = ((0, 1, 2), (1, 2, 2), (2, 2, 2))
        certificate = certify_finite_monoid(table, (1,), identity=0)
        self.assertEqual(certificate.kind, "monoid")
        self.assertEqual(certificate.entries, ((0, ()), (1, (0,)), (2, (0, 0))))
        verify_finite_monoid_certificate(certificate)
        source = render_finite_monoid_lean(certificate)
        self.assertNotIn("mulTable_group_check", source)
        self.assertNotIn("generatedSubgroup_inv_mem", source)
        with self.assertRaisesRegex(CertificateError, "element 1 has no two-sided inverse"):
            certify_finite_group(table, (1,), identity=0)

    def test_empty_generator_list(self) -> None:
        table = cyclic_group_table(3)
        monoid = certify_finite_monoid(table, (), identity=0)
        self.assertEqual(monoid.entries, ((0, ()),))
        self.assertEqual(monoid.generator_names, ())
        group = certify_finite_group(table, (), identity=0)
        self.assertEqual(group.kind, "group")
        self.assertEqual(group.entries, ((0, ()),))
        verify_finite_monoid_certificate(monoid)
        verify_finite_monoid_certificate(group)

    def test_expected_size_is_checked(self) -> None:
        with self.assertRaisesRegex(
            CertificateError, "expected 5 elements in the generated closure, got 6"
        ):
            certify_finite_group(cyclic_group_table(6), (2, 3), expected_size=5)
        with self.assertRaisesRegex(CertificateError, "expected_size must be a positive integer"):
            certify_finite_group(cyclic_group_table(6), (1,), expected_size=0)

    def test_non_associative_table_is_rejected(self) -> None:
        bad = ((0, 1, 2), (1, 0, 0), (2, 0, 0))
        with self.assertRaisesRegex(
            CertificateError, r"not associative: \(1\*1\)\*2 = 2 but 1\*\(1\*2\) = 1"
        ):
            certify_finite_monoid(bad, (1,), identity=0)
        with self.assertRaisesRegex(CertificateError, "not associative"):
            certify_finite_group(bad, (1,), identity=0)

    def test_identity_law_failures_are_rejected(self) -> None:
        left_projection = ((0, 0), (1, 1))
        with self.assertRaisesRegex(CertificateError, "not a left identity: 0\\*1 != 1"):
            certify_finite_monoid(left_projection, (1,), identity=0)
        right_projection = ((0, 1), (0, 1))
        with self.assertRaisesRegex(CertificateError, "not a right identity: 1\\*0 != 1"):
            certify_finite_monoid(right_projection, (1,), identity=0)

    def test_invalid_tables_are_rejected(self) -> None:
        with self.assertRaisesRegex(CertificateError, "square non-empty table"):
            certify_finite_monoid((), (0,))
        with self.assertRaisesRegex(CertificateError, "square non-empty table"):
            certify_finite_monoid("ab", (0,))  # type: ignore[arg-type]
        with self.assertRaisesRegex(CertificateError, "square non-empty table"):
            certify_finite_monoid((1, 2), (0,))  # type: ignore[arg-type]
        with self.assertRaisesRegex(CertificateError, "row 1 has 1 entries, expected 2"):
            certify_finite_monoid(((0, 1), (1,)), (1,))
        with self.assertRaisesRegex(CertificateError, r"mul_table\[1\]\[1\]=2 is outside 0\.\.1"):
            certify_finite_monoid(((0, 1), (1, 2)), (1,))
        with self.assertRaisesRegex(CertificateError, r"mul_table\[0\]\[1\] must be an integer"):
            certify_finite_monoid(((0, "x"), (1, 0)), (1,))  # type: ignore[arg-type]
        with self.assertRaisesRegex(CertificateError, r"mul_table\[0\]\[1\] must be an integer"):
            certify_finite_monoid(((0, True), (1, 0)), (1,))  # type: ignore[arg-type]
        with self.assertRaisesRegex(CertificateError, r"mul_table\[0\]\[1\] must be an integer"):
            certify_finite_monoid(((0, 1.5), (1, 0)), (1,))  # type: ignore[arg-type]

    def test_invalid_identity_and_generators_are_rejected(self) -> None:
        table = cyclic_group_table(3)
        for bad in (3, -1, True, 1.5):
            with self.assertRaisesRegex(CertificateError, r"identity must be an element in 0\.\.2"):
                certify_finite_monoid(table, (1,), identity=bad)  # type: ignore[arg-type]
        for bad in (3, -1, True, "1", 1.5):
            with self.assertRaisesRegex(
                CertificateError, "generator 0 must be an element in 0..2"
            ):
                certify_finite_monoid(table, (bad,))  # type: ignore[arg-type]
        with self.assertRaisesRegex(CertificateError, "generators must be a sequence of elements"):
            certify_finite_monoid(table, "12")  # type: ignore[arg-type]
        with self.assertRaisesRegex(CertificateError, "generators must be a sequence of elements"):
            certify_finite_monoid(table, 1)  # type: ignore[arg-type]

    def test_generator_names_are_validated(self) -> None:
        table = cyclic_group_table(6)
        with self.assertRaisesRegex(CertificateError, "got 2 generator names for 1 items"):
            certify_finite_group(table, (1,), generator_names=("a", "b"))
        with self.assertRaisesRegex(CertificateError, "generator names must be distinct"):
            certify_finite_group(table, (1, 2), generator_names=("a", "a"))
        with self.assertRaisesRegex(CertificateError, "plain Lean identifier"):
            certify_finite_group(table, (1,), generator_names=("bad name",))
        with self.assertRaisesRegex(CertificateError, "sequence of identifiers"):
            certify_finite_group(table, (1, 2), generator_names="ab")

    def test_namespace_is_validated(self) -> None:
        with self.assertRaisesRegex(CertificateError, "namespace"):
            certify_finite_group(
                cyclic_group_table(3), (1,), namespace="Bad Namespace"
            )

    def test_cyclic_table_helper_validates_order(self) -> None:
        self.assertEqual(
            cyclic_group_table(2), ((0, 1), (1, 0))
        )
        for bad in (0, -1, True, 2.5, "3"):
            with self.assertRaisesRegex(CertificateError, "order must be a positive integer"):
                cyclic_group_table(bad)  # type: ignore[arg-type]

    def test_aliases(self) -> None:
        self.assertIs(build_finite_monoid_certificate, certify_finite_monoid)
        self.assertIs(build_finite_group_certificate, certify_finite_group)


class FiniteMonoidVerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.table = cyclic_group_table(4)
        cls.certificate = certify_finite_group(cls.table, (1,), identity=0)

    def _replace(self, **changes) -> FiniteMonoidCertificate:
        return dataclasses.replace(self.certificate, **changes)

    def test_accepts_valid_certificate_and_explicit_data(self) -> None:
        verify_finite_monoid_certificate(self.certificate)
        verify_finite_monoid_certificate(self.certificate, self.table, 0, (1,))
        verify_finite_monoid_certificate(
            self.certificate, mul_table=self.table, identity=0, generators=(1,)
        )

    def test_rejects_empty_certificate(self) -> None:
        with self.assertRaisesRegex(CertificateError, "empty"):
            verify_finite_monoid_certificate(self._replace(entries=()))

    def test_rejects_swapped_witness_words(self) -> None:
        corrupted = self._replace(
            entries=((0, ()), (1, (0, 0, 0)), (2, (0, 0)), (3, (0,)))
        )
        with self.assertRaisesRegex(CertificateError, "evaluates to 3, not 1"):
            verify_finite_monoid_certificate(corrupted)

    def test_rejects_unknown_or_bad_generator_index(self) -> None:
        corrupted = self._replace(entries=((0, ()), (1, (1,))))
        with self.assertRaisesRegex(CertificateError, "unknown generator index 1"):
            verify_finite_monoid_certificate(corrupted)
        negative = self._replace(entries=((0, ()), (1, (-1,))))
        with self.assertRaisesRegex(CertificateError, "unknown generator index -1"):
            verify_finite_monoid_certificate(negative)
        boolean = self._replace(entries=((0, ()), (1, (True,))))
        with self.assertRaisesRegex(CertificateError, "integer generator indices"):
            verify_finite_monoid_certificate(boolean)

    def test_rejects_non_sequence_word(self) -> None:
        corrupted = self._replace(entries=((0, ()), (1, 0)))
        with self.assertRaisesRegex(CertificateError, "word must be a sequence"):
            verify_finite_monoid_certificate(corrupted)  # type: ignore[arg-type]

    def test_rejects_duplicate_entries(self) -> None:
        corrupted = self._replace(
            entries=self.certificate.entries + ((0, ()),)
        )
        with self.assertRaisesRegex(CertificateError, "duplicate the same element"):
            verify_finite_monoid_certificate(corrupted)

    def test_rejects_missing_identity(self) -> None:
        corrupted = self._replace(
            entries=((1, (0,)), (2, (0, 0)), (3, (0, 0, 0)))
        )
        with self.assertRaisesRegex(CertificateError, "identity element is not listed"):
            verify_finite_monoid_certificate(corrupted)

    def test_rejects_list_that_is_not_closed(self) -> None:
        corrupted = self._replace(entries=((0, ()), (1, (0,))))
        with self.assertRaisesRegex(
            CertificateError, "not closed under left multiplication by generator 0"
        ):
            verify_finite_monoid_certificate(corrupted)

    def test_rejects_out_of_range_elements(self) -> None:
        corrupted = self._replace(entries=((0, ()), (7, (0,))))
        with self.assertRaisesRegex(CertificateError, r"element 7 outside 0\.\.3"):
            verify_finite_monoid_certificate(corrupted)

    def test_rejects_wrong_explicit_generators_or_identity(self) -> None:
        with self.assertRaisesRegex(CertificateError, "unknown generator index 0"):
            verify_finite_monoid_certificate(self.certificate, generators=())
        with self.assertRaisesRegex(CertificateError, "not a left identity"):
            verify_finite_monoid_certificate(self.certificate, identity=1)
        with self.assertRaisesRegex(CertificateError, r"element 3 outside 0\.\.2"):
            verify_finite_monoid_certificate(
                self.certificate, mul_table=cyclic_group_table(3)
            )
        with self.assertRaisesRegex(CertificateError, r"element 2 outside 0\.\.1"):
            verify_finite_monoid_certificate(
                self.certificate, mul_table=((0, 1), (1, 0))
            )

    def test_forged_kind_is_rejected(self) -> None:
        monoid = certify_finite_monoid(
            ((0, 1, 2), (1, 2, 2), (2, 2, 2)), (1,), identity=0
        )
        forged = dataclasses.replace(monoid, kind="group")
        with self.assertRaisesRegex(CertificateError, "element 1 has no two-sided inverse"):
            verify_finite_monoid_certificate(forged)
        ring = dataclasses.replace(monoid, kind="ring")
        with self.assertRaisesRegex(CertificateError, "kind must be 'monoid' or 'group'"):
            verify_finite_monoid_certificate(ring)

    def test_forged_group_with_non_associative_table_is_rejected(self) -> None:
        bad = ((0, 1, 2), (1, 0, 0), (2, 0, 0))
        forged = FiniteMonoidCertificate(
            mul_table=bad,
            identity=0,
            generators=(1,),
            entries=((0, ()),),
            kind="group",
        )
        with self.assertRaisesRegex(CertificateError, "not associative"):
            verify_finite_monoid_certificate(forged)

    def test_hand_built_valid_certificate_without_names(self) -> None:
        certificate = FiniteMonoidCertificate(
            mul_table=cyclic_group_table(2),
            identity=0,
            generators=(1,),
            entries=((0, ()), (1, (0,))),
            generator_names=None,
            namespace="F2ToyGenericCertificates.Z2",
            kind="group",
        )
        verify_finite_monoid_certificate(certificate)
        source = render_finite_monoid_lean(certificate)
        self.assertIn("def g0 : Fin M := 1", source)
        self.assertIn("abbrev generators : List (Fin M) := [g0]", source)


class FiniteMonoidRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.monoid = example_finite_monoids()[0]
        cls.group = example_finite_monoids()[1]
        cls.symmetric = example_finite_monoids()[2]
        cls.source = render_finite_monoid_lean()

    def test_default_render_is_the_truncated_monoid(self) -> None:
        source = self.source
        for needle in (
            "namespace F2ToyGenericCertificates.Examples.TruncatedAddition",
            "abbrev M : Nat := 3",
            "def mulTable : MulTable M :=",
            "!![0, 1, 2; 1, 2, 2; 2, 2, 2]",
            "def one : Fin M := 0",
            "def succ : Fin M := 1",
            "abbrev generators : List (Fin M) := [succ]",
            "def monoidCertificate : MonCert generators :=",
            "  (0, []),\n  (1, [0]),\n  (2, [0, 0])",
            "theorem monoidCertificate_check : checkMon mulTable one monoidCertificate = true := by decide",
            "theorem mulTable_monoid_check : isMonoidTable mulTable one = true := by decide",
            "theorem generatedClosure_card : (monFinset monoidCertificate).card = 3",
            "theorem generatedClosure_iff (x : Fin M) :",
            "MonClosure mulTable one generators x ↔ x ∈ monFinset monoidCertificate",
            "theorem generatedSubmonoid_mul_mem {x y : Fin M}",
            "end F2ToyGenericCertificates.Examples.TruncatedAddition",
        ):
            self.assertIn(needle, source)
        self.assertNotIn("mulTable_group_check", source)
        self.assertNotIn("generatedSubgroup_inv_mem", source)

    def test_group_render_contains_group_axioms_and_subgroup_theorems(self) -> None:
        source = render_finite_monoid_lean(self.group)
        for needle in (
            "namespace F2ToyGenericCertificates.Examples.CyclicSix",
            "abbrev M : Nat := 6",
            "!![0, 1, 2, 3, 4, 5; 1, 2, 3, 4, 5, 0; 2, 3, 4, 5, 0, 1; 3, 4, 5, 0, 1, 2; 4, 5, 0, 1, 2, 3; 5, 0, 1, 2, 3, 4]",
            "def two : Fin M := 2",
            "def three : Fin M := 3",
            "abbrev generators : List (Fin M) := [two, three]",
            "theorem mulTable_group_check : isGroupTable mulTable one = true := by decide",
            "theorem generatedClosure_card : (monFinset monoidCertificate).card = 6",
            "theorem generatedSubgroup_inv_mem {x : Fin M}",
            "groupCert_is_subgroup monoidCertificate_check mulTable_group_check",
            "end F2ToyGenericCertificates.Examples.CyclicSix",
        ):
            self.assertIn(needle, source)
        _assert_no_forbidden(self, source)

    def test_symmetric_group_render(self) -> None:
        source = render_finite_monoid_lean(self.symmetric)
        self.assertIn("namespace F2ToyGenericCertificates.Examples.SymmetricThree", source)
        self.assertIn("def swap : Fin M := 1", source)
        self.assertIn("def cycle : Fin M := 3", source)
        self.assertIn("generatedClosure_card : (monFinset monoidCertificate).card = 6", source)
        self.assertIn("mulTable_group_check : isGroupTable mulTable one = true := by decide", source)

    def test_certificate_only_render_omits_checker(self) -> None:
        section = render_finite_monoid_lean(self.group, include_checker=False)
        self.assertTrue(section.startswith("/-! ## Generated finite group certificate"))
        self.assertNotIn("theorem checkMon_sound", section)
        self.assertIn("def monoidCertificate : MonCert generators :=", section)
        self.assertTrue(render_finite_monoid_lean(self.group).endswith(section))
        checker = GENERIC_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
        self.assertTrue(render_finite_monoid_lean(self.group).startswith(checker))

    def test_render_refuses_invalid_certificate(self) -> None:
        table = cyclic_group_table(2)
        incomplete = FiniteMonoidCertificate(
            mul_table=table,
            identity=0,
            generators=(1,),
            entries=((0, ()),),
            kind="group",
        )
        with self.assertRaisesRegex(CertificateError, "not closed under left multiplication"):
            render_finite_monoid_lean(incomplete)
        bad_kind = dataclasses.replace(self.monoid, kind="ring")
        with self.assertRaisesRegex(CertificateError, "kind must be 'monoid' or 'group'"):
            render_finite_monoid_lean(bad_kind)

    def test_render_uses_embedded_checker_without_lean_tree(self) -> None:
        with patch.object(certify, "GENERIC_CHECKER_PATH", MissingPath()):
            rendered = render_finite_monoid_lean(self.group)
        self.assertTrue(
            rendered.startswith(GENERIC_CHECKER_SOURCE.rstrip("\n") + "\n")
        )

    def test_render_refuses_bad_namespace(self) -> None:
        corrupted = dataclasses.replace(self.monoid, namespace="Bad Namespace")
        with self.assertRaisesRegex(CertificateError, "namespace"):
            render_finite_monoid_lean(corrupted)

    def test_render_refuses_invalid_names(self) -> None:
        corrupted = dataclasses.replace(
            self.monoid, generator_names=("succ", "extra")
        )
        with self.assertRaisesRegex(CertificateError, "got 2 generator names for 1 items"):
            render_finite_monoid_lean(corrupted)


class GenericExamplesAndCliTests(unittest.TestCase):
    def test_builtin_examples(self) -> None:
        machines = example_state_machines()
        monoids = example_finite_monoids()
        self.assertEqual(
            [len(machine.entries) for machine in machines], [3, 3]
        )
        self.assertEqual([machine.state_count for machine in machines], [3, 4])
        self.assertEqual(
            [machine.namespace for machine in machines],
            [
                "F2ToyGenericCertificates.Examples.ThreeStateCounter",
                "F2ToyGenericCertificates.Examples.ThreeOfFourStates",
            ],
        )
        self.assertEqual([m.kind for m in monoids], ["monoid", "group", "group"])
        self.assertEqual([len(m.entries) for m in monoids], [3, 6, 6])
        self.assertEqual(
            [m.namespace for m in monoids],
            [
                "F2ToyGenericCertificates.Examples.TruncatedAddition",
                "F2ToyGenericCertificates.Examples.CyclicSix",
                "F2ToyGenericCertificates.Examples.SymmetricThree",
            ],
        )
        for machine in machines:
            verify_state_machine_certificate(machine)
        for monoid in monoids:
            verify_finite_monoid_certificate(monoid)

    def test_render_generic_examples_lean(self) -> None:
        source = render_generic_examples_lean()
        checker = GENERIC_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
        self.assertTrue(source.startswith(checker))
        self.assertEqual(source.count("## Generated finite"), 5)
        for needle in (
            "namespace F2ToyGenericCertificates.Examples.ThreeStateCounter",
            "namespace F2ToyGenericCertificates.Examples.ThreeOfFourStates",
            "namespace F2ToyGenericCertificates.Examples.TruncatedAddition",
            "namespace F2ToyGenericCertificates.Examples.CyclicSix",
            "namespace F2ToyGenericCertificates.Examples.SymmetricThree",
            "theorem stateCertificate_check",
            "theorem reachableStates_card",
            "theorem monoidCertificate_check",
            "theorem mulTable_group_check",
            "theorem generatedSubgroup_inv_mem",
        ):
            self.assertIn(needle, source)
        _assert_no_forbidden(self, source)
        section_only = render_generic_examples_lean(include_checker=False)
        self.assertTrue(section_only.startswith("/-! ## Generated finite state machine certificate"))
        self.assertNotIn("theorem checkSM_sound", section_only)
        self.assertEqual(section_only.count("## Generated finite"), 5)

    def test_cli_generic_stdout(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "f2toy.certify", "--generic"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, render_generic_examples_lean())

    def test_cli_generic_certificate_only_and_out(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "GenericExamples.lean"
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "f2toy.certify",
                    "--generic",
                    "--certificate-only",
                    "--out",
                    str(target),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            text = target.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("/-! ## Generated finite state machine certificate"))
            self.assertNotIn("theorem checkSM_sound", text)
            self.assertEqual(text, render_generic_examples_lean(include_checker=False))

    def test_cli_generic_rejects_problem_selection(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "f2toy.certify", "--generic", "--problem", "six-dim"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--generic cannot be combined with --problem", proc.stderr)

    def test_cli_default_is_still_the_linear_pipeline(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "f2toy.certify", "--certificate-only"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, render_examples_lean(include_checker=False))
        self.assertNotIn("reachableStates_card", proc.stdout)
        self.assertNotIn("generatedClosure_card", proc.stdout)


@unittest.skipUnless(
    os.environ.get("F2TOY_RUN_LEAN") == "1",
    "set F2TOY_RUN_LEAN=1 (and put lake on PATH) to run the Lean kernel check",
)
class GenericLeanIntegrationTests(unittest.TestCase):
    """Opt-in end-to-end tests: let ``lake env lean`` kernel-check the output."""

    def _lake(self) -> tuple[str, Path]:
        lake = shutil.which("lake")
        if lake is None:
            self.skipTest("lake is not on PATH")
        mathlib = Path(
            os.environ.get("F2TOY_MATHLIB4", REPO_ROOT.parent / "lean" / "mathlib4")
        )
        if not (mathlib / "lakefile.lean").exists():
            self.skipTest(f"mathlib4 checkout not found at {mathlib}")
        return lake, mathlib

    def _check(self, source: str) -> None:
        lake, mathlib = self._lake()
        with tempfile.TemporaryDirectory() as tmp:
            generated = Path(tmp) / "GeneratedGeneric.lean"
            generated.write_text(source, encoding="utf-8", newline="\n")
            proc = subprocess.run(
                [lake, "env", "lean", str(generated)],
                cwd=mathlib,
                capture_output=True,
                text=True,
                timeout=900,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_lake_accepts_generic_checker_and_examples(self) -> None:
        self._check(render_generic_examples_lean())

    def test_lake_accepts_custom_machine_and_group(self) -> None:
        machine = certify_state_machine(
            ((1, 0, 3, 2), (2, 3, 0, 1)),
            0,
            transition_names=("flipLow", "flipHigh"),
            namespace="F2ToyGenericCertificates.CustomBits",
        )
        group = certify_finite_group(
            cyclic_group_table(4),
            (2,),
            identity=0,
            generator_names=("two",),
            namespace="F2ToyGenericCertificates.CustomCyclicFour",
        )
        parts = []
        for section in (
            render_state_machine_lean(machine, include_checker=False),
            render_finite_monoid_lean(group, include_checker=False),
        ):
            parts.append(section)
        lake, mathlib = self._lake()
        with tempfile.TemporaryDirectory() as tmp:
            generated = Path(tmp) / "CustomGeneric.lean"
            checker = GENERIC_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
            generated.write_text(
                checker + "\n" + "\n".join(parts), encoding="utf-8", newline="\n"
            )
            proc = subprocess.run(
                [lake, "env", "lean", str(generated)],
                cwd=mathlib,
                capture_output=True,
                text=True,
                timeout=900,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()

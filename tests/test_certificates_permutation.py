"""Tests for permutation-generator group certificates in ``f2toy.certify``.

Covers validation of permutations, composition, breadth-first closure with
witness words, multiplication-table construction and cross-checks, the Python
verifier, the rendered Lean sections (generic table checker plus the
permutation-realization extension), the built-in examples, the CLI
``--permutation`` mode and the opt-in Lean kernel integration.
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
from f2toy._certificate_checker import GENERIC_CHECKER_SOURCE
from f2toy.certify import (
    DEFAULT_PERMUTATION_NAMESPACE,
    GENERIC_CHECKER_PATH,
    PERMUTATION_CHECKER_SOURCE,
    CertificateError,
    FiniteMonoidCertificate,
    PermutationGroup,
    PermutationGroupCertificate,
    build_permutation_group_certificate,
    certify_permutation_group,
    compose_permutations,
    example_permutation_groups,
    permutation_group,
    render_examples_lean,
    render_generic_examples_lean,
    render_permutation_examples_lean,
    render_permutation_group_lean,
    verify_permutation_certificate,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
BLOCK_COMMENT = re.compile(r"/-.*?-/", re.DOTALL)
LINE_COMMENT = re.compile(r"--[^\n]*")

CYCLE6 = (1, 2, 3, 4, 5, 0)
CYCLE3 = (1, 2, 0)
SWAP3 = (1, 0, 2)
S3_GENERATORS = (CYCLE3, SWAP3)
IDENTITY6 = tuple(range(6))


def _strip_lean_comments(source: str) -> str:
    return LINE_COMMENT.sub("", BLOCK_COMMENT.sub("", source))


def _assert_no_forbidden(test: unittest.TestCase, source: str) -> None:
    code = _strip_lean_comments(source)
    test.assertNotIn("native_decide", code)
    test.assertNotIn("sorry", code)
    test.assertNotIn("admit", code)
    test.assertIsNone(re.search(r"\baxiom\b", code))


def _evaluate_perm_word(generators, word):
    value = tuple(range(len(generators[0]))) if generators else None
    for index in reversed(word):
        value = compose_permutations(generators[index], value)
    return value


@dataclasses.dataclass
class MissingPath:
    """A Path-like object whose read_text fails like a wheel without lean/."""

    def read_text(self, *args, **kwargs):
        raise FileNotFoundError("no source-tree lean directory")


class PermutationComposeTests(unittest.TestCase):
    def test_composition_convention(self) -> None:
        # (left ∘ right)(i) = left[right[i]]: right is applied first.
        self.assertEqual(compose_permutations(CYCLE3, SWAP3), (2, 1, 0))
        self.assertEqual(compose_permutations(SWAP3, CYCLE3), (0, 2, 1))
        self.assertNotEqual(
            compose_permutations(CYCLE3, SWAP3), compose_permutations(SWAP3, CYCLE3)
        )
        self.assertEqual(compose_permutations(CYCLE3, tuple(range(3))), CYCLE3)
        self.assertEqual(compose_permutations(tuple(range(3)), CYCLE3), CYCLE3)

    def test_composition_rejects_bad_input(self) -> None:
        for left, right in (
            ((1, 2), (2, 1, 0)),
            ((1, 1), (0, 1)),
            ((0, 1), (0, 2)),
            ((0, 1), (0, True)),
            ("01", (0, 1)),
            ((0, 1), "01"),
            ((), ()),
            (None, (0, 1)),
        ):
            with self.assertRaises(CertificateError):
                compose_permutations(left, right)


class PermutationGroupBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.s3 = certify_permutation_group(
            3,
            S3_GENERATORS,
            generator_names=("cycle", "swap"),
            namespace="F2ToyPermutationCertificates.Tests.SymmetricThree",
        )

    def test_cyclic_six(self) -> None:
        group = permutation_group(6, [CYCLE6])
        self.assertEqual(group.degree, 6)
        self.assertEqual(group.generators, (CYCLE6,))
        self.assertEqual(group.size, 6)
        self.assertEqual(group.identity, 0)
        self.assertEqual(group.elements[0], IDENTITY6)
        self.assertEqual(
            group.elements,
            tuple(tuple((j + i) % 6 for j in range(6)) for i in range(6)),
        )
        self.assertEqual(group.words, ((), (0,), (0, 0), (0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0, 0)))
        self.assertEqual(group.generator_elements, (1,))
        self.assertEqual(
            group.mul_table,
            tuple(tuple((a + b) % 6 for b in range(6)) for a in range(6)),
        )
        for permutation, word in group.entries:
            self.assertEqual(_evaluate_perm_word([CYCLE6], word), permutation)
        for a in range(6):
            for b in range(6):
                self.assertEqual(
                    group.elements[group.mul_table[a][b]],
                    compose_permutations(group.elements[a], group.elements[b]),
                )

    def test_symmetric_three_structure(self) -> None:
        certificate = self.s3
        self.assertEqual(certificate.degree, 3)
        self.assertEqual(certificate.size, 6)
        self.assertEqual(certificate.generators, S3_GENERATORS)
        self.assertEqual(certificate.generator_elements, (3, 2))
        self.assertEqual(certificate.generator_names, ("cycle", "swap"))
        self.assertEqual(certificate.namespace, "F2ToyPermutationCertificates.Tests.SymmetricThree")
        self.assertEqual(certificate.identity, 0)
        self.assertEqual(certificate.elements[0], (0, 1, 2))
        self.assertEqual(len(set(certificate.elements)), 6)
        self.assertEqual(certificate.table_certificate.kind, "group")
        self.assertEqual(certificate.table_certificate.identity, 0)
        self.assertEqual(certificate.table_certificate.mul_table, certificate.mul_table)
        self.assertEqual(
            certificate.table_certificate.generators, certificate.generator_elements
        )
        self.assertEqual(
            certificate.table_certificate.generator_names, ("cycle", "swap")
        )
        # S_3 is non-abelian: table[1][3] != table[3][1] for suitable elements.
        self.assertNotEqual(certificate.mul_table[1][3], certificate.mul_table[3][1])
        for permutation, word in certificate.entries:
            self.assertEqual(_evaluate_perm_word(S3_GENERATORS, word), permutation)
        for position, (element, word) in enumerate(certificate.table_certificate.entries):
            self.assertEqual(certificate.elements[element], certificate.entries[position][0])
            self.assertEqual(_evaluate_perm_word(S3_GENERATORS, word), certificate.elements[element])
        # every element has an inverse in the set and the table is a group table
        for a in range(6):
            self.assertTrue(
                any(
                    certificate.mul_table[a][b] == 0 and certificate.mul_table[b][a] == 0
                    for b in range(6)
                )
            )

    def test_symmetric_three_bruteforce_agreement(self) -> None:
        # Independent enumeration of all 6 permutations by repeated composition.
        parsed = set()
        frontier = {(0, 1, 2)}
        while frontier:
            parsed |= frontier
            nxt = set()
            for p in frontier:
                for gen in S3_GENERATORS:
                    q = compose_permutations(gen, p)
                    if q not in parsed:
                        nxt.add(q)
            frontier = nxt
        self.assertEqual(set(self.s3.elements), parsed)
        self.assertEqual(self.s3.size, 6)

    def test_full_symmetric_four_and_alternating_four(self) -> None:
        s4 = permutation_group(4, [(1, 2, 3, 0), (1, 0, 2, 3)])
        self.assertEqual(s4.size, 24)
        a4 = permutation_group(4, [(1, 2, 0, 3), (1, 0, 3, 2)])
        self.assertEqual(a4.size, 12)
        self.assertTrue(set(a4.elements) < set(s4.elements))
        for group in (s4, a4):
            for a, left in enumerate(group.elements):
                for b, right in enumerate(group.elements):
                    self.assertEqual(
                        group.elements[group.mul_table[a][b]],
                        compose_permutations(left, right),
                    )
            self.assertEqual(len({word for word in group.words}), group.size)

    def test_subgroup_duplicate_and_trivial_generators(self) -> None:
        subgroup = permutation_group(4, [SWAP3 + (3,)])
        self.assertEqual(subgroup.size, 2)
        self.assertEqual(subgroup.elements, ((0, 1, 2, 3), (1, 0, 2, 3)))
        # duplicates are allowed and do not change the closure
        duplicated = permutation_group(3, [CYCLE3, CYCLE3, SWAP3])
        self.assertEqual(set(duplicated.elements), set(self.s3.elements))
        self.assertEqual(duplicated.size, 6)
        # empty generator list: trivial group on any positive degree
        trivial = permutation_group(4, [])
        self.assertEqual(trivial.size, 1)
        self.assertEqual(trivial.elements, ((0, 1, 2, 3),))
        self.assertEqual(trivial.words, ((),))
        self.assertEqual(trivial.mul_table, ((0,),))
        self.assertEqual(trivial.generator_elements, ())
        # identity generator also gives the trivial group
        identity_group = permutation_group(3, [(0, 1, 2)])
        self.assertEqual(identity_group.size, 1)
        self.assertEqual(identity_group.generator_elements, (0,))
        # degree 1 has only the identity
        one_point = permutation_group(1, [(0,)])
        self.assertEqual(one_point.size, 1)

    def test_certify_defaults_alias_and_expected_size(self) -> None:
        certificate = certify_permutation_group(6, [CYCLE6])
        self.assertEqual(certificate.namespace, DEFAULT_PERMUTATION_NAMESPACE)
        self.assertEqual(certificate.generator_names, ("g0",))
        self.assertEqual(certificate.size, 6)
        self.assertIsInstance(certificate, PermutationGroupCertificate)
        self.assertIsInstance(certificate.group, PermutationGroup)
        self.assertIsInstance(certificate.table_certificate, FiniteMonoidCertificate)
        alias = build_permutation_group_certificate(3, S3_GENERATORS)
        self.assertEqual(alias.elements, self.s3.elements)
        sized = certify_permutation_group(3, S3_GENERATORS, expected_size=6)
        self.assertEqual(sized.size, 6)
        with self.assertRaisesRegex(CertificateError, "expected 5 permutations"):
            certify_permutation_group(3, S3_GENERATORS, expected_size=5)
        with self.assertRaisesRegex(CertificateError, "expected 7 permutations"):
            permutation_group(3, S3_GENERATORS, expected_size=7)
        for bad in (0, -1, True, 2.0):
            with self.assertRaisesRegex(CertificateError, "expected_size"):
                permutation_group(3, [CYCLE3], expected_size=bad)

    def test_invalid_degrees_and_generators(self) -> None:
        for degree in (0, -1, True, False, 2.0, None):
            with self.assertRaisesRegex(CertificateError, "degree must be a positive integer"):
                permutation_group(degree, [])
        for generators in ("012", b"012", 5, None):
            with self.assertRaisesRegex(CertificateError, "generators must be a sequence"):
                permutation_group(3, generators)
        bad_generators = (
            ((1, 2),),
            ((1, 2, 3),),
            ((1, 1, 2),),
            ((0, 1, 4),),
            ((0, 1, -1),),
            ((0, 1, True),),
            ((0, 1, 2.0),),
            ("012",),
            (None,),
            (5,),
        )
        for generators in bad_generators:
            with self.assertRaisesRegex(CertificateError, "generator 0"):
                permutation_group(3, generators)
        with self.assertRaisesRegex(CertificateError, "generator 1"):
            permutation_group(3, [(0, 1, 2), (1, 1, 0)])
        with self.assertRaisesRegex(CertificateError, "generator 1"):
            permutation_group(3, [(0, 1, 2), (1, 0)])

    def test_generator_names_and_namespace_validation(self) -> None:
        with self.assertRaisesRegex(CertificateError, "generator names"):
            certify_permutation_group(3, S3_GENERATORS, generator_names=("only",))
        with self.assertRaisesRegex(CertificateError, "plain Lean identifier"):
            certify_permutation_group(3, S3_GENERATORS, generator_names=("bad name", "swap"))
        with self.assertRaisesRegex(CertificateError, "distinct"):
            certify_permutation_group(3, S3_GENERATORS, generator_names=("same", "same"))
        with self.assertRaisesRegex(CertificateError, "dotted Lean identifier"):
            certify_permutation_group(3, S3_GENERATORS, namespace="Bad Namespace")
        with self.assertRaisesRegex(CertificateError, "Lean namespace must be a non-empty"):
            certify_permutation_group(3, S3_GENERATORS, namespace="")
        with self.assertRaisesRegex(CertificateError, "generator names"):
            certify_permutation_group(3, [], generator_names=("extra",))


class PermutationVerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = certify_permutation_group(
            3,
            S3_GENERATORS,
            generator_names=("cycle", "swap"),
            namespace="F2ToyPermutationCertificates.Tests.VerifyS3",
        )

    def _replace(self, **changes):
        return dataclasses.replace(self.certificate, **changes)

    def _replace_group(self, **changes):
        return self._replace(group=dataclasses.replace(self.certificate.group, **changes))

    def test_verify_is_idempotent_and_accepts_same_generators(self) -> None:
        verify_permutation_certificate(self.certificate)
        verify_permutation_certificate(self.certificate, 3, S3_GENERATORS)
        verify_permutation_certificate(self.certificate, degree=3, generators=S3_GENERATORS)

    def test_verify_rejects_wrong_override(self) -> None:
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(self.certificate, degree=4)
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(self.certificate, generators=(CYCLE6,))
        with self.assertRaisesRegex(CertificateError, "generators"):
            verify_permutation_certificate(self.certificate, generators=(CYCLE3,))
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(self.certificate, generators=((1, 0, 2), CYCLE3))

    def test_verify_rejects_corrupted_group_data(self) -> None:
        group = self.certificate.group
        bad_elements = (group.elements[0],) + tuple(reversed(group.elements[1:]))
        corrupted = self._replace_group(elements=bad_elements)
        with self.assertRaisesRegex(CertificateError, "listed permutations"):
            verify_permutation_certificate(corrupted)
        corrupted = self._replace_group(words=tuple(reversed(group.words)))
        with self.assertRaisesRegex(CertificateError, "witness words"):
            verify_permutation_certificate(corrupted)
        bad_table = (tuple(reversed(group.mul_table[0])),) + group.mul_table[1:]
        corrupted = self._replace_group(mul_table=bad_table)
        with self.assertRaisesRegex(CertificateError, "multiplication table"):
            verify_permutation_certificate(corrupted)
        corrupted = self._replace_group(generator_elements=(0, 0))
        with self.assertRaisesRegex(CertificateError, "generator indices"):
            verify_permutation_certificate(corrupted)
        corrupted = self._replace_group(degree=4)
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(corrupted)
        corrupted = self._replace_group(generators=(CYCLE3,))
        with self.assertRaisesRegex(CertificateError, "generators"):
            verify_permutation_certificate(corrupted)

    def test_verify_rejects_corrupted_table_certificate(self) -> None:
        table = self.certificate.table_certificate
        with self.assertRaisesRegex(CertificateError, "kind='group'"):
            verify_permutation_certificate(
                self._replace(table_certificate=dataclasses.replace(table, kind="monoid"))
            )
        with self.assertRaisesRegex(CertificateError, "identity must be 0"):
            verify_permutation_certificate(
                self._replace(table_certificate=dataclasses.replace(table, identity=1))
            )
        bad_table = (tuple(reversed(table.mul_table[0])),) + table.mul_table[1:]
        with self.assertRaisesRegex(CertificateError, "multiplication table differs"):
            verify_permutation_certificate(
                self._replace(table_certificate=dataclasses.replace(table, mul_table=bad_table))
            )
        with self.assertRaisesRegex(CertificateError, "generator indices differ"):
            verify_permutation_certificate(
                self._replace(
                    table_certificate=dataclasses.replace(table, generators=(0, 0))
                )
            )
        with self.assertRaisesRegex(CertificateError, "must be a FiniteMonoidCertificate"):
            verify_permutation_certificate(self._replace(table_certificate=None))
        # corrupted witness word / dropped entry in the table certificate
        entries = table.entries
        bad_entries = ((entries[0][0], (0,)),) + entries[1:]
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(
                self._replace(
                    table_certificate=dataclasses.replace(table, entries=bad_entries)
                )
            )
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(
                self._replace(
                    table_certificate=dataclasses.replace(table, entries=entries[:-1])
                )
            )
        duplicated = entries + ((entries[0][0], ()),)
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(
                self._replace(
                    table_certificate=dataclasses.replace(table, entries=duplicated)
                )
            )
        # a word that is valid for the table but evaluates to another permutation
        swapped_entries = tuple(
            (element, (())) if element == 0 else (element, word)
            for element, word in entries
        )
        swapped_entries = list(swapped_entries)
        zero_entry = entries[0]
        one_entry = entries[1]
        swapped_entries[0] = (0, one_entry[1])
        swapped_entries[1] = (1, zero_entry[1])
        with self.assertRaises(CertificateError):
            verify_permutation_certificate(
                self._replace(
                    table_certificate=dataclasses.replace(
                        table, entries=tuple(swapped_entries)
                    )
                )
            )
        with self.assertRaisesRegex(CertificateError, "plain Lean identifier|generator names"):
            verify_permutation_certificate(
                self._replace(
                    table_certificate=dataclasses.replace(
                        table, generator_names=("bad name", "swap")
                    )
                )
            )
        with self.assertRaisesRegex(CertificateError, "dotted Lean identifier"):
            verify_permutation_certificate(
                self._replace(
                    table_certificate=dataclasses.replace(table, namespace="Bad Namespace")
                )
            )

    def test_verify_rejects_hand_built_broken_table(self) -> None:
        # A table certificate over the wrong table must not pass as a permutation one.
        other = certify_permutation_group(3, [CYCLE3], namespace="F2ToyPermutationCertificates.Tests.C3")
        with self.assertRaisesRegex(CertificateError, "multiplication table differs"):
            verify_permutation_certificate(
                self._replace(group=other.group)
            )
        # A valid C_3 certificate attached to the S_3 group data is inconsistent.
        with self.assertRaisesRegex(CertificateError, "multiplication table differs"):
            verify_permutation_certificate(
                self._replace(table_certificate=other.table_certificate)
            )


class PermutationRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = example_permutation_groups()[1]
        cls.source = render_permutation_group_lean(cls.certificate)
        cls.section = render_permutation_group_lean(
            cls.certificate, include_checker=False
        )

    def test_render_contains_checker_extension_and_section(self) -> None:
        checker = GENERIC_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
        self.assertTrue(self.source.startswith(checker))
        self.assertIn("namespace F2ToyPermutationCertificates", self.source)
        self.assertIn(PERMUTATION_CHECKER_SOURCE.strip("\n"), self.source)
        self.assertTrue(self.source.endswith(self.section))
        self.assertIn("namespace F2ToyPermutationCertificates.Examples.SymmetricThree", self.source)
        for needle in (
            "theorem permClosure_iff_of_cert",
            "theorem permEq_iff",
            "theorem nodupPerm_iff",
            "inductive PermClosure",
            "def checkPermRealization",
            "theorem monoidCertificate_check",
            "theorem mulTable_group_check",
            "theorem permRealization_check",
            "theorem generatedClosure_card",
            "theorem generatedClosure_iff",
            "theorem generatedSubmonoid_mul_mem",
            "theorem generatedSubgroup_inv_mem",
            "theorem permClosure_iff (p : Perm N)",
            "= true := by decide",
            "def permGenerators : Fin generators.length → Perm N",
            "def elemPerm : Fin M → Perm N",
        ):
            self.assertIn(needle, self.source)
        self.assertEqual(self.source.count("## Generated permutation group certificate"), 1)
        _assert_no_forbidden(self, self.source)

    def test_section_only_and_default_certificate(self) -> None:
        self.assertTrue(self.section.startswith("/-! ## Generated permutation group certificate"))
        self.assertNotIn("theorem checkSM_sound", self.section)
        self.assertNotIn("theorem permClosure_iff_of_cert", self.section)
        self.assertNotIn("theorem permEq_iff", self.section)
        self.assertNotIn("import Mathlib", self.section)
        default_source = render_permutation_group_lean()
        self.assertIn("F2ToyPermutationCertificates.Examples.CyclicSix", default_source)
        self.assertNotIn("Examples.SymmetricThree", default_source)

    def test_render_without_lean_tree_uses_embedded_checker(self) -> None:
        with patch.object(certify, "GENERIC_CHECKER_PATH", MissingPath()):
            rendered = render_permutation_group_lean(self.certificate)
        self.assertTrue(rendered.startswith(GENERIC_CHECKER_SOURCE.rstrip("\n") + "\n"))
        self.assertIn(PERMUTATION_CHECKER_SOURCE.strip("\n"), rendered)
        self.assertTrue(rendered.endswith(self.section))

    def test_render_refuses_corrupted_certificate(self) -> None:
        table = self.certificate.table_certificate
        corrupt_table = dataclasses.replace(
            table, entries=((table.entries[0][0], (0,)),) + table.entries[1:]
        )
        corrupted = dataclasses.replace(self.certificate, table_certificate=corrupt_table)
        with self.assertRaises(CertificateError):
            render_permutation_group_lean(corrupted)
        corrupt_group = dataclasses.replace(
            self.certificate.group, mul_table=((1, 0, 2, 3, 4, 5),) + self.certificate.mul_table[1:]
        )
        corrupted = dataclasses.replace(self.certificate, group=corrupt_group)
        with self.assertRaises(CertificateError):
            render_permutation_group_lean(corrupted)

    def test_builtin_examples_and_render_examples(self) -> None:
        examples = example_permutation_groups()
        self.assertEqual([e.degree for e in examples], [6, 3, 4])
        self.assertEqual([e.size for e in examples], [6, 6, 8])
        self.assertEqual(
            [e.namespace for e in examples],
            [
                "F2ToyPermutationCertificates.Examples.CyclicSix",
                "F2ToyPermutationCertificates.Examples.SymmetricThree",
                "F2ToyPermutationCertificates.Examples.DihedralFour",
            ],
        )
        self.assertEqual(
            [e.generator_names for e in examples],
            [("shift",), ("cycle", "swap"), ("rotation", "reflection")],
        )
        for example in examples:
            verify_permutation_certificate(example)
        source = render_permutation_examples_lean()
        checker = GENERIC_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
        self.assertTrue(source.startswith(checker))
        self.assertIn(PERMUTATION_CHECKER_SOURCE.strip("\n"), source)
        self.assertEqual(source.count("## Generated permutation group certificate"), 3)
        for namespace in (
            "F2ToyPermutationCertificates.Examples.CyclicSix",
            "F2ToyPermutationCertificates.Examples.SymmetricThree",
            "F2ToyPermutationCertificates.Examples.DihedralFour",
        ):
            self.assertIn(f"namespace {namespace}", source)
        _assert_no_forbidden(self, source)
        section_only = render_permutation_examples_lean(include_checker=False)
        self.assertTrue(section_only.startswith("/-! ## Generated permutation group certificate"))
        self.assertNotIn("theorem checkMon_sound", section_only)
        self.assertEqual(section_only.count("## Generated permutation group certificate"), 3)

    def test_checked_in_lean_file_is_generated_and_in_sync(self) -> None:
        checked_in = (REPO_ROOT / "lean" / "PermutationCertificates.lean").read_text(
            encoding="utf-8"
        )
        self.assertEqual(checked_in, render_permutation_examples_lean())
        self.assertEqual(
            (REPO_ROOT / "lean" / "GenericCertificates.lean").read_text(encoding="utf-8"),
            GENERIC_CHECKER_SOURCE,
        )
        _assert_no_forbidden(self, checked_in)

    def test_extension_has_no_forbidden_constructs(self) -> None:
        _assert_no_forbidden(self, PERMUTATION_CHECKER_SOURCE)
        for needle in (
            "def checkPermRealization",
            "inductive PermClosure",
            "theorem permClosure_iff_of_cert",
            "theorem evalPerm_of_evalMul",
        ):
            self.assertIn(needle, PERMUTATION_CHECKER_SOURCE)


class PermutationCliTests(unittest.TestCase):
    def test_cli_permutation_stdout(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "f2toy.certify", "--permutation"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, render_permutation_examples_lean())

    def test_cli_permutation_certificate_only_and_out(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "PermutationExamples.lean"
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "f2toy.certify",
                    "--permutation",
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
            self.assertTrue(text.startswith("/-! ## Generated permutation group certificate"))
            self.assertNotIn("theorem checkMon_sound", text)
            self.assertEqual(text, render_permutation_examples_lean(include_checker=False))

    def test_cli_permutation_conflicts_and_default_unchanged(self) -> None:
        for extra, message in (
            (["--problem", "six-dim"], "--permutation cannot be combined with --problem"),
            (["--generic"], "--permutation cannot be combined with --generic"),
        ):
            proc = subprocess.run(
                [sys.executable, "-m", "f2toy.certify", "--permutation", *extra],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(message, proc.stderr)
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
        self.assertNotIn("PermClosure", proc.stdout)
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
        self.assertNotIn("PermClosure", proc.stdout)


@unittest.skipUnless(
    os.environ.get("F2TOY_RUN_LEAN") == "1",
    "set F2TOY_RUN_LEAN=1 (and put lake on PATH) to run the Lean kernel check",
)
class PermutationLeanIntegrationTests(unittest.TestCase):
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
            generated = Path(tmp) / "GeneratedPermutation.lean"
            generated.write_text(source, encoding="utf-8", newline="\n")
            proc = subprocess.run(
                [lake, "env", "lean", str(generated)],
                cwd=mathlib,
                capture_output=True,
                text=True,
                timeout=900,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_lake_accepts_permutation_checker_and_examples(self) -> None:
        self._check(render_permutation_examples_lean())

    def test_lake_accepts_custom_trivial_and_cyclic_certificates(self) -> None:
        trivial = certify_permutation_group(
            4, [], namespace="F2ToyPermutationCertificates.CustomTrivial"
        )
        cyclic = certify_permutation_group(
            4,
            [(1, 2, 3, 0)],
            generator_names=("rot",),
            namespace="F2ToyPermutationCertificates.CustomCyclicFour",
        )
        source = render_permutation_examples_lean()
        source += "\n" + render_permutation_group_lean(trivial, include_checker=False)
        source += "\n" + render_permutation_group_lean(cyclic, include_checker=False)
        _assert_no_forbidden(self, source)
        self._check(source)


if __name__ == "__main__":
    unittest.main()

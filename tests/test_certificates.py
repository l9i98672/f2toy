"""Tests for the Python -> Lean certificate pipeline in ``f2toy.certify``."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from f2toy._certificate_checker import CHECKER_SOURCE
from f2toy.certify import (
    EXPECTED_AFFINE_SIZE,
    EXPECTED_LINEAR_SIZE,
    LEAN_CHECKER_PATH,
    PROBLEMS,
    THREE_DIM_AFFINE_SIZE,
    THREE_DIM_GENERATOR_NAMES,
    THREE_DIM_LINEAR_SIZE,
    CertificateError,
    LinearCertificate,
    affine_generators,
    build_certificate,
    get_problem,
    linear_generators,
    render_examples_lean,
    render_lean,
    three_dim_generators,
    verify_certificate,
)
from f2toy.finite import (
    AffineMap,
    LinearMap,
    affine_monoid,
    generated_affine_monoid,
    generated_linear_monoid,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_CERTIFICATES = REPO_ROOT / "lean" / "FiniteCertificates.lean"
BLOCK_COMMENT = re.compile(r"/-.*?-/", re.DOTALL)
LINE_COMMENT = re.compile(r"--[^\n]*")


def _strip_lean_comments(source: str) -> str:
    return LINE_COMMENT.sub("", BLOCK_COMMENT.sub("", source))


class BuildCertificateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = build_certificate()
        cls.rho, cls.mu = linear_generators()

    def test_certificate_has_six_elements_matching_f2toy(self) -> None:
        elements = self.certificate.elements
        self.assertEqual(len(elements), EXPECTED_LINEAR_SIZE)
        self.assertEqual(len(set(elements)), EXPECTED_LINEAR_SIZE)
        expected = generated_linear_monoid([self.rho, self.mu])
        self.assertEqual(sorted(elements, key=lambda m: m.images), expected)
        self.assertIn(LinearMap.identity(6), elements)

    def test_witness_words_evaluate_without_using_the_checker(self) -> None:
        generators = (self.rho, self.mu)
        for element, word in self.certificate.entries:
            value = LinearMap.identity(6)
            for index in reversed(word):
                self.assertIn(index, (0, 1))
                value = generators[index].compose(value)
            self.assertEqual(value, element)

    def test_named_words(self) -> None:
        by_element = dict(self.certificate.entries)
        self.assertEqual(by_element[LinearMap.identity(6)], ())
        self.assertEqual(by_element[self.rho], (0,))
        self.assertEqual(by_element[self.mu], (1,))
        self.assertEqual(by_element[self.mu.compose(self.mu)], (1, 1))

    def test_generators(self) -> None:
        self.assertEqual(self.rho, LinearMap.reversal(6))
        self.assertEqual(self.mu, LinearMap.mu(6))
        affine = affine_generators()
        self.assertEqual(len(affine), 66)
        for shift, generator in enumerate(affine[:64]):
            self.assertEqual(generator, AffineMap.translation(6, shift))
        self.assertEqual(affine[64], AffineMap(self.rho, 0))
        self.assertEqual(affine[65], AffineMap(self.mu, 0))

    def test_affine_cross_check_at_384(self) -> None:
        closure = generated_linear_monoid([self.rho, self.mu])
        from_linear = affine_monoid(6, closure)
        generated = generated_affine_monoid(affine_generators())
        self.assertEqual(len(from_linear), EXPECTED_AFFINE_SIZE)
        self.assertEqual(len(generated), EXPECTED_AFFINE_SIZE)
        self.assertEqual(set(from_linear), set(generated))
        self.assertEqual(len(set(from_linear)), EXPECTED_AFFINE_SIZE)

    def test_certificate_is_self_describing(self) -> None:
        self.assertEqual(self.certificate.dimension, 6)
        self.assertEqual(self.certificate.generators, (self.rho, self.mu))
        self.assertEqual(self.certificate.generator_names, ("rho", "mu"))
        self.assertEqual(self.certificate.namespace, "F2ToyCertificates")


class SecondExampleTests(unittest.TestCase):
    """The non-d=6 built-in example: reversal and shift on F_2^3."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = build_certificate(three_dim_generators())
        cls.rho, cls.shift = three_dim_generators()

    def test_three_dim_closure_has_20_elements(self) -> None:
        elements = self.certificate.elements
        self.assertEqual(self.certificate.dimension, 3)
        self.assertEqual(len(elements), THREE_DIM_LINEAR_SIZE)
        self.assertEqual(THREE_DIM_LINEAR_SIZE, 20)
        self.assertEqual(len(set(elements)), THREE_DIM_LINEAR_SIZE)
        expected = generated_linear_monoid([self.rho, self.shift])
        self.assertEqual(sorted(elements, key=lambda m: m.images), expected)
        self.assertIn(LinearMap.identity(3), elements)

    def test_three_dim_affine_closure_has_160_elements(self) -> None:
        closure = generated_linear_monoid([self.rho, self.shift])
        from_linear = affine_monoid(3, closure)
        generated = generated_affine_monoid(
            affine_generators(three_dim_generators())
        )
        self.assertEqual(THREE_DIM_AFFINE_SIZE, 160)
        self.assertEqual(len(from_linear), THREE_DIM_AFFINE_SIZE)
        self.assertEqual(len(generated), THREE_DIM_AFFINE_SIZE)
        self.assertEqual(set(from_linear), set(generated))

    def test_three_dim_words_evaluate(self) -> None:
        generators = (self.rho, self.shift)
        for element, word in self.certificate.entries:
            value = LinearMap.identity(3)
            for index in reversed(word):
                self.assertIn(index, (0, 1))
                value = generators[index].compose(value)
            self.assertEqual(value, element)

    def test_three_dim_affine_generators(self) -> None:
        affine = affine_generators(three_dim_generators())
        self.assertEqual(len(affine), 8 + 2)
        for shift, generator in enumerate(affine[:8]):
            self.assertEqual(generator, AffineMap.translation(3, shift))
        self.assertEqual(affine[8], AffineMap(self.rho, 0))
        self.assertEqual(affine[9], AffineMap(self.shift, 0))

    def test_verifies_with_explicit_generators(self) -> None:
        verify_certificate(self.certificate)
        verify_certificate(self.certificate, three_dim_generators())

    def test_builtin_problems_match(self) -> None:
        self.assertEqual(set(PROBLEMS), {"six-dim", "three-dim"})
        problem = get_problem("three-dim")
        self.assertEqual(problem.dimension, 3)
        self.assertEqual(problem.generator_names, THREE_DIM_GENERATOR_NAMES)
        built = problem.build()
        self.assertEqual(built.entries, self.certificate.entries)
        self.assertEqual(built.namespace, "F2ToyCertificates.ThreeDim")
        self.assertEqual(built.generator_names, THREE_DIM_GENERATOR_NAMES)
        with self.assertRaisesRegex(CertificateError, "unknown problem"):
            get_problem("no-such-problem")


class ArbitraryGeneratorsTests(unittest.TestCase):
    def test_single_generator_d2_cyclic_closure(self) -> None:
        companion = LinearMap((2, 3))
        certificate = build_certificate([companion], generator_names=("companion",))
        self.assertEqual(certificate.dimension, 2)
        self.assertEqual(len(certificate.entries), 3)
        self.assertEqual(
            sorted(certificate.elements, key=lambda m: m.images),
            generated_linear_monoid([companion]),
        )
        self.assertEqual(
            len(affine_monoid(2, generated_linear_monoid([companion]))), 3 * 4
        )
        verify_certificate(certificate, [companion])
        source = render_lean(certificate)
        self.assertIn("abbrev D : Nat := 2", source)
        self.assertIn("def companion : LM D :=", source)
        self.assertIn("abbrev generators : List (LM D) := [companion]", source)
        self.assertIn("(linFinset linearCertificate).card = 3", source)
        self.assertIn("(affSet (linFinset linearCertificate)).card = 12", source)

    def test_two_generators_d2_default_names(self) -> None:
        generators = (LinearMap((2, 1)), LinearMap((1, 3)))
        certificate = build_certificate(generators)
        self.assertEqual(len(certificate.entries), 6)
        self.assertEqual(certificate.generator_names, ("g0", "g1"))
        self.assertEqual(
            sorted(certificate.elements, key=lambda m: m.images),
            generated_linear_monoid(list(generators)),
        )
        self.assertEqual(
            len(generated_affine_monoid(affine_generators(generators))), 6 * 4
        )
        verify_certificate(certificate, generators)
        self.assertIn("abbrev generators : List (LM D) := [g0, g1]", render_lean(certificate))

    def test_empty_generator_list(self) -> None:
        certificate = build_certificate([], dimension=2)
        self.assertEqual(certificate.entries, ((LinearMap.identity(2), ()),))
        self.assertEqual(certificate.dimension, 2)
        self.assertEqual(certificate.generator_names, ())
        verify_certificate(certificate)
        verify_certificate(certificate, ())
        source = render_lean(certificate)
        self.assertIn("abbrev D : Nat := 2", source)
        self.assertIn("abbrev generators : List (LM D) := []", source)
        self.assertIn("(linFinset linearCertificate).card = 1", source)
        self.assertIn("(affSet (linFinset linearCertificate)).card = 4", source)

    def test_empty_generator_list_requires_dimension(self) -> None:
        with self.assertRaisesRegex(CertificateError, "dimension is required"):
            build_certificate([])

    def test_dimension_mismatch_rejected(self) -> None:
        with self.assertRaisesRegex(CertificateError, "dimension"):
            build_certificate([LinearMap.reversal(2), LinearMap.reversal(3)])
        with self.assertRaisesRegex(CertificateError, "dimension"):
            build_certificate(three_dim_generators(), dimension=4)

    def test_nonpositive_dimension_rejected(self) -> None:
        for bad in (0, -1, True):
            with self.assertRaisesRegex(CertificateError, "positive integer"):
                build_certificate([], dimension=bad)

    def test_expected_sizes_are_checked(self) -> None:
        with self.assertRaisesRegex(CertificateError, "expected 19 linear maps"):
            build_certificate(three_dim_generators(), expected_linear_size=19)
        with self.assertRaisesRegex(CertificateError, "expected 159 affine maps"):
            build_certificate(three_dim_generators(), expected_affine_size=159)

    def test_generator_names_are_validated(self) -> None:
        with self.assertRaisesRegex(CertificateError, "generator names"):
            build_certificate(three_dim_generators(), generator_names=("only",))
        with self.assertRaisesRegex(CertificateError, "distinct"):
            build_certificate(three_dim_generators(), generator_names=("x", "x"))
        with self.assertRaisesRegex(CertificateError, "Lean identifier"):
            build_certificate(three_dim_generators(), generator_names=("bad name", "ok"))

    def test_namespace_is_validated(self) -> None:
        with self.assertRaisesRegex(CertificateError, "namespace"):
            build_certificate(three_dim_generators(), namespace="Bad Namespace")
        with self.assertRaisesRegex(CertificateError, "namespace"):
            render_lean(LinearCertificate(entries=build_certificate().entries, namespace=""))


class VerifyCertificateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = build_certificate()
        cls.entries = cls.certificate.entries

    def test_accepts_valid_certificate_and_explicit_generators(self) -> None:
        verify_certificate(self.certificate)
        verify_certificate(self.certificate, linear_generators())

    def test_accepts_legacy_certificate_without_stored_generators(self) -> None:
        legacy = LinearCertificate(entries=self.entries)
        verify_certificate(legacy)
        verify_certificate(legacy, linear_generators())

    def test_rejects_empty_certificate(self) -> None:
        with self.assertRaisesRegex(CertificateError, "empty"):
            verify_certificate(LinearCertificate(entries=()))

    def test_rejects_swapped_witness_words(self) -> None:
        first, second = self.entries[0], self.entries[1]
        corrupted = LinearCertificate(
            entries=((first[0], second[1]), (second[0], first[1])) + self.entries[2:]
        )
        with self.assertRaisesRegex(CertificateError, "evaluates to a different map"):
            verify_certificate(corrupted)

    def test_rejects_unknown_generator_index(self) -> None:
        element = self.entries[0][0]
        corrupted = LinearCertificate(entries=((element, (2,)),) + self.entries[1:])
        with self.assertRaisesRegex(CertificateError, "unknown generator index"):
            verify_certificate(corrupted)

    def test_rejects_negative_and_non_integer_generator_index(self) -> None:
        element = self.entries[0][0]
        negative = LinearCertificate(entries=((element, (-1,)),) + self.entries[1:])
        with self.assertRaisesRegex(CertificateError, "unknown generator index"):
            verify_certificate(negative)
        boolean = LinearCertificate(entries=((element, (True,)),) + self.entries[1:])
        with self.assertRaisesRegex(CertificateError, "integer generator indices"):
            verify_certificate(boolean)

    def test_rejects_duplicate_entries(self) -> None:
        corrupted = LinearCertificate(entries=self.entries + (self.entries[0],))
        with self.assertRaisesRegex(CertificateError, "duplicate the same map"):
            verify_certificate(corrupted)

    def test_rejects_missing_identity(self) -> None:
        identity = LinearMap.identity(6)
        without_identity = tuple(
            entry for entry in self.entries if entry[0] != identity
        )
        self.assertEqual(len(without_identity), EXPECTED_LINEAR_SIZE - 1)
        with self.assertRaisesRegex(CertificateError, "identity map is not listed"):
            verify_certificate(LinearCertificate(entries=without_identity))

    def test_rejects_list_that_is_not_closed(self) -> None:
        _, mu = linear_generators()
        without_mu = tuple(entry for entry in self.entries if entry[0] != mu)
        with self.assertRaisesRegex(CertificateError, "not closed under left multiplication"):
            verify_certificate(LinearCertificate(entries=without_mu))

    def test_rejects_wrong_generators(self) -> None:
        rho, mu = linear_generators()
        with self.assertRaisesRegex(CertificateError, "evaluates to a different map"):
            verify_certificate(self.certificate, (mu, rho))
        with self.assertRaisesRegex(CertificateError, "dimension"):
            verify_certificate(self.certificate, (LinearMap.reversal(2), mu))

    def test_rejects_wrong_dimension_entry(self) -> None:
        certificate = get_problem("three-dim").build()
        corrupted = LinearCertificate(
            entries=certificate.entries + ((LinearMap.identity(2), ()),),
            generators=certificate.generators,
        )
        with self.assertRaisesRegex(CertificateError, "dimension"):
            verify_certificate(corrupted)

    def test_explicit_generators_override_stored_ones(self) -> None:
        certificate = get_problem("three-dim").build()
        with self.assertRaisesRegex(CertificateError, "unknown generator index"):
            verify_certificate(certificate, three_dim_generators()[:1])

    def test_rejects_dimensionless_non_default_legacy_certificate(self) -> None:
        certificate = get_problem("three-dim").build()
        with self.assertRaisesRegex(CertificateError, "stores no generators"):
            verify_certificate(LinearCertificate(entries=certificate.entries))

    def test_empty_generator_certificate_rejects_wrong_matrix(self) -> None:
        corrupted = LinearCertificate(
            entries=((LinearMap.reversal(2), ()),), generators=()
        )
        with self.assertRaisesRegex(CertificateError, "evaluates to a different map"):
            verify_certificate(corrupted)


class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = build_certificate()
        cls.source = render_lean()
        cls.examples = render_examples_lean()

    def test_rendered_source_has_certificate_and_theorems(self) -> None:
        for needle in (
            "abbrev D : Nat := 6",
            "def rho : LM D :=",
            "def mu : LM D :=",
            "abbrev generators : List (LM D) := [rho, mu]",
            "def linearCertificate : LinCert generators :=",
            "theorem linearCertificate_check : checkLin generators linearCertificate = true := by decide",
            "theorem linearClosure_card : (linFinset linearCertificate).card = 6",
            "theorem affineClosure_card : (affSet (linFinset linearCertificate)).card = 384",
            "theorem affineClosure_iff",
            "namespace F2ToyCertificates",
        ):
            self.assertIn(needle, self.source)

    def test_rendered_source_has_no_forbidden_constructs_in_code(self) -> None:
        code = _strip_lean_comments(self.source)
        self.assertNotIn("native_decide", code)
        self.assertNotIn("sorry", code)
        self.assertNotIn("admit", code)
        self.assertIsNone(re.search(r"\baxiom\b", code))
        self.assertIn("by decide", code)
        self.assertIn("\n  decide\n", code)

    def test_certificate_only_render_omits_checker(self) -> None:
        section = render_lean(self.certificate, include_checker=False)
        self.assertTrue(section.startswith("/-! ## Generated certificate"))
        self.assertNotIn("theorem checkLin_sound", section)
        self.assertIn("def linearCertificate : LinCert generators :=", section)
        self.assertTrue(self.source.endswith(section))

    def test_render_refuses_invalid_certificate(self) -> None:
        corrupted = LinearCertificate(entries=(self.certificate.entries[0],))
        with self.assertRaises(CertificateError):
            render_lean(corrupted)

    def test_checked_in_lean_files_are_generated_and_in_sync(self) -> None:
        checker = LEAN_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
        self.assertTrue(self.source.startswith(checker))
        self.assertTrue(self.examples.startswith(checker))
        self.assertEqual(
            LEAN_CERTIFICATES.read_text(encoding="utf-8"),
            self.examples,
        )
        three_dim = render_lean(get_problem("three-dim").build(), include_checker=False)
        self.assertEqual(self.examples, self.source + "\n" + three_dim)

    def test_examples_contain_both_problems(self) -> None:
        self.assertEqual(len(render_examples_lean(["six-dim"]).split("## Generated certificate")) - 1, 1)
        self.assertIn("namespace F2ToyCertificates.ThreeDim", self.examples)
        self.assertIn("abbrev D : Nat := 3", self.examples)
        self.assertIn("def shift : LM D :=", self.examples)
        self.assertIn("abbrev generators : List (LM D) := [rho, shift]", self.examples)
        self.assertIn("(linFinset linearCertificate).card = 20", self.examples)
        self.assertIn("(affSet (linFinset linearCertificate)).card = 160", self.examples)
        self.assertIn("end F2ToyCertificates.ThreeDim", self.examples)

    def test_rendered_custom_certificate(self) -> None:
        companion = LinearMap((2, 3))
        certificate = build_certificate(
            [companion],
            generator_names=("companion",),
            namespace="F2ToyCertificates.CyclicTwo",
        )
        source = render_lean(certificate)
        for needle in (
            "namespace F2ToyCertificates.CyclicTwo",
            "abbrev D : Nat := 2",
            "def companion : LM D :=",
            "abbrev generators : List (LM D) := [companion]",
            "theorem linearClosure_card : (linFinset linearCertificate).card = 3",
            "theorem affineClosure_card : (affSet (linFinset linearCertificate)).card = 12",
            "end F2ToyCertificates.CyclicTwo",
        ):
            self.assertIn(needle, source)
        code = _strip_lean_comments(source)
        for token in ("native_decide", "sorry", "admit"):
            self.assertNotIn(token, code)

    def test_checker_source_contains_no_forbidden_constructs(self) -> None:
        code = _strip_lean_comments(LEAN_CHECKER_PATH.read_text(encoding="utf-8"))
        for token in ("native_decide", "sorry", "admit"):
            self.assertNotIn(token, code)
        self.assertIsNone(re.search(r"\baxiom\b", code))
        self.assertIn("theorem affSet_card", code)
        self.assertIn("def genLM", code)
        self.assertIn("theorem affClosure_iff_mem", code)

    def test_embedded_checker_matches_source_tree(self) -> None:
        self.assertEqual(
            CHECKER_SOURCE,
            LEAN_CHECKER_PATH.read_text(encoding="utf-8"),
        )

    def test_render_uses_embedded_checker_without_lean_tree(self) -> None:
        from unittest.mock import patch

        import f2toy.certify as certify

        with patch.object(certify, "LEAN_CHECKER_PATH", MissingPath()):
            rendered = certify.render_lean(self.certificate)
        self.assertTrue(rendered.startswith(CHECKER_SOURCE.rstrip("\n")))

    def test_cli_writes_rendered_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "Generated.lean"
            proc = subprocess.run(
                [sys.executable, "-m", "f2toy.certify", "--out", str(target)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), self.examples)

    def test_cli_problem_selection(self) -> None:
        three_dim = render_lean(get_problem("three-dim").build())
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ThreeDim.lean"
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "f2toy.certify",
                    "--problem",
                    "three-dim",
                    "--out",
                    str(target),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), three_dim)
        proc = subprocess.run(
            [sys.executable, "-m", "f2toy.certify", "--problem", "six-dim"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, self.source)

    def test_cli_certificate_only_stdout(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "f2toy.certify", "--certificate-only"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(proc.stdout.startswith("/-! ## Generated certificate"))
        self.assertNotIn("theorem checkLin_sound", proc.stdout)
        self.assertIn("namespace F2ToyCertificates.ThreeDim", proc.stdout)


@unittest.skipUnless(
    os.environ.get("F2TOY_RUN_LEAN") == "1",
    "set F2TOY_RUN_LEAN=1 (and put lake on PATH) to run the Lean kernel check",
)
class LeanIntegrationTests(unittest.TestCase):
    """Opt-in end-to-end tests: let ``lake env lean`` kernel-check the output."""

    def _lake(self) -> tuple[str, Path]:
        lake = shutil.which("lake")
        if lake is None:
            self.skipTest("lake is not on PATH")
        mathlib = Path(os.environ.get("F2TOY_MATHLIB4", REPO_ROOT.parent / "lean" / "mathlib4"))
        if not (mathlib / "lakefile.lean").exists():
            self.skipTest(f"mathlib4 checkout not found at {mathlib}")
        return lake, mathlib

    def _check(self, source: str) -> None:
        lake, mathlib = self._lake()
        with tempfile.TemporaryDirectory() as tmp:
            generated = Path(tmp) / "Generated.lean"
            generated.write_text(source, encoding="utf-8", newline="\n")
            proc = subprocess.run(
                [lake, "env", "lean", str(generated)],
                cwd=mathlib,
                capture_output=True,
                text=True,
                timeout=900,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_lake_accepts_generated_file(self) -> None:
        self._check(render_examples_lean())

    def test_lake_accepts_custom_generated_file(self) -> None:
        companion = LinearMap((2, 3))
        certificate = build_certificate(
            [companion],
            generator_names=("companion",),
            namespace="F2ToyCertificates.CyclicTwo",
        )
        self._check(render_lean(certificate))


class MissingPath:
    """A Path-like object whose read_text fails like a wheel without lean/."""

    def read_text(self, *args, **kwargs):
        raise FileNotFoundError("no source-tree lean directory")


if __name__ == "__main__":
    unittest.main()

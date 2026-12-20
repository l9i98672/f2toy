"""Tests for the Python -> Lean certificate prototype in ``f2toy.certify``."""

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
    CertificateError,
    LinearCertificate,
    affine_generators,
    build_certificate,
    linear_generators,
    render_lean,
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


class VerifyCertificateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = build_certificate()
        cls.entries = cls.certificate.entries

    def test_accepts_valid_certificate_and_explicit_generators(self) -> None:
        verify_certificate(self.certificate)
        verify_certificate(self.certificate, linear_generators())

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


class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.certificate = build_certificate()
        cls.source = render_lean()

    def test_rendered_source_has_certificate_and_theorems(self) -> None:
        for needle in (
            "def linearCertificate : LinCert :=",
            "theorem linearCertificate_check : checkLin linearCertificate = true := by decide",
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
        self.assertIn("def linearCertificate : LinCert :=", section)
        self.assertTrue(self.source.endswith(section))

    def test_render_refuses_invalid_certificate(self) -> None:
        corrupted = LinearCertificate(entries=(self.certificate.entries[0],))
        with self.assertRaises(CertificateError):
            render_lean(corrupted)

    def test_checked_in_lean_files_are_generated_and_in_sync(self) -> None:
        checker = LEAN_CHECKER_PATH.read_text(encoding="utf-8").rstrip("\n") + "\n"
        self.assertTrue(self.source.startswith(checker))
        self.assertEqual(
            LEAN_CERTIFICATES.read_text(encoding="utf-8"),
            render_lean(self.certificate),
        )

    def test_checker_source_contains_no_forbidden_constructs(self) -> None:
        code = _strip_lean_comments(LEAN_CHECKER_PATH.read_text(encoding="utf-8"))
        for token in ("native_decide", "sorry", "admit"):
            self.assertNotIn(token, code)
        self.assertIsNone(re.search(r"\baxiom\b", code))
        self.assertIn("theorem affSet_card", code)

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
            self.assertEqual(target.read_text(encoding="utf-8"), self.source)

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


@unittest.skipUnless(
    os.environ.get("F2TOY_RUN_LEAN") == "1",
    "set F2TOY_RUN_LEAN=1 (and put lake on PATH) to run the Lean kernel check",
)
class LeanIntegrationTests(unittest.TestCase):
    """Opt-in end-to-end test: let ``lake env lean`` kernel-check the output."""

    def test_lake_accepts_generated_file(self) -> None:
        lake = shutil.which("lake")
        if lake is None:
            self.skipTest("lake is not on PATH")
        mathlib = Path(os.environ.get("F2TOY_MATHLIB4", REPO_ROOT.parent / "lean" / "mathlib4"))
        if not (mathlib / "lakefile.lean").exists():
            self.skipTest(f"mathlib4 checkout not found at {mathlib}")
        with tempfile.TemporaryDirectory() as tmp:
            generated = Path(tmp) / "Generated.lean"
            generated.write_text(render_lean(), encoding="utf-8", newline="\n")
            proc = subprocess.run(
                [lake, "env", "lean", str(generated)],
                cwd=mathlib,
                capture_output=True,
                text=True,
                timeout=600,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


class MissingPath:
    """A Path-like object whose read_text fails like a wheel without lean/."""

    def read_text(self, *args, **kwargs):
        raise FileNotFoundError("no source-tree lean directory")


if __name__ == "__main__":
    unittest.main()

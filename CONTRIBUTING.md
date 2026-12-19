# Contributing to f2toy

Thank you for considering a contribution. f2toy is a small educational/research
toy project: correctness and honesty about boundaries matter more than adding
larger-sounding claims.

## Development setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\python -m pip install -e ".[dev]"
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m ruff check f2toy tests
.venv/bin/python -m mypy f2toy
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m coverage run -m unittest discover -s tests
.venv/bin/python -m coverage report
```

Runtime code has no third-party dependencies. The `dev` extra installs
`hypothesis`, `coverage`, `ruff` and `mypy`.

## Pull requests

- Keep changes small and focused; add a regression test for every bug fix.
- Do not claim a theorem, p-adic Hodge construction or formalization beyond
  what is implemented and tested. If a layer is a toy or restricted kernel,
  say so in the docstring and docs.
- Update `README.md` / `CHANGELOG.md` if behavior, public API or test count
  changes.
- Preserve the existing `unittest` suite; property tests live in
  `tests/test_properties.py` and require the dev extra.
- For a mathematical bug, include a minimal reproducible example, the expected
  value and the source/reference used for the expected value.

## Scope boundaries

- True \(B_{\mathrm{dR}}\)/\(B_{\mathrm{cris}}\)/comparison theorems are not
  implemented. See `PERIOD.md`, `HODGE` sections in `README.md` and `AXIOMS.md`.
- The Lean file `lean/F2Toy.lean` currently covers only the finite-layer core.
- Do not add network calls or runtime third-party dependencies to the core
  package without discussing them first.

## Reporting issues

Use the GitHub issue templates. For name/content provenance questions, see
[PROVENANCE.md](PROVENANCE.md) and [PUBLIC_CHECK.md](PUBLIC_CHECK.md).

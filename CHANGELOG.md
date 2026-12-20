# Changelog

## 0.63.0 — finite-tape Lean encoding and canonical step-cost semantics
- Added lean/TuringCost.lean: finite-support tape config, tagged token encoding, encoding injectivity, encoded step and CostOperator orbit theorem; 6 theorem/lemma declarations; 499 total Lean declarations; 17 core modules.
- Added f2toy/cost_semantics.py: StepCost canonical deterministic set-image semantics (cost of cost = T(T(S)), cost^n = T^n(S)); 4 tests; total Python tests 408 (6 skipped), coverage 97%.
- Added COST_SEMANTICS.md and updated TURING.md/README/LEAN_MODULE_MAP; no claims about general nondeterministic or transfinite semantics.

## 0.62.0 — Lean formalization of finite CostOperator orbits and Turing-step lift
- Added lean/SetCost.lean: exists_eventually_periodic, finset_cost_orbit_eventually_periodic, deterministicOperator and iterate/singleton run theorems (6 theorem/lemma declarations); no sorry/custom axioms.
- Added SetCost to lakefile and F2ToyAll (16 core modules); total Lean declarations 493.
- Total Python tests remain 404 (6 skipped by default), coverage 97%.

## 0.61.0 — run history as a set-valued cost and higher-order orbit
- Added TuringRunCost, TuringMachine.run_cost and parallel_operator: the full run history is a frozenset that can be passed to any CostOperator; 2 tests.
- TURING.md documents the higher-order orbit (history -> {15} -> {1} fixed for busy_beaver_3) and subset transition.
- Total tests 404 (6 Lean integration tests skipped by default), coverage 97%; no Lean changes.

## 0.60.0 — macro-step batching for the Turing toy
- Added TuringMachine.step_n and accelerated_operator(k) to batch k elementary transitions into one outer CostOperator step; halt is absorbing, real step count is unchanged; 2 tests.
- Total tests 402 (6 Lean integration tests skipped by default), coverage 97%; TURING.md updated.

## 0.59.0 — set-encoded Turing machine toy
- Added f2toy/turing.py: configurations encoded as frozensets, CostOperator step, halting fixed point/cycle detection, binary increment machine, standard 3-state Busy Beaver (6 ones in 14 steps); 5 tests.
- Added TURING.md; total tests 400 (6 Lean integration tests skipped by default), coverage 97%; no Lean changes.

## 0.58.0 — set-valued cost operator and orbit toy
- Added f2toy/set_cost.py: CostOperator maps finite sets to finite sets, supports repeated cost-of-cost iteration, cycle/fixed-point detection and step-budgeted infinite towers; 5 tests.
- Added SET_COST.md explaining the formal model, fixed points/cycles/infinite-chains, and boundaries (not an ATG theorem).
- Total tests 395 (6 Lean integration tests skipped by default), coverage 97%; no Lean theorem changes.

## 0.57.0 — finite ATG toy with arbitrary value sets and error envelope
- Added SharedIndex(values=...) for arbitrary finite value sets (bits = log2(values)); binary SharedIndex API unchanged.
- Added f2toy/atg.py: wire_length, wire_cost, wire_network_cost, dilate_layout, finite_error_envelope; 4 new tests, total 390 tests (6 Lean integration tests skipped by default), coverage 97%.
- Added ATG_FINITE_TOY.md mapping the finite toy to OpenAI ATG/BSD usage and documenting boundaries; no Lean theorem or claim about BSD.

## 0.56.0 — permutation-group certificates, quadratic character sums, library cleanup
- Added certify_permutation_group / PermutationCertificates.lean: builds finite group table and Lean certificate from permutation generators (Z/6, S3, D4 examples); 27 new tests, total 386 tests (6 Lean integration skipped by default), coverage 97%.
- Added QuadraticCharacterSums.lean (37 theorem) and research note: square-root trichotomy, quadratic character orthogonality/shifted/Jacobi sums, Legendre specializations.
- Further dedup FrobeniusLiftMembership (940 -> 663 lines) via imports; F2ToyAll now imports 15 core modules; LEAN_MODULE_MAP updated.
- CI lean/tests/pages/publish; Lean declarations 487; no runtime API changes.

## 0.55.0 — generic finite certificates and primitive-root counts
- Extended f2toy/certify.py to arbitrary finite state machines and arbitrary finite monoids/groups (full multiplication table, generators, BFS witness words); added GenericCertificates.lean (29 theorem/lemma) and tests/test_certificates_generic.py (83 tests); 5 built-in examples (3-state counter, 4-state reachable subset, truncated addition monoid, Z/6 group, S3 nonabelian group).
- Added PrimitiveRoots.lean (23 theorem): order distribution of units in finite fields, primitive root existence and count φ(q-1), d-torsion count gcd(d,q-1), specialized to ZMod p and GaloisField p n. Added PRIMITIVE_ROOTS_RESEARCH.md.
- Lean CI/tests; total tests 359 (4 Lean integration tests skipped by default), coverage 98%; Lean declarations 390; lake/F2ToyAll include new modules; no changes to existing runtime APIs.

## 0.54.0 — generalized certificates, lifted Frobenius nonmembership, Lean dedup
- Generalized certificate pipeline (f2toy/certify.py + CertificateChecker.lean) to arbitrary finite dimension d and linear generator lists; added a second 3-dim example (20 linear / 160 affine), weights 50 certificate tests; total 276 tests (2 Lean integration tests skipped by default).
- Added lean/FrobeniusLiftMembership.lean (72 theorem/lemma): for k>=1, lifted Frobenius sigma_k is not in the monoid generated by lifted rho,mu; completes NOTES.md item 3. Added FROBENIUS_LIFT_MEMBERSHIP_RESEARCH.md.
- Deduplicated Lean modules per LEAN_MODULE_MAP (FrobeniusNotInL imports F2Toy, WilsonComposite imports WilsonGeneral/WilsonTwo, QuadraticResidues imports NumberTheory, FrobeniusFixedField family imports; compatibility aliases retained); LEAN_MODULE_MAP updated.
- Lean CI/tests/pages/publish; no runtime changes to existing f2toy APIs; coverage 98%.

## 0.53.0 — self-contained certificate renderer
- Embedded lean/CertificateChecker.lean in f2toy/_certificate_checker.py; render_lean now falls back to embedded source when the source-tree lean/ directory is absent, so installed wheels can render certificates.
- Added 2 tests (embedded checker matches source; fallback render without lean tree): 251 tests total (1 Lean integration test skipped by default), coverage 98%; docs updated.

## 0.52.0 — proof-producing computation certificate prototype
- Added f2toy/certify.py, CERTIFICATES.md and tests/test_certificates.py: Python builds a finite linear-monoid certificate (6 elements / 384 affine maps), emits Lean source, and checks it with Lean kernel reduction; no native_decide/no sorry.
- Added lean/CertificateChecker.lean and generated lean/FiniteCertificates.lean; 23 new tests (249 total, 1 skipped unless Lean env), coverage 98%.
- Added lean/F2ToyAll.lean unified import entrypoint and LEAN_MODULE_MAP.md dependency/duplication audit; Lake targets include F2ToyAll, FiniteCertificates and CertificateChecker.
- No changes to existing mathematical content; Lean core remains 206 public theorem/lemma.

## 0.51.0 — general fixed field and 2-adic lifted Frobenius order
- Added lean/FrobeniusFixedFieldK.lean (14 theorem/lemma): for arbitrary d,k, fixed points of Frobenius^k form a Subfield; cardinality 2^gcd(d,k) for d != 0, connecting to frobenius_fixed_card.
- Added lean/FrobeniusLift.lean (61 theorem/lemma): R_k = (ZMod 2^k)[X]/(X^6+X+1), irreducibility certificate, alpha order 63 in F_64, Henselian unique root, lifted Frobenius sigma_k with sigma_k^6 = id and no smaller positive iterate; main theorem frobenius_lift_order.
- Added FROBENIUS_LIFT_RESEARCH.md; Lake targets now 11 modules; Lean theorem/lemma count 199; local compile and CI success; no runtime/test changes (226 tests, 99% coverage).

## 0.50.0 — general composite-modulus Wilson classification
- Added lean/WilsonComposite.lean (23 theorem): for n >= 1, product of all units in ZMod n equals -1 iff n is 1, 2, 4, p^k or 2*p^k (odd prime p, k>=1); otherwise 1. Covers 2-torsion product, CRT coprime factors, 2*odd, odd prime powers and 2^k (k>=3).
- Added WILSON_COMPOSITE_RESEARCH.md; Lake default targets now include 9 modules; Lean theorem/lemma count 124; local compile and CI success; no runtime/test changes (226 tests, 99% coverage).

## 0.49.0 — Frobenius not in L and p=2 Wilson
- Added lean/FrobeniusNotInL.lean (28 theorem/lemma): for any bijection State ≃ GaloisField 2 6, the transferred Frobenius is not one of the six sixMap elements; Frobenius not in L; Frobenius order 6 in F64.
- Added lean/WilsonTwo.lean (15 theorem): generalized Wilson for 2^k: product of units is -1 for k<=2 and 1 for k>=3; complete involution classification for k>=3 (4 solutions), with k=1,2 handled explicitly.
- Added FROBENIUS_NOT_IN_L_RESEARCH.md; Lake default targets now include 8 modules; Lean theorem/lemma count 101; local compile and CI success; no runtime/test changes (226 tests, 99% coverage).

## 0.48.0 — fixed field, quadratic residues, generalized Wilson
- Added lean/FrobeniusFixedField.lean (13 theorem/lemma): Frobenius fixed points form a Subfield, equals the prime subfield, card 2.
- Added lean/QuadraticResidues.lean (5 theorem): number of squares in ZMod p including 0 is (p+1)/2; nonsquares (p-1)/2; -1 criterion mod 4 via Euler criterion.
- Added lean/WilsonGeneral.lean (10 theorem + WILSON_RESEARCH.md): product of all units in ZMod (p^k) is -1 for odd p, k>=1; involution classification and k=2 corollary.
- Lake default targets include 3 new modules; Lean theorem/lemma count 58; local compile and CI success; no runtime/test changes (226 tests, 99% coverage).

## 0.47.0 — square-count theorem in units of ZMod p
- Added card_squares_units: for an odd prime p, exactly (p-1)/2 units of ZMod p are squares of units; proof via cyclic unit group image cardinality (not a direct wrapper).
- Lean theorem count 30; local NumberTheory.lean compile exit 0. No runtime/test changes.

## 0.46.0 — original Frobenius fixed-point theorem
- Added frobenius_fixed_eq_zero_or_one to Frobenius.lean: the fixed points of x -> x^2 on GaloisField 2 d are exactly 0 and 1; proof from x*(x-1)=0, not a direct Mathlib wrapper.
- Lean theorem count 29; local compile passes. No runtime/test changes.

## 0.45.0 — elementary number-theory Lean bridge
- Added lean/NumberTheory.lean with 5 named theorems wrapping Mathlib: Fermat little theorem (ZMod and Nat.ModEq), Euler totient theorem, Wilson theorem, Euler criterion; no new axioms, local Lean 4.36.0 compile passes.
- Added NumberTheory to Lake default targets; Lean theorem count 23 -> 28; updated README, lean/README, docs and PROOF_LEDGER. No runtime/test changes (226 tests, 99% coverage).

## 0.44.0 — exhaustive n=8 minimum-edge proof and structure research
- Added PRICE_FAMILY_MIN_EDGES.md + PRICE_FAMILY_RESEARCH_TOOL.py: enumerated all 12346 n=8 unlabeled simple graphs (11117 connected); simultaneous induced+connected price-multiset collision has minimum 11 edges, unique pair at 11; not global min across all n (n=10 trees collide with 9 edges).
- Added PRICE_FAMILY_STRUCTURE.md: A/B structural invariants, graded distribution still collides, vertex-deleted deck separates, weighted/parallel/hyperedge examples and Proposition W (superincreasing weights + vertex-count grading).
- Linked summaries in README and docs/math/price-profile.md; no runtime/test changes (226 tests, 99% coverage).

## 0.43.0 — sparser n=8 collision example
- Updated PRICE_FAMILY_EXHAUSTIVE.md and price-profile docs: the n=8 connected non-isomorphic pair now has 11 edges (not 19) and collides for both induced and connected price multisets; m=9,10 not found but not exhaustive, so minimum edge count remains open.
- No runtime/test changes (226 tests, 99% coverage).

## 0.42.0 — n=8 price-family collision found
- Extended PRICE_FAMILY_EXHAUSTIVE.md: n=8 connected non-isomorphic pair (19 edges) collides for both induced and connected price multisets; since n<=7 is exhaustively collision-free, n=8 is the minimal general simple-graph collision size.
- Updated docs/math/price-profile.md summary; no runtime/test changes (226 tests, 99% coverage).

## 0.41.0 — exhaustive price-family research
- Added PRICE_FAMILY_EXHAUSTIVE.md: all unlabeled simple graphs up to n=7 have distinct induced/connected price multisets; cut spectrum first collides at n=5; trees distinguish up to n=9, first collision at n=10 (one pair), n=11 has 3/4 collision pairs.
- Added research summary to docs/math/price-profile.md; no runtime/test changes (226 tests, 99% coverage).

## 0.40.0 — Lean CI enabled and first green run
- Added `.github/workflows/lean.yml` (paths on lean/**, pinned actions/checkout, elan toolchain install, mathlib cache get, lake build; timeout 60 min).
- GitHub Actions run 50501748596 succeeded: mathlib cache download/decompress ~2 min, lake build completed 4213 jobs; Lean 23 theorems now covered by CI.
- Updated README/LEAN_NEXT_STEPS/PROOF_LEDGER/docs statements; no runtime/test changes, suite stays 226 tests/99% coverage.

## 0.39.0 — closing benchmarks, docs audit fixes, sdist Lean config
- Benchmarks expanded to 44 entries (26 primary + 18 auxiliary), adding 16 anchors/profile benchmarks; baseline resampled for 0.38.0/0.39.0 code.
- Fixed final-audit doc inconsistencies (layout export notes, multianchor export note, coverage-gaps snapshot wording, quickstart 99%, Lean/Frobenius in docs/index).
- MANIFEST.in now ships lean/lakefile.toml, lean/lean-toolchain, lean/lake-manifest.json so sdist can build Lean package.
- Added FINAL_AUDIT.md; suite remains 226 tests, 99% coverage.

## 0.38.0 — more coverage-gap tests (soft/adelic/selfref/abelian)
- Added 4 more tests to tests/test_coverage_gaps.py: soft word enumeration/validation, adelic vp/log_height, selfref constructor/cache, abelian validation.
- Suite now 226 tests, coverage 99%; adelic.py and soft.py now 100%, selfref.py 99%.

## 0.37.0 — coverage-gap regression tests
- Added `tests/test_coverage_gaps.py` with 11 targeted tests for previously uncovered non-defensive paths: affine_fixed_points nonempty branch, LinearMap/AffineMap helpers, field fallback tables, hodge rational-root boundaries and _fil_dim, CRT degenerate moduli, Dirichlet character powers/inverse, PriceModel.total and validation.
- Suite now 222 tests, coverage 98%; no runtime API changes.
- Updated COVERAGE_GAPS.md with the new snapshot.

## 0.36.0 — multi-anchor layouts, price-family profiles, Lean formalization
- Added `layout_anchors.py`: three-anchor Fermat-Weber formulas (vertex and Fermat cases), four-anchor convex quadrilateral star = diagonal sum, anchor-hull lower bound, numeric single-free-vertex toy; proofs/references in docs and MULTIANCHOR_RESEARCH.md.
- Added `price_profile.py`: price multiset, subset-price multiset, cut-capacity spectrum, induced-price profile (Mobius inversion), induced/connected price multiset, and explicit 10-vertex non-isomorphic tree collision.
- Added 6 theorems/claims (25–30; ledger now 30) and 50 tests across the two new modules (suite now 211).
- Lean: extended F2Toy.lean with idempotent/unit/affine-closure theorems; added Frobenius.lean (Frobenius order d, fixed-field size 2^gcd(d,k)); package Lake config; 23 Lean theorems total, no CI change yet (LEAN_NEXT_STEPS.md).
- Benchmarks: 28 entries including arc-length and hypergraph/global/diameter layout; coverage audit in COVERAGE_GAPS.md; 4 new exports (total 97 names). No runtime behavior changes in existing modules.

## 0.35.0 — hypergraph and diameter-normalized layout theorems; polar arc-length measure
- Extended `PolarCostMeasure` with `measure="arc_length"` / `radial_prime` (backwards-compatible angle default), finite-difference fallback, raw vs total-arc-length normalization, and new tests.
- Extended `layout.py`: `anchored_hypergraph_min_cut`, `minimum_anchored_hypergraph_price`, `global_min_cut`, `minimum_diameter_price`; proofs in CONJECTURES.md theorems 23–24 and LAYOUT_RESEARCH.md.
- Exported four new layout functions at top level (83 names). Added new-module benchmarks and updated docs/math/index.md.
- Suite now 161 tests, 95% coverage; docs and benchmark notes updated.

## 0.34.0 — minimum anchored layout = minimum cut
- Added `f2toy.layout`: `anchored_min_cut`, `minimum_anchored_price` (Edmonds-Karp max-flow) for TensorGraphs with two-party indices only.
- Proved theorem 22: with two anchors fixed at distance 1, minimum total bit-weighted edge price equals minimum source-sink cut capacity; collapsing each cut side attains it.
- Added `docs/math/layout.md`, 4 tests (suite now 140; coverage 95%) and exports (79 names).

## 0.33.0 — fifth proof batch (finite fields, primitive characters, period actions)
- Added fifth batch to `CONJECTURES.md`: Frobenius order d and fixed-field size 2^gcd(d,k); primitive character count via Möbius inversion; sign action and toy Frobenius as Q-algebra automorphisms.
- Updated `PROOF_LEDGER.md` (21 explicit toy claims). No runtime API changes; suite remains 136 tests, 95% coverage.

## 0.32.0 — fourth proof batch and proof ledger
- Added fourth batch to `CONJECTURES.md`: regular-polygon/collinear price formulas, finite-field log/antilog table correctness, truncated/Laurent ring inverses and units, TensorGraph structural-cache consistency.
- Added `PROOF_LEDGER.md`: maps all hand-proven toy claims to proof locations and separates them from Lean scope, test-only checks and out-of-scope claims.
- No runtime API changes; suite remains 136 tests, 95% coverage.

## 0.31.0 — path/cycle/price monotonicity conjectures
- Added third batch to `CONJECTURES.md`: path price triangle inequality, closed-cycle length >= 2*diameter, hyperedge price monotonicity under convex-hull inclusion, and shifted-circle average cost.
- Added 3 tests (suite now 136; coverage remains 95%).

## 0.30.0 — structural query cache for TensorGraph
- Cached `adjacency()`, `degree_sequence()`, `incidence()`, `binary_edges()` and `hyperedges()`; topology changes invalidate lazily and the next query rebuilds once.
- Local 100-edge benchmark: `adjacency` 22.6 µs → 0.23 µs, `degree_sequence` 28.6 µs → 0.05 µs, `incidence` 15.4 µs → 0.24 µs (warm queries; returns copies where mutable).
- Tests remain 133; `tensor_graph.py` coverage 100%.

## 0.29.0 — conjecture proofs for polar measures and TensorGraph
- Added second batch of toy conjectures/proofs to `CONJECTURES.md`: radial mean-area inequality, focus-origin ellipse average, truncated parabola integral, path-star price collision and subdivision invariance, and TensorGraph cache consistency.
- Added 4 tests (suite now 133; coverage remains 95%).

## 0.28.0 — incremental TensorGraph cache
- Added `TensorGraph.add_index`, `remove_index`, `add_vertex`, `move_vertex`, `remove_vertex`.
- Cached per-index prices and the total; adding an index computes only the new price, moving a vertex recomputes only its incident indices. Public layout/indices are read-only views to keep caches valid.
- Added incremental update/validation tests (suite now 129) and updated TensorGraph docs.

## 0.27.0 — tensor graph and polar optimizations
- Added `TensorGraph` and `SharedIndex`: a decorated graph/hypergraph object that preserves layout, shared-index incidence and per-index offsets/prices. Path (P4) vs star (K1,3) collision test shows equal total price but different degree sequences.
- Added `tests/test_tensor_graph.py` (5 tests; suite now 127) and `docs/math/tensor-graph.md`.
- Optimized `PolarCostMeasure`: `circle_measure` and `vector_measure` reuse one point quadrature pass using \(p_C=\pi p_O\); local `vector_total` went from about 1.66 ms to about 0.72 ms (about 2.3× faster).
- Added tests for `vector_density`, `circle_density` and zero-length intervals; `f2toy/polar.py` coverage is now 100%.
- Reduced the default Simpson node count from 4096 to 1024 after accuracy checks: classic smooth curves remain accurate to about \(10^{-12}\), while single evaluations are about 4× faster.

## 0.26.0 — polar cost measure
- Added `f2toy.PolarCostMeasure`: vector-valued polar measure `(p_O, p_C)` with `p_C = pi * p_O`, normalized/raw angular measure, classic-curve tests (unit circle, shifted circle, ellipse, cardioid, truncated parabola/hyperbola).
- Added `docs/math/polar-measure.md` and 6 tests (suite now 122).
- Documented limits: auxiliary toy measure, not official ATG price; components proportional; no arc-length/radial pushforward yet.

## 0.25.0 — mathematical performance
- Optimized period-ring and finite-field hot paths: internal normalized element constructors, removed duplicate inverse checking, log/antilog tables for primitive small fields.
- Benchmarked improvements (best/op): GF(64) mul 512.4 ns → 102.4 ns, cold inv 4.863 µs → 0.1107 µs, BdR(8) inverse 59.661 µs → 23.303 µs, Laurent sign_action 2.764 µs → 0.696 µs.
- Added `BENCHMARKS.md`, `benchmarks/bench.py` and `benchmarks/baseline.json`; 116 tests/95% coverage remain green.

## 0.24.0 — docs, benchmarks, coverage, CI hardening
- Added Hypothesis property tests (`tests/test_properties.py`) for finite-field, period-ring and Dirichlet-count axioms; dev extra and coverage config (initial baseline 88%; current 95%, `fail_under=90`).
- Added `MANIFEST.in` so sdist includes docs, Lean files and tests; added `CITATION.cff`, `CONTRIBUTING.md`, GitHub issue templates and README badges.
- Added Ruff + mypy configuration, `py.typed` marker, and CI lint/type-check steps; fixed lint/type findings.
- CI fix: use `coverage[toml]` so reading `pyproject.toml` works on Python 3.10 (stdlib `tomllib` is 3.11+).
- Added MkDocs documentation site (11 pages, MathJax, GitHub Pages workflow) and README docs link.
- Added standard-library benchmark suite and `BENCHMARKS.md` baseline.
- Coverage hardening: 23 new tests, coverage 88% → 95%; fixed field range checks, degree-1 2-adic lift, and quotient_map validation.
- CI security: pinned GitHub Actions to commit SHAs, added Dependabot, SECURITY.md and PR template.
- Enabled GitHub Pages docs site, created GitHub release `v0.23.0`, and set repository topics.

## 0.23.0 — rename to f2toy
- Renamed package/module/distribution/CLI/project directory from `f2net` to `f2toy` after public name collision check.
- `lean/F2Net.lean` → `lean/F2Toy.lean`, namespace `F2Net` → `F2Toy`.
- Added `PROVENANCE.md` recording name checks, content-originality checks and limits.
- Code-audit hardening: stricter input validation and error handling in the field, 2-adic, period, Hodge, Dirichlet, label and soft layers (for example rejecting non-integer moduli/levels/weights/exponents, foreign-ring elements and empty rewrite patterns; `TruncatedBdRPlus(precision=1)` is now supported); 13 regression tests added in `TestAuditRegressions`, the suite is now 84 tests.
- Added `tests/test_external_reference.py`: offline snapshots of OEIS A000010 (totient), A008683 (Möbius), A007431 (primitive Dirichlet character counts), and UNB GF(64) multiplication vectors; suite now 88 tests.
- Prepared PyPI Trusted Publishing: added `.github/workflows/publish.yml` (tag-triggered build + OIDC upload); sanitized personal local paths in the audit reports.
- Created/connected GitHub repository `l9i98672/f2toy`: added `[project.urls]`, made README links absolute, pushed `main`.
- Published `f2toy 0.23.0` to PyPI via Trusted Publishing: https://pypi.org/project/f2toy/0.23.0/ (GitHub Actions run 50092152321). Fresh-venv install verified.
- Release-readiness pass: README install/test commands for Windows and Linux/macOS, accurate file tree and version line, links to `RELEASE_CHECKLIST.md`; added `RELEASE_CHECKLIST.md`; recorded local verification in `PROVENANCE.md`.
- `pyproject.toml`: PEP 639 metadata (`license = "MIT"`, `license-files`), setuptools ≥ 77, expanded description/keywords/classifiers; removed the empty `dev` extra. CI now runs an editable install plus CLI smoke test on Python 3.10–3.14.

## 0.22.0 — period toy completion
- `TruncatedBdRPlus.sign_action` (C2 action t -> -t); Laurent `is_unit` and corrected inverse error for non-monomials.
- Verified sign_action and toy Frobenius preserve the t-adic filtration on both toy rings.
- Clarified in PERIOD.md which period-ring tasks are feasible toys and which (C_p, topology, genuine Galois action, B_cris/B_st, comparison isomorphism) are not claimed.

## 0.21.0 — toy Frobenius
- Added `TruncatedBdRPlus.frobenius` and `LaurentPeriodRing.frobenius`: coefficients fixed, formal t -> p*t; verified ring homomorphism on samples.
- Documented explicitly that this is a toy Frobenius scaling, not the Frobenius of `B_cris`/`B_st`.

## 0.20.0 — Laurent period toy and C2 action
- Added `LaurentPeriodRing = Q[t, t^{-1}]` with finite Laurent polynomials, negative powers, Z-indexed filtration, `valuation`, `in_filtration`, monomial inverse, and a C2 ring automorphism `sign_action` (t -> -t).
- Extended `TestPeriodRing`; version 0.20.0.

## 0.19.0 — period ring toy
- Added `f2toy/period.py`: `TruncatedBdRPlus = Q[t]/(t^N)`, `PeriodElement`, t-adic filtration, `t_power`, series inverse.
- Added `PERIOD.md` and tests `TestPeriodRing`; demo report includes a period-ring smoke section.
- Explicit boundary: this is only the positive-side truncated toy, not full `B_dR`/`B_cris`.

## 0.18.0 — public-readiness + formalization
- Added `LICENSE` (MIT), GitHub Actions test workflow, `.gitignore`, package authors/keywords/classifiers.
- README cleanup: standard install instructions, explicit non-affiliation disclaimer, test count corrections, Lean formalization section.
- Added Lean 4 + Mathlib formalization `lean/F2Toy.lean` for the finite layer core (`rho`, `mu`, six normal forms, closure, distinctness, generatedness).
- Added input guards: `SelfReferenceGraph(cycle_limit=10000)` and `classical_truth_solutions(max_variables=20)` (with tests).

## 0.17.0
- `UnitGroup.character_table(exact=False)` method; module-level `character_table(n)` delegates to it.

## 0.16.0 — autonomous session additions
- `normal_form` now has a bounded LRU cache (4096).

## 0.15.0
- `f2toy.__version__` and CLI `--version`.
- `--text` summary includes primitive character count.

## 0.14.0
- `character_table(n, exact=False)` for U(n).

## 0.13.0
- `QpFilteredPhiModule` caches filtration dimensions; `weakly_admissible` avoids recomputing them per subset.
- `SelfReferenceGraph.degree()` caches its result.

## 0.12.0
- `mobius`, `totient`, `primitive_character_count` (formula \(\sum_{d\mid n}\mu(n/d)\varphi(d)\), checked against enumeration for n=2..60).

## 0.11.0
- `DirichletCharacter.__mul__`, `.inverse()`, `.__pow__`, `.__invert__`; conductor caching; primitive-character list caching.

## 0.10.0
- `DirichletCharacter.conductor()`, `.is_primitive()`, `UnitGroup.primitive_characters()`, `primitive_characters(n)`, `divisors`.
- Demo report includes primitive character count for n=60.

## 0.9.0
- Five new toy conjectures with proofs and tool optimizations (see CONJECTURES.md):
  SCC degree decomposition; Q_p twist invariance; acyclic strong Kleene systems; Dirichlet character duality count; idempotents/invertibles of L.
- `strongly_connected_components`, `twist`, `dependency_graph`/`acyclic_solve`, `unit_group` cache, `is_idempotent`/`is_invertible`.

## 0.8.0
- `degree()` short-circuits on paradoxes via the parity double cover; Kahn acyclic fast path; `kleene_fixed_point` default bound n+1.

## 0.7.0
- Proved parity-double-cover theorem for negative-odd cycles; proved strong Kleene iteration bound n.

## Earlier
- Core layers: F2 finite/affine monoids, GF(2^d), 2-adic lift, cyclic labels, convex-hull cost, Q_p filtered phi toy kernel, optional filter/truth experiments, soft rulebook, self-reference cost model, abelian/adelic layers, tests and docs.

"""f2toy — a small finite-field / 2-adic / cost toolkit.

The package implements the computable core of the "F2 tensor network + 2-adic
lift + convex-hull cost" toy model:

* finite F2 layer: linear and affine maps, generated monoids, fixed points;
* field layer: GF(2^d), Frobenius, subfields;
* arithmetic layer: the unramified 2-adic lift W(GF(2^d)) modulo 2^precision,
  including its Frobenius automorphism;
* label layer: cyclic rings and affine maps Z/nZ;
* cost layer: convex-hull / shared-label price functionals.

Nothing here is a claim about arithmetic tensor geometry, number-theoretic
conjectures, or divination.  It is a self-contained mathematical toy that can
be used, tested and extended.
"""

__version__ = "0.23.0"

from .finite import (
    AffineMap,
    LinearMap,
    affine_fixed_point_count,
    affine_fixed_points,
    affine_monoid,
    describe_finite_layer,
    generated_affine_monoid,
    generated_linear_monoid,
    solve_linear,
)
from .field import GF2Field, find_irreducible, is_irreducible, poly_gcd, poly_mod, poly_mul
from .lift2 import Z2Element, Z2Extension
from .labels import ZNAffine, CyclicRing, five_element_maps
from .abelian import (
    DirichletCharacter,
    UnitGroup,
    crt,
    cyclotomic_data,
    character_table,
    dirichlet_characters,
    divisors,
    factorint,
    mobius,
    primitive_characters,
    primitive_character_count,
    totient,
    unit_group,
)
from .adelic import (
    abs_at_inf,
    abs_at_prime,
    height,
    height_via_places,
    local_height_factors,
    product_formula,
    support_primes,
    vp,
)
from .cost import (
    PriceModel,
    convex_hull,
    perimeter,
    price_bits,
    price_values,
)
from .hodge import (
    QpFilteredPhiModule,
    RankOneUnramifiedFilteredPhiModule,
    vp_fraction,
)
from .soft import (
    NORMAL_FORMS,
    RELATIONS,
    apply_word,
    multiply,
    normal_form,
    soft_states,
)
from .selfref import Cycle, Reference, SelfReferenceGraph
from .truth import (
    Value,
    acyclic_solve,
    classical_truth_solutions,
    conj_expr,
    const,
    dependency_graph,
    disj_expr,
    is_acyclic_system,
    kleene_fixed_point,
    neg_expr,
    solve_truth_system,
    var,
)
from .period import (
    LaurentPeriodElement,
    LaurentPeriodRing,
    PeriodElement,
    TruncatedBdRPlus,
)

__all__ = [
    "AffineMap",
    "LinearMap",
    "affine_fixed_point_count",
    "affine_fixed_points",
    "affine_monoid",
    "describe_finite_layer",
    "generated_affine_monoid",
    "generated_linear_monoid",
    "solve_linear",
    "GF2Field",
    "find_irreducible",
    "is_irreducible",
    "poly_gcd",
    "poly_mod",
    "poly_mul",
    "Z2Element",
    "Z2Extension",
    "ZNAffine",
    "CyclicRing",
    "five_element_maps",
    "DirichletCharacter",
    "UnitGroup",
    "crt",
    "cyclotomic_data",
    "character_table",
    "dirichlet_characters",
    "divisors",
    "factorint",
    "mobius",
    "primitive_characters",
    "primitive_character_count",
    "totient",
    "unit_group",
    "abs_at_inf",
    "abs_at_prime",
    "height",
    "height_via_places",
    "local_height_factors",
    "product_formula",
    "support_primes",
    "vp",
    "PriceModel",
    "convex_hull",
    "perimeter",
    "price_bits",
    "price_values",
    "QpFilteredPhiModule",
    "RankOneUnramifiedFilteredPhiModule",
    "vp_fraction",
    "NORMAL_FORMS",
    "RELATIONS",
    "apply_word",
    "multiply",
    "normal_form",
    "soft_states",
    "Cycle",
    "Reference",
    "SelfReferenceGraph",
    "Value",
    "acyclic_solve",
    "classical_truth_solutions",
    "conj_expr",
    "const",
    "dependency_graph",
    "disj_expr",
    "is_acyclic_system",
    "kleene_fixed_point",
    "neg_expr",
    "solve_truth_system",
    "var",
    "PeriodElement",
    "TruncatedBdRPlus",
    "LaurentPeriodElement",
    "LaurentPeriodRing",
]

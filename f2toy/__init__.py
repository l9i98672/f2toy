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

__version__ = "0.41.0"

from .abelian import (
    DirichletCharacter,
    UnitGroup,
    character_table,
    crt,
    cyclotomic_data,
    dirichlet_characters,
    divisors,
    factorint,
    mobius,
    primitive_character_count,
    primitive_characters,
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
from .field import (
    GF2Field,
    find_irreducible,
    is_irreducible,
    poly_gcd,
    poly_mod,
    poly_mul,
)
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
from .hodge import (
    QpFilteredPhiModule,
    RankOneUnramifiedFilteredPhiModule,
    vp_fraction,
)
from .labels import CyclicRing, ZNAffine, five_element_maps
from .layout import (
    anchored_hypergraph_min_cut,
    anchored_min_cut,
    global_min_cut,
    minimum_anchored_hypergraph_price,
    minimum_anchored_price,
    minimum_diameter_price,
)
from .layout_anchors import (
    anchor_hull_lower_bound,
    four_anchor_star_min_price,
    four_anchor_star_minimizer,
    numeric_single_free_min_price,
    three_anchor_star_min_price,
    three_anchor_star_minimizer,
)
from .lift2 import Z2Element, Z2Extension
from .period import (
    LaurentPeriodElement,
    LaurentPeriodRing,
    PeriodElement,
    TruncatedBdRPlus,
)
from .polar import PolarCostMeasure
from .price_profile import (
    connected_price_multiset,
    cut_capacity,
    cut_capacity_spectrum,
    induced_price,
    induced_price_multiset,
    induced_price_profile,
    price_multiset,
    subset_price_multiset,
)
from .selfref import Cycle, Reference, SelfReferenceGraph
from .soft import (
    NORMAL_FORMS,
    RELATIONS,
    apply_word,
    multiply,
    normal_form,
    soft_states,
)
from .tensor_graph import SharedIndex, TensorGraph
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

__all__ = [
    "NORMAL_FORMS",
    "RELATIONS",
    "AffineMap",
    "Cycle",
    "CyclicRing",
    "DirichletCharacter",
    "GF2Field",
    "LaurentPeriodElement",
    "LaurentPeriodRing",
    "LinearMap",
    "PeriodElement",
    "PolarCostMeasure",
    "PriceModel",
    "QpFilteredPhiModule",
    "RankOneUnramifiedFilteredPhiModule",
    "Reference",
    "SelfReferenceGraph",
    "SharedIndex",
    "TensorGraph",
    "TruncatedBdRPlus",
    "UnitGroup",
    "Value",
    "Z2Element",
    "Z2Extension",
    "ZNAffine",
    "abs_at_inf",
    "abs_at_prime",
    "acyclic_solve",
    "anchored_min_cut",
    "anchored_hypergraph_min_cut",
    "affine_fixed_point_count",
    "affine_fixed_points",
    "affine_monoid",
    "apply_word",
    "character_table",
    "classical_truth_solutions",
    "conj_expr",
    "const",
    "convex_hull",
    "crt",
    "cyclotomic_data",
    "dependency_graph",
    "describe_finite_layer",
    "dirichlet_characters",
    "disj_expr",
    "divisors",
    "factorint",
    "find_irreducible",
    "five_element_maps",
    "generated_affine_monoid",
    "generated_linear_monoid",
    "global_min_cut",
    "height",
    "height_via_places",
    "minimum_anchored_price",
    "minimum_anchored_hypergraph_price",
    "minimum_diameter_price",
    "is_acyclic_system",
    "is_irreducible",
    "kleene_fixed_point",
    "local_height_factors",
    "mobius",
    "multiply",
    "neg_expr",
    "normal_form",
    "perimeter",
    "poly_gcd",
    "poly_mod",
    "poly_mul",
    "price_bits",
    "price_values",
    "primitive_character_count",
    "primitive_characters",
    "product_formula",
    "soft_states",
    "solve_linear",
    "solve_truth_system",
    "support_primes",
    "totient",
    "unit_group",
    "var",
    "vp",
    "vp_fraction",
    "anchor_hull_lower_bound",
    "four_anchor_star_min_price",
    "four_anchor_star_minimizer",
    "numeric_single_free_min_price",
    "three_anchor_star_min_price",
    "three_anchor_star_minimizer",
    "connected_price_multiset",
    "cut_capacity",
    "cut_capacity_spectrum",
    "induced_price",
    "induced_price_multiset",
    "induced_price_profile",
    "price_multiset",
    "subset_price_multiset",
]

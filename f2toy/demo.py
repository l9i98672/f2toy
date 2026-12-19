"""Compute and print the standard report for the f2toy toy model."""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction

from . import __version__
from .abelian import UnitGroup
from .adelic import height, height_via_places, product_formula
from .cost import (
    PriceModel,
    collinear,
    equilateral_triangle,
    price_bits,
    price_values,
    regular_hexagon,
)
from .field import GF2Field
from .finite import LinearMap, describe_finite_layer
from .hodge import QpFilteredPhiModule, RankOneUnramifiedFilteredPhiModule
from .labels import five_element_maps, sexagenary_ring
from .lift2 import Z2Extension
from .period import LaurentPeriodRing, TruncatedBdRPlus
from .selfref import Reference, SelfReferenceGraph


def build_report(d: int = 6, precision: int = 8) -> dict:
    if d < 2:
        raise ValueError("d must be >= 2")
    field = GF2Field(d)
    ring = Z2Extension(d, precision)
    finite = describe_finite_layer(d)

    # Cross-layer checks on a few states.
    a_bits, b_bits = 0b101101, 0b110011
    a, b = ring.lift_residue(a_bits), ring.lift_residue(b_bits)
    sigma_alpha = ring.frobenius_alpha()
    reduction_checks = {
        "mul_hom": ring.reduce_mod2(a * b)
        == field.mul(ring.reduce_mod2(a), ring.reduce_mod2(b)),
        "frobenius_reduction": ring.reduce_mod2(ring.frobenius(a))
        == field.frobenius(ring.reduce_mod2(a)),
        "inverse": a * ring.inverse(a) == ring.one(),
        "sigma_fixes_f": ring.is_zero(ring.eval_f(sigma_alpha)),
        "sigma_power_alpha": ring.frobenius_power(
            ring.alpha(), ring.frobenius_order()
        )
        == ring.alpha(),
    }
    if d == 6:
        mu = LinearMap.mu(d)
        reduction_checks["mu_lift"] = ring.reduce_mod2(
            ring.apply_linear(mu, a)
        ) == mu.apply(ring.reduce_mod2(a))
        frobenius_in_linear = (
            LinearMap(field.frobenius_images()).images
            in set(finite["linear_monoid"])
        )
    else:
        frobenius_in_linear = (
            LinearMap(field.frobenius_images()).images
            in set(finite["linear_monoid"])
        )

    # Cost examples.
    tri = equilateral_triangle(1.0)
    hexa = regular_hexagon(1.0)
    hexa_model = PriceModel(hexa)
    cost = {
        "equilateral_price_1bit": price_bits(tri.values(), 1),
        "equilateral_price_2values": price_values(tri.values(), 2),
        "hexagon_all_six_bits": hexa_model.shared(hexa.keys(), 6),
        "hexagon_opposite_pair_six_bits": hexa_model.shared(["p0", "p3"], 6),
        "hexagon_all_one_bit": hexa_model.shared(hexa.keys(), 1),
        "hexagon_collocated_six_bits": price_bits(
            [(0.0, 0.0)] * 6, 6
        ),
        "collinear_six_layers_six_bits": price_bits(
            collinear(6).values(), 6
        ),
    }

    five = {name: m.cycle(0) for name, m in five_element_maps().items()}
    u60 = UnitGroup(60)
    abelian = {
        "modulus": 60,
        "unit_group_order": u60.order,
        "cyclic_factor_orders": list(u60.orders),
        "generators": list(u60.generators),
        "dirichlet_character_count": len(u60.characters()),
        "primitive_character_count": len(u60.primitive_characters()),
        "cyclotomic_degree": u60.order,
    }
    adelic_sample = [Fraction(12, 25), Fraction(-7, 3)]
    adelic = {
        "product_formula_values": [str(product_formula(x)) for x in adelic_sample],
        "height_12_25": height(adelic_sample[0]),
        "height_via_places_12_25": int(height_via_places(adelic_sample[0])),
        "height_neg7_3": height(adelic_sample[1]),
        "height_via_places_neg7_3": int(height_via_places(adelic_sample[1])),
    }
    selfref = {}
    for name, graph in {
        "direct": SelfReferenceGraph(["x"], {"x": [Reference("x", Fraction(1))]}),
        "guarded": SelfReferenceGraph(["f"], {"f": [Reference("f", Fraction(0))]}),
        "liar": SelfReferenceGraph(
            ["x"], {"x": [Reference("x", Fraction(1), negative=True)]}
        ),
        "mutual": SelfReferenceGraph(
            ["x", "y"],
            {
                "x": [Reference("y", Fraction(1))],
                "y": [Reference("x", Fraction(1))],
            },
        ),
    }.items():
        deg = graph.degree()
        selfref[name] = {
            "degree": "infinity" if deg is None else str(deg),
            "acceptable_at_1": graph.acceptable(1),
            "acceptable_at_3": graph.acceptable(3),
        }
    period_ring = TruncatedBdRPlus(precision=6)
    period = {
        "precision": period_ring.precision,
        "t6_is_zero": period_ring.t ** 6 == period_ring.zero,
        "t5_is_nonzero": period_ring.t ** 5 != period_ring.zero,
        "geometric_inverse_ok": (
            (1 + period_ring.t) * period_ring.inverse(1 + period_ring.t)
            == period_ring.one
        ),
    }
    laurent_ring = LaurentPeriodRing()
    period["laurent_t_times_t_inv_is_one"] = (
        laurent_ring.t * laurent_ring.t_inv == laurent_ring.one
    )
    period["c2_action_order_two"] = (
        laurent_ring.sign_action(laurent_ring.sign_action(laurent_ring.t))
        == laurent_ring.t
    )
    period["frobenius_scales_t_by_p"] = (
        period_ring.frobenius(period_ring.t) == 2 * period_ring.t
    )

    dom = [[1, 0], [0, 1]]
    hodge = {
        "qp_rank1_phi2_weight1": QpFilteredPhiModule.rank_one(2, 1).weakly_admissible(),
        "qp_rank1_phi2_weight0": QpFilteredPhiModule.rank_one(2, 0).weakly_admissible(),
        "qp_dim2_line_e1": QpFilteredPhiModule(
            [2, 1], {0: dom, 1: [[1, 0]]}
        ).weakly_admissible(),
        "qp_dim2_line_e2": QpFilteredPhiModule(
            [2, 1], {0: dom, 1: [[0, 1]]}
        ).weakly_admissible(),
        "qp_dim2_line_e1_plus_e2": QpFilteredPhiModule(
            [2, 1], {0: dom, 1: [[1, 1]]}
        ).weakly_admissible(),
        "rank1_unramified_c2_weight1": RankOneUnramifiedFilteredPhiModule(
            ring, ring.constant(2), 1
        ).weakly_admissible(),
        "rank1_unramified_c3_weight1": RankOneUnramifiedFilteredPhiModule(
            ring, ring.constant(3), 1
        ).weakly_admissible(),
    }

    return {
        "finite": finite,
        "field": {
            "degree": d,
            "modulus": bin(field.modulus),
            "size": field.size,
            "alpha_multiplicative_order": field.multiplicative_order(2),
            "frobenius_order": field.frobenius_order(),
            "frobenius_images": list(field.frobenius_images()),
            "fixed_field_of_sigma_k": {
                str(k): field.fixed_field_size(k) for k in range(1, d + 1)
            },
            "frobenius_in_linear_monoid": frobenius_in_linear,
        },
        "lift": {
            "degree": ring.degree,
            "precision": precision,
            "modulus": ring.modulus,
            "frobenius_order": ring.frobenius_order(),
            "reduction_checks": reduction_checks,
        },
        "labels": {
            "five_element_cycles": five,
            "sexagenary_ring": str(sexagenary_ring()),
        },
        "hodge": hodge,
        "abelian": abelian,
        "adelic": adelic,
        "selfref": selfref,
        "period": period,
        "cost": cost,
    }


def summary_lines(report: dict) -> list[str]:
    """A short human-readable summary of a report from build_report."""
    finite = report["finite"]
    field = report["field"]
    lift = report["lift"]
    hodge = report["hodge"]
    lines = [
        (
            f"finite layer d={finite['d']}: states={finite['state_count']}, "
            f"linear monoid={finite['linear_monoid_size']}, "
            f"affine monoid={finite['affine_monoid_size']}"
        ),
    ]
    if finite.get("mu_available"):
        lines.append(
            "  mu: rank={mu_rank}, kernel_dim={mu_kernel_dim}, "
            "image_size={mu_image_size}, fixed={mu_fixed_points}".format(**finite)
        )
    else:
        lines.append("  mu: not defined for this d (mu fields are None)")
    lines.append(
        f"field GF(2^{field['degree']}) modulus={field['modulus']}, "
        f"frobenius order={field['frobenius_order']}, "
        f"frobenius in linear monoid={field['frobenius_in_linear_monoid']}"
    )
    lines.append(
        f"2-adic lift R_k with k={lift['precision']}: "
        f"frobenius order={lift['frobenius_order']}"
    )
    lines.append("hodge checks: " + ", ".join(f"{k}={v}" for k, v in hodge.items()))
    abelian = report["abelian"]
    adelic = report["adelic"]
    lines.append(
        f"abelian: U(60) order={abelian['unit_group_order']}, "
        f"factor orders={abelian['cyclic_factor_orders']}, "
        f"Dirichlet characters={abelian['dirichlet_character_count']}, "
        f"primitive={abelian['primitive_character_count']}"
    )
    lines.append(
        "adelic: product formula="
        + ",".join(adelic["product_formula_values"])
        + f", heights={adelic['height_12_25']},{adelic['height_neg7_3']}"
    )
    period = report["period"]
    lines.append(
        f"period ring toy: Q[t]/(t^{period['precision']}), "
        f"t^{period['precision']} zero={period['t6_is_zero']}"
    )
    lines.append(
        "cost: " + ", ".join(f"{k}={v:.6g}" for k, v in report["cost"].items())
    )
    return lines


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        prog="python -m f2toy",
        description="Print the f2toy toy-model report.",
    )
    parser.add_argument("--d", type=int, default=6, help="degree over F2 (default 6; full model is d=6)")
    parser.add_argument("--precision", type=int, default=8, help="2-adic precision k for mod 2^k (default 8)")
    parser.add_argument("--json", action="store_true", help="JSON output (the default; kept for scripts)")
    parser.add_argument("--text", action="store_true", help="print a short human-readable summary")
    parser.add_argument("--version", action="version", version=f"f2toy {__version__}")
    args = parser.parse_args(argv)
    if args.d < 2:
        parser.error("--d must be >= 2")
    report = build_report(d=args.d, precision=args.precision)
    if args.text:
        print("\n".join(summary_lines(report)))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

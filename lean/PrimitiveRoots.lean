import Mathlib.FieldTheory.Finite.Basic
import Mathlib.FieldTheory.Finite.GaloisField
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Mathlib.RingTheory.IntegralDomain
import Mathlib.RingTheory.RootsOfUnity.PrimitiveRoots

/-!
# Order distribution in finite-field unit groups and primitive-root counts

This file proves the order-distribution theorem for the multiplicative group of a
finite field, and specializes it to `ZMod p` and `GaloisField p n`.

## Main results

* `card_orderOf_eq_totient_units`: in a finite field `K` of cardinality `q`,
  for `d ∣ q - 1`, exactly `Nat.totient d` units have multiplicative order `d`.
* `card_orderOf_eq_totient_field`: the same count over `x : K` (zero contributes to
  no positive order).
* `card_orderOf_units_eq_ite`: unconditional version that returns `0` when `d`
  does not divide `q - 1`; `card_orderOf_field_eq_ite`: the same over `x : K`,
  assuming `d ≠ 0` (because `0 : K` has order `0`).
* `exists_primitiveRoot_field`, `card_primitiveRoots_field`: existence of a generator
  of `Kˣ` and the count `Nat.totient (q - 1)`.
* `card_orderOf_eq_totient_zmod`, `card_primitiveRoots_zmod`,
  `card_isPrimitiveRoot_zmod`: the prime-field specializations, including the count
  of primitive roots modulo a prime `p` in the usual `IsPrimitiveRoot` sense.
* `card_orderOf_eq_totient_galoisField`, `card_primitiveRoots_galoisField`,
  `exists_primitiveRoot_galoisField`: the finite-field `GaloisField p n` versions.
* `card_pow_eq_one_units_field`: the number of `d`-th roots of unity in `K` is
  `Nat.gcd d (q - 1)`.
* `sum_card_orderOf_units_field`: summing the order counts over the divisors of
  `q - 1` recovers the group order.
* `card_pow_eq_one_units_zmod` / `card_pow_eq_one_units_galoisField`: the same
  roots-of-unity count in `ZMod p` and `GaloisField p n`.
* `card_primitiveRoots_galoisField_finset`: the `primitiveRoots` finset count in
  `GaloisField p n`.

## Proof idea

A finite integral domain has cyclic unit group (`IsCyclic Rˣ`, from
`Mathlib.RingTheory.IntegralDomain`), hence `IsCyclic.card_orderOf_eq_totient`
applies directly to `Kˣ` once its cardinality `q - 1` (`Fintype.card_units`) is
identified. Passing between units and nonzero field elements uses
`orderOf_units` and `orderOf_zero`. The `ZMod p` and `GaloisField p n` statements
are corollaries of `ZMod.card` and `GaloisField.card`.

No new axioms are used; the proofs only call Mathlib theorems and standard tactics.
-/

open Finset

namespace F2Toy

/-! ### Finite fields -/

/-- In a finite field `K` of cardinality `q`, for every `d` dividing `q - 1`,
there are exactly `Nat.totient d` units of multiplicative order `d`. -/
theorem card_orderOf_eq_totient_units {K : Type*} [Field K] [Fintype K]
    {d : ℕ} (hd : d ∣ Fintype.card K - 1) :
    Nat.card {x : Kˣ // orderOf x = d} = Nat.totient d := by
  classical
  have hcard : Fintype.card Kˣ = Fintype.card K - 1 := Fintype.card_units (α := K)
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
  exact IsCyclic.card_orderOf_eq_totient (d := d) (by rwa [hcard])

/-- In a finite field `K` of cardinality `q`, for every `d` dividing `q - 1`,
there are exactly `Nat.totient d` elements of `K` (with zero included in the
ambient type, but it has order `0`) of multiplicative order `d`. -/
theorem card_orderOf_eq_totient_field {K : Type*} [Field K] [Fintype K]
    {d : ℕ} (hd : d ∣ Fintype.card K - 1) :
    Nat.card {x : K // orderOf x = d} = Nat.totient d := by
  classical
  have hcard_pos : 0 < Fintype.card K - 1 := by
    have h : 1 < Fintype.card K := Fintype.one_lt_card
    omega
  have hd0 : d ≠ 0 := (Nat.pos_of_dvd_of_pos hd hcard_pos).ne'
  have hset : (Finset.univ.filter (fun x : K => orderOf x = d))
      = (Finset.univ.filter (fun x : Kˣ => orderOf x = d)).image (Units.val : Kˣ → K) := by
    ext x
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_image]
    constructor
    · intro hx
      have hx0 : x ≠ 0 := by
        rintro rfl
        rw [orderOf_zero K] at hx
        exact hd0 hx.symm
      refine ⟨Units.mk0 x hx0, ?_, Units.val_mk0 hx0⟩
      rw [← orderOf_units (y := Units.mk0 x hx0), Units.val_mk0]
      exact hx
    · rintro ⟨u, hu, rfl⟩
      exact (orderOf_units (y := u)).trans hu
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype, hset,
    Finset.card_image_of_injective _ Units.val_injective]
  rw [← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
  exact card_orderOf_eq_totient_units hd

/-- Unconditional order distribution for the unit group of a finite field:
the number of units of order `d` is `Nat.totient d` if `d ∣ q - 1`, and `0`
otherwise. -/
theorem card_orderOf_units_eq_ite {K : Type*} [Field K] [Fintype K] (d : ℕ) :
    Nat.card {x : Kˣ // orderOf x = d} =
      if d ∣ Fintype.card K - 1 then Nat.totient d else 0 := by
  classical
  split_ifs with hd
  · exact card_orderOf_eq_totient_units hd
  · rw [Nat.card_eq_fintype_card, Fintype.card_subtype, Finset.card_eq_zero,
      Finset.filter_eq_empty_iff]
    intro x _ hx
    apply hd
    rw [← hx, ← Fintype.card_units (α := K)]
    exact orderOf_dvd_card

/-- Unconditional order distribution for field elements (with `d ≠ 0`, since
the zero element has order `0`). -/
theorem card_orderOf_field_eq_ite {K : Type*} [Field K] [Fintype K]
    {d : ℕ} (hd0 : d ≠ 0) :
    Nat.card {x : K // orderOf x = d} =
      if d ∣ Fintype.card K - 1 then Nat.totient d else 0 := by
  classical
  split_ifs with hd
  · exact card_orderOf_eq_totient_field hd
  · rw [Nat.card_eq_fintype_card, Fintype.card_subtype, Finset.card_eq_zero,
      Finset.filter_eq_empty_iff]
    intro x _ hx
    have hx0 : x ≠ 0 := by
      rintro rfl
      rw [orderOf_zero K] at hx
      exact hd0 hx.symm
    apply hd
    have horder : orderOf (Units.mk0 x hx0) = d := by
      rw [← orderOf_units, Units.val_mk0]
      exact hx
    rw [← horder, ← Fintype.card_units (α := K)]
    exact orderOf_dvd_card

/-- Every finite field has a primitive root, i.e. a generator of its
multiplicative group. -/
theorem exists_primitiveRoot_field {K : Type*} [Field K] [Fintype K] :
    ∃ g : Kˣ, orderOf g = Fintype.card K - 1 := by
  classical
  obtain ⟨g, hg⟩ := IsCyclic.exists_generator (α := Kˣ)
  refine ⟨g, ?_⟩
  rw [orderOf_eq_card_of_forall_mem_zpowers hg, Nat.card_eq_fintype_card,
    Fintype.card_units (α := K)]

/-- The number of elements of order `q - 1` in the unit group of a finite field
of cardinality `q` is `Nat.totient (q - 1)`. -/
theorem card_primitiveRoots_field {K : Type*} [Field K] [Fintype K] :
    Nat.card {x : Kˣ // orderOf x = Fintype.card K - 1} =
      Nat.totient (Fintype.card K - 1) :=
  card_orderOf_eq_totient_units dvd_rfl

/-- Mathlib's `primitiveRoots` finset counts the primitive roots of unity in a
finite field: there are `Nat.totient (q - 1)` of them. -/
theorem card_primitiveRoots_field_finset {K : Type*} [Field K] [Fintype K] :
    #(primitiveRoots (Fintype.card K - 1) K) = Nat.totient (Fintype.card K - 1) := by
  classical
  obtain ⟨g, hg⟩ := exists_primitiveRoot_field (K := K)
  have hprim : IsPrimitiveRoot (g : K) (Fintype.card K - 1) := by
    rw [IsPrimitiveRoot.coe_units_iff, IsPrimitiveRoot.iff_orderOf]
    exact hg
  exact IsPrimitiveRoot.card_primitiveRoots hprim

/-- The number of `d`-th roots of unity in a finite field of cardinality `q`
(equivalently, units whose order divides `d`) is `Nat.gcd d (q - 1)`. -/
theorem card_pow_eq_one_units_field {K : Type*} [Field K] [Fintype K] (d : ℕ) :
    Nat.card {x : Kˣ // x ^ d = 1} = Nat.gcd d (Fintype.card K - 1) := by
  classical
  have hker : Nat.card {x : Kˣ // x ^ d = 1} =
      Nat.card (powMonoidHom d : Kˣ →* Kˣ).ker := by
    refine Nat.card_congr (Equiv.subtypeEquivRight ?_)
    intro u
    rw [MonoidHom.mem_ker, powMonoidHom_apply]
  rw [hker, IsCyclic.card_powMonoidHom_ker, Nat.card_eq_fintype_card,
    Fintype.card_units (α := K), Nat.gcd_comm]

/-- Summing the order counts over the divisors of `q - 1` recovers the order of
the unit group. -/
theorem sum_card_orderOf_units_field {K : Type*} [Field K] [Fintype K] :
    ∑ d ∈ (Fintype.card K - 1).divisors, Nat.card {x : Kˣ // orderOf x = d}
      = Fintype.card K - 1 := by
  rw [Finset.sum_congr rfl (fun d hd =>
    card_orderOf_eq_totient_units (Nat.mem_divisors.mp hd).1), Nat.sum_totient]

/-! ### The prime field `ZMod p` -/

/-- **Order distribution in `(ZMod p)ˣ`.** For a prime `p` and `d ∣ p - 1`, the
number of units modulo `p` of multiplicative order `d` is `Nat.totient d`. -/
theorem card_orderOf_eq_totient_zmod (p : ℕ) [Fact p.Prime] {d : ℕ} (hd : d ∣ p - 1) :
    #{x : (ZMod p)ˣ | orderOf x = d} = Nat.totient d := by
  have hcard : Fintype.card (ZMod p) = p := ZMod.card p
  rw [← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
  exact card_orderOf_eq_totient_units (K := ZMod p) (d := d) (by rwa [hcard])

/-- Unconditional order distribution in `(ZMod p)ˣ`. -/
theorem card_orderOf_units_eq_ite_zmod (p : ℕ) [Fact p.Prime] (d : ℕ) :
    #{x : (ZMod p)ˣ | orderOf x = d} =
      if d ∣ p - 1 then Nat.totient d else 0 := by
  rw [← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
  have h := card_orderOf_units_eq_ite (K := ZMod p) d
  rwa [ZMod.card p] at h

/-- **Order distribution in `ZMod p`.** For a prime `p` and `d ∣ p - 1`, exactly
`Nat.totient d` elements of `ZMod p` (zero automatically excluded since `d ≠ 0`)
have multiplicative order `d`. -/
theorem card_orderOf_eq_totient_field_zmod (p : ℕ) [Fact p.Prime] {d : ℕ} (hd : d ∣ p - 1) :
    #{x : ZMod p | orderOf x = d} = Nat.totient d := by
  have hcard : Fintype.card (ZMod p) = p := ZMod.card p
  rw [← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
  exact card_orderOf_eq_totient_field (K := ZMod p) (d := d) (by rwa [hcard])

/-- The number of `d`-th roots of unity in `(ZMod p)ˣ` is `Nat.gcd d (p - 1)`. -/
theorem card_pow_eq_one_units_zmod (p : ℕ) [Fact p.Prime] (d : ℕ) :
    #{x : (ZMod p)ˣ | x ^ d = 1} = Nat.gcd d (p - 1) := by
  rw [← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
  have h := card_pow_eq_one_units_field (K := ZMod p) d
  rwa [ZMod.card p] at h

/-- **Existence of a primitive root modulo a prime.** Every prime `p` has a unit
modulo `p` of multiplicative order `p - 1`. -/
theorem exists_primitiveRoot_zmod (p : ℕ) [Fact p.Prime] :
    ∃ g : (ZMod p)ˣ, orderOf g = p - 1 := by
  have hcard : Fintype.card (ZMod p) = p := ZMod.card p
  obtain ⟨g, hg⟩ := exists_primitiveRoot_field (K := ZMod p)
  exact ⟨g, by rwa [hcard] at hg⟩

/-- **Primitive root count modulo a prime.** For a prime `p`, exactly
`Nat.totient (p - 1)` units modulo `p` generate the multiplicative group. -/
theorem card_primitiveRoots_zmod (p : ℕ) [Fact p.Prime] :
    #{g : (ZMod p)ˣ | orderOf g = p - 1} = Nat.totient (p - 1) := by
  have hcard : Fintype.card (ZMod p) = p := ZMod.card p
  rw [← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
  have h := card_primitiveRoots_field (K := ZMod p)
  rwa [hcard] at h

open scoped Classical in
/-- **Primitive root count modulo a prime, in Mathlib's `IsPrimitiveRoot` sense.**
For a prime `p`, exactly `Nat.totient (p - 1)` residues `g : ZMod p` are primitive
`(p - 1)`-st roots of unity, i.e. primitive roots modulo `p`. -/
theorem card_isPrimitiveRoot_zmod (p : ℕ) [Fact p.Prime] :
    #{g : ZMod p | IsPrimitiveRoot g (p - 1)} = Nat.totient (p - 1) := by
  classical
  have hset : (Finset.univ.filter (fun g : ZMod p => IsPrimitiveRoot g (p - 1)))
      = (Finset.univ.filter (fun g : ZMod p => orderOf g = p - 1)) := by
    ext g
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, IsPrimitiveRoot.iff_orderOf]
  rw [hset, ← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
  rw [card_orderOf_field_eq_ite (K := ZMod p) (d := p - 1)
    (Nat.sub_ne_zero_of_lt (Fact.out : p.Prime).one_lt)]
  simp [ZMod.card p]

/-- Mathlib's `primitiveRoots` finset has `Nat.totient (p - 1)` elements in
`ZMod p`. -/
theorem card_primitiveRoots_zmod_finset (p : ℕ) [Fact p.Prime] :
    #(primitiveRoots (p - 1) (ZMod p)) = Nat.totient (p - 1) := by
  have hcard : Fintype.card (ZMod p) = p := ZMod.card p
  have h := card_primitiveRoots_field_finset (K := ZMod p)
  rwa [hcard] at h

open scoped Classical in
/-- Sanity check: there are two primitive roots modulo `7`. -/
example : #{g : ZMod 7 | IsPrimitiveRoot g 6} = 2 := by
  rw [@card_isPrimitiveRoot_zmod 7 ⟨by decide⟩]
  decide

/-! ### The Galois field `GaloisField p n` -/

/-- **Order distribution in `(GaloisField p n)ˣ`**, stated with `Nat.card` to avoid
choosing an explicit `Fintype` instance on `GaloisField`. For `n ≠ 0`, `d ∣ p ^ n - 1`,
exactly `Nat.totient d` units of `GaloisField p n` have multiplicative order `d`. -/
theorem card_orderOf_eq_totient_galoisField {p n d : ℕ} [Fact p.Prime] (hn : n ≠ 0)
    (hd : d ∣ p ^ n - 1) :
    Nat.card {x : (GaloisField p n)ˣ // orderOf x = d} = Nat.totient d := by
  classical
  let : Fintype (GaloisField p n) := Fintype.ofFinite (GaloisField p n)
  have hcard : Fintype.card (GaloisField p n) = p ^ n := by
    rw [← Nat.card_eq_fintype_card, GaloisField.card (p := p) (n := n) hn]
  exact card_orderOf_eq_totient_units (K := GaloisField p n) (d := d) (by rwa [hcard])

/-- Unconditional order distribution in `(GaloisField p n)ˣ` for `n ≠ 0`. -/
theorem card_orderOf_galoisField_eq_ite {p n d : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    Nat.card {x : (GaloisField p n)ˣ // orderOf x = d} =
      if d ∣ p ^ n - 1 then Nat.totient d else 0 := by
  classical
  let : Fintype (GaloisField p n) := Fintype.ofFinite (GaloisField p n)
  have hcard : Fintype.card (GaloisField p n) = p ^ n := by
    rw [← Nat.card_eq_fintype_card, GaloisField.card (p := p) (n := n) hn]
  have h := card_orderOf_units_eq_ite (K := GaloisField p n) d
  rwa [hcard] at h

/-- The number of `d`-th roots of unity in `(GaloisField p n)ˣ` (`n ≠ 0`) is
`Nat.gcd d (p ^ n - 1)`. -/
theorem card_pow_eq_one_units_galoisField {p n d : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    Nat.card {x : (GaloisField p n)ˣ // x ^ d = 1} = Nat.gcd d (p ^ n - 1) := by
  classical
  let : Fintype (GaloisField p n) := Fintype.ofFinite (GaloisField p n)
  have hcard : Fintype.card (GaloisField p n) = p ^ n := by
    rw [← Nat.card_eq_fintype_card, GaloisField.card (p := p) (n := n) hn]
  have h := card_pow_eq_one_units_field (K := GaloisField p n) d
  rwa [hcard] at h

/-- Every finite field `GaloisField p n` (`n ≠ 0`) has a primitive root. -/
theorem exists_primitiveRoot_galoisField {p n : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    ∃ g : (GaloisField p n)ˣ, orderOf g = p ^ n - 1 := by
  classical
  let : Fintype (GaloisField p n) := Fintype.ofFinite (GaloisField p n)
  obtain ⟨g, hg⟩ := exists_primitiveRoot_field (K := GaloisField p n)
  refine ⟨g, ?_⟩
  have hcard : Fintype.card (GaloisField p n) = p ^ n := by
    rw [← Nat.card_eq_fintype_card, GaloisField.card (p := p) (n := n) hn]
  rwa [hcard] at hg

/-- **Primitive root count in `GaloisField p n`**: for `n ≠ 0`, the number of
units of order `p ^ n - 1` is `Nat.totient (p ^ n - 1)`. -/
theorem card_primitiveRoots_galoisField {p n : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    Nat.card {g : (GaloisField p n)ˣ // orderOf g = p ^ n - 1} =
      Nat.totient (p ^ n - 1) := by
  classical
  let : Fintype (GaloisField p n) := Fintype.ofFinite (GaloisField p n)
  have hcard : Fintype.card (GaloisField p n) = p ^ n := by
    rw [← Nat.card_eq_fintype_card, GaloisField.card (p := p) (n := n) hn]
  have h := card_primitiveRoots_field (K := GaloisField p n)
  rwa [hcard] at h

/-- Mathlib's `primitiveRoots` finset has `Nat.totient (p ^ n - 1)` elements in
`GaloisField p n` for `n ≠ 0`. -/
theorem card_primitiveRoots_galoisField_finset {p n : ℕ} [Fact p.Prime] (hn : n ≠ 0) :
    #(primitiveRoots (p ^ n - 1) (GaloisField p n)) = Nat.totient (p ^ n - 1) := by
  classical
  let : Fintype (GaloisField p n) := Fintype.ofFinite (GaloisField p n)
  have hcard : Fintype.card (GaloisField p n) = p ^ n := by
    rw [← Nat.card_eq_fintype_card, GaloisField.card (p := p) (n := n) hn]
  have h := card_primitiveRoots_field_finset (K := GaloisField p n)
  rwa [hcard] at h

end F2Toy

import Mathlib.RingTheory.ZMod.UnitsCyclic

/-!
# Generalized Wilson theorem for odd prime powers

For an odd prime `p` and `k ≥ 1`, the product of all units in `ZMod (p ^ k)` is `-1`:

* `prod_univ_units_zmod_prime_pow_eq_neg_one`:
  `∏ x : (ZMod (p ^ k))ˣ, x = -1`.

What is already in Mathlib:

* `ZMod.wilsons_lemma` is Wilson's theorem in the factorial form
  `((p - 1)! : ZMod p) = -1`.
* `FiniteField.prod_univ_units_id_eq_neg_one` says that in any finite field (more
  generally, any finite domain) `K`, `∏ x : Kˣ, x = -1`.  This gives the `k = 1` case
  of the present theorem; see `prod_univ_units_zmod_prime_eq_neg_one` below.
* `ZMod.isCyclic_units_of_prime_pow` says `(ZMod (p ^ k))ˣ` is cyclic for an odd
  prime `p`.  It is the key input used here.

Neither of the first two results applies to `ZMod (p ^ k)` for `k ≥ 2`, since that
ring has zero divisors.  The proof below instead combines:

* `prod_univ_eq_prod_filter_inv_eq`: in a finite commutative group, the product of
  all elements is the product of the involutions (`x⁻¹ = x`);
* `IsCyclic.prod_univ_eq_of_sq_eq_one`: in a finite cyclic group, the product of
  all elements equals every nontrivial involution (there is at most one);
* `ZMod.isCyclic_units_of_prime_pow`: for odd prime `p`, `(ZMod (p ^ k))ˣ` is cyclic;
* `IsCyclic.card_powMonoidHom_ker`: a finite cyclic group has `gcd (Nat.card G) 2 ≤ 2`
  involutions.

Since `-1` is a nontrivial involution in `(ZMod (p ^ k))ˣ` for odd `p` and `k ≥ 1`,
it must be the product of all units.

Further results in this file:

* `sq_eq_one_iff_units_zmod_prime_pow`, `sq_eq_one_iff_zmod_prime_pow`: the only
  solutions of `x ^ 2 = 1` in `ZMod (p ^ k)` are `1` and `-1`;
* `card_sq_eq_one_units_zmod_prime_pow`: there are exactly `2` such units;
* `prod_univ_units_coe_zmod_prime_pow_eq_neg_one`: the product in `ZMod (p ^ k)` itself;
* `prod_univ_units_zmod_prime_sq_eq_neg_one`: the explicit `k = 2` specialization.

No new axioms are introduced.  The `k = 0` case (the trivial ring `ZMod 1`) is
excluded by the hypothesis `1 ≤ k`; there the statement is also true trivially.
-/

namespace F2Toy

open Finset

/-- In a finite commutative group, the product of all elements equals the product of
the elements fixed by inversion (the involutions `x` with `x ^ 2 = 1`). -/
theorem prod_univ_eq_prod_filter_inv_eq {G : Type*} [CommGroup G] [Fintype G] [DecidableEq G] :
    ∏ x : G, x = ∏ x ∈ Finset.univ.filter (fun x : G => x⁻¹ = x), x := by
  classical
  set T : Finset G := Finset.univ.filter (fun x : G => x⁻¹ = x)
  have hST : ∏ x ∈ Finset.univ \ T, x = 1 := by
    refine Finset.prod_involution (fun a _ => a⁻¹) ?_ ?_ ?_ ?_
    · intro a ha
      simp
    · intro a ha ha1
      have h : a ∉ T := (Finset.mem_sdiff.mp ha).2
      simp only [T, Finset.mem_filter, Finset.mem_univ, true_and] at h
      exact h
    · intro a ha
      have h : a ∉ T := (Finset.mem_sdiff.mp ha).2
      simp only [T, Finset.mem_filter, Finset.mem_univ, true_and] at h
      simp only [T, Finset.mem_sdiff, Finset.mem_univ, Finset.mem_filter, true_and, inv_inv]
      intro h'
      exact h h'.symm
    · intro a ha
      simp
  have h := Finset.prod_sdiff (f := fun x : G => x) (Finset.subset_univ T)
  rw [hST, one_mul] at h
  exact h.symm

/-- In a finite cyclic group, every nontrivial involution equals the product of all
elements of the group. -/
theorem IsCyclic.prod_univ_eq_of_sq_eq_one {G : Type*} [CommGroup G] [Fintype G]
    [IsCyclic G] {y : G} (hy : y ^ 2 = 1) (hy1 : y ≠ 1) :
    y = ∏ x : G, x := by
  classical
  rw [prod_univ_eq_prod_filter_inv_eq]
  set T : Finset G := Finset.univ.filter (fun x : G => x⁻¹ = x)
  have hyT : y ∈ T := by
    simp only [T, Finset.mem_filter, Finset.mem_univ, true_and, inv_eq_iff_mul_eq_one]
    simpa [pow_two] using hy
  have h1T : (1 : G) ∈ T := by simp [T]
  have hsub : ({1, y} : Finset G) ⊆ T := by
    intro x hx
    simp only [Finset.mem_insert, Finset.mem_singleton] at hx
    rcases hx with rfl | rfl
    · exact h1T
    · exact hyT
  have hcardT : T.card ≤ 2 := by
    have hTcard : T.card = Fintype.card {x : G // x⁻¹ = x} := by
      rw [Fintype.card_subtype]
    have hker : Fintype.card {x : G // x⁻¹ = x} = Fintype.card (powMonoidHom 2 : G →* G).ker := by
      refine Fintype.card_congr (Equiv.subtypeEquivRight ?_)
      intro x
      simp [MonoidHom.mem_ker, powMonoidHom_apply, pow_two, inv_eq_iff_mul_eq_one]
    rw [hTcard, hker, ← Nat.card_eq_fintype_card, IsCyclic.card_powMonoidHom_ker]
    exact Nat.le_of_dvd (by norm_num) (Nat.gcd_dvd_right _ _)
  have hpair : T = {1, y} := by
    refine (Finset.eq_of_subset_of_card_le hsub ?_).symm
    rw [Finset.card_pair (Ne.symm hy1)]
    exact hcardT
  rw [hpair, Finset.prod_pair (Ne.symm hy1)]
  simp

/-- In a finite cyclic group, an element squaring to `1` is either `1` or the product
of all elements of the group. -/
theorem IsCyclic.eq_one_or_prod_of_sq_eq_one {G : Type*} [CommGroup G] [Fintype G]
    [IsCyclic G] {y : G} (hy : y ^ 2 = 1) :
    y = 1 ∨ y = ∏ x : G, x := by
  by_cases hy1 : y = 1
  · exact Or.inl hy1
  · exact Or.inr (IsCyclic.prod_univ_eq_of_sq_eq_one hy hy1)

private lemma two_lt_prime_pow {p : ℕ} (hp : p.Prime) (hp2 : p ≠ 2) {k : ℕ} (hk : 1 ≤ k) :
    2 < p ^ k := by
  have h3 : 3 ≤ p := by
    have := hp.two_le
    omega
  have hle : p ≤ p ^ k := Nat.le_self_pow (by omega) p
  omega

/-- Generalized Wilson theorem for odd prime powers: for an odd prime `p` and `k ≥ 1`,
the product of all units modulo `p ^ k` is `-1`. -/
theorem prod_univ_units_zmod_prime_pow_eq_neg_one (p k : ℕ) [Fact p.Prime] (hp2 : p ≠ 2)
    (hk : 1 ≤ k) :
    ∏ x : (ZMod (p ^ k))ˣ, x = -1 := by
  classical
  have hp : p.Prime := Fact.out
  have : Fact (2 < p ^ k) := ⟨two_lt_prime_pow hp hp2 hk⟩
  have hcyc : IsCyclic (ZMod (p ^ k))ˣ := ZMod.isCyclic_units_of_prime_pow p hp hp2 k
  symm
  refine IsCyclic.prod_univ_eq_of_sq_eq_one ?_ ?_
  · simp
  · intro h
    refine (ZMod.neg_one_ne_one (n := p ^ k)) ?_
    exact congrArg (Units.val : (ZMod (p ^ k))ˣ → ZMod (p ^ k)) h

/-- The units of `ZMod (p ^ k)` squaring to `1` are exactly `1` and `-1`, for odd `p`. -/
theorem sq_eq_one_iff_units_zmod_prime_pow (p k : ℕ) [Fact p.Prime] (hp2 : p ≠ 2)
    (hk : 1 ≤ k) (u : (ZMod (p ^ k))ˣ) : u ^ 2 = 1 ↔ u = 1 ∨ u = -1 := by
  classical
  have hp : p.Prime := Fact.out
  have : Fact (2 < p ^ k) := ⟨two_lt_prime_pow hp hp2 hk⟩
  have hcyc : IsCyclic (ZMod (p ^ k))ˣ := ZMod.isCyclic_units_of_prime_pow p hp hp2 k
  constructor
  · intro hu
    rcases IsCyclic.eq_one_or_prod_of_sq_eq_one hu with h | h
    · exact Or.inl h
    · exact Or.inr (by rw [h, prod_univ_units_zmod_prime_pow_eq_neg_one p k hp2 hk])
  · rintro (rfl | rfl)
    · simp
    · simp

/-- The only square roots of `1` in `ZMod (p ^ k)` are `±1`, for odd `p`. -/
theorem sq_eq_one_iff_zmod_prime_pow (p k : ℕ) [Fact p.Prime] (hp2 : p ≠ 2) (hk : 1 ≤ k)
    (x : ZMod (p ^ k)) : x ^ 2 = 1 ↔ x = 1 ∨ x = -1 := by
  classical
  have hp : p.Prime := Fact.out
  have : Fact (2 < p ^ k) := ⟨two_lt_prime_pow hp hp2 hk⟩
  constructor
  · intro hx
    have hxunit : IsUnit x := isUnit_iff_exists_inv.mpr ⟨x, by simpa [pow_two] using hx⟩
    have hu2 : hxunit.unit ^ 2 = 1 := by
      rw [← Units.val_eq_one, Units.val_pow_eq_pow_val, hxunit.unit_spec, hx]
    rcases (sq_eq_one_iff_units_zmod_prime_pow p k hp2 hk hxunit.unit).mp hu2 with h | h
    · left
      rw [← hxunit.unit_spec, h]
      rfl
    · right
      rw [← hxunit.unit_spec, h]
      rfl
  · rintro (rfl | rfl)
    · simp
    · simp

/-- For odd `p`, exactly `2` units of `ZMod (p ^ k)` square to `1`. -/
theorem card_sq_eq_one_units_zmod_prime_pow (p k : ℕ) [Fact p.Prime] (hp2 : p ≠ 2)
    (hk : 1 ≤ k) :
    Nat.card {u : (ZMod (p ^ k))ˣ // u ^ 2 = 1} = 2 := by
  classical
  have hp : p.Prime := Fact.out
  have : Fact (2 < p ^ k) := ⟨two_lt_prime_pow hp hp2 hk⟩
  have hset : Finset.univ.filter (fun u : (ZMod (p ^ k))ˣ => u ^ 2 = 1) = {1, -1} := by
    ext u
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert,
      Finset.mem_singleton]
    exact sq_eq_one_iff_units_zmod_prime_pow p k hp2 hk u
  have hne : (1 : (ZMod (p ^ k))ˣ) ≠ -1 := by
    intro h
    have h' : (-1 : ZMod (p ^ k)) = 1 := by
      simpa using (congrArg (Units.val : (ZMod (p ^ k))ˣ → ZMod (p ^ k)) h).symm
    exact ZMod.neg_one_ne_one (n := p ^ k) h'
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype, hset, Finset.card_pair hne]

/-- The `k = 1` case is already a direct instance of Mathlib's
`FiniteField.prod_univ_units_id_eq_neg_one` for finite fields. -/
theorem prod_univ_units_zmod_prime_eq_neg_one (p : ℕ) [Fact p.Prime] :
    ∏ x : (ZMod p)ˣ, x = -1 :=
  FiniteField.prod_univ_units_id_eq_neg_one

/-- Explicit `k = 2` specialization of the generalized Wilson theorem. -/
theorem prod_univ_units_zmod_prime_sq_eq_neg_one (p : ℕ) [Fact p.Prime] (hp2 : p ≠ 2) :
    ∏ x : (ZMod (p ^ 2))ˣ, x = -1 :=
  prod_univ_units_zmod_prime_pow_eq_neg_one p 2 hp2 (by norm_num)

/-- Generalized Wilson theorem with the product taken in `ZMod (p ^ k)` itself. -/
theorem prod_univ_units_coe_zmod_prime_pow_eq_neg_one (p k : ℕ) [Fact p.Prime] (hp2 : p ≠ 2)
    (hk : 1 ≤ k) :
    ∏ x : (ZMod (p ^ k))ˣ, (x : ZMod (p ^ k)) = -1 := by
  rw [← Units.coe_prod, prod_univ_units_zmod_prime_pow_eq_neg_one p k hp2 hk]
  rfl

end F2Toy

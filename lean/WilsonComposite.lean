import Mathlib.RingTheory.ZMod.UnitsCyclic

/-!
# Generalized Wilson theorem for composite moduli

This file proves the classification of the product of all units modulo `n`:

* `prod_univ_units_coe_zmod_eq_neg_one_iff` (and its `_of_pos` version for the
  hypothesis `1 ≤ n`): the product of all units of `ZMod n`, evaluated in `ZMod n`,
  is `-1` if and only if
  `n = 1`, `n = 2`, `n = 4`, `n = p ^ k` or `n = 2 * p ^ k` for an odd prime
  `p` and `k ≥ 1`;
* `prod_univ_units_coe_zmod_eq_one_of_not`: in all other cases the product is `1`.
* The same results in the unit group `(ZMod n)ˣ` are
  `prod_univ_units_zmod_eq_neg_one_iff` and `prod_univ_units_zmod_eq_one_of_not`;
  `prod_univ_units_zmod_classification` and
  `prod_univ_units_coe_zmod_classification` state both cases as an `if` expression.

The main group-theoretic input is
`prod_univ_eq_one_of_two_distinct_involutions`: a finite commutative group
with two distinct nontrivial involutions has product of all elements equal
to `1` (the `2`-torsion product theorem).

No new axioms are introduced.
-/

namespace F2Toy

open Finset

/-- In a finite commutative group, the product of all elements equals the product of
the elements fixed by inversion (the involutions `x` with `x ^ 2 = 1`). -/
theorem prod_univ_eq_prod_filter_inv_eq_composite {G : Type*} [CommGroup G] [Fintype G]
    [DecidableEq G] :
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

/-- **The `2`-torsion product theorem.**  If a finite commutative group has two
distinct nontrivial involutions `a` and `b`, then the product of all its elements
is `1`. -/
theorem prod_univ_eq_one_of_two_distinct_involutions {G : Type*} [CommGroup G] [Fintype G]
    [DecidableEq G] {a b : G} (ha2 : a ^ 2 = 1) (hb2 : b ^ 2 = 1)
    (ha1 : a ≠ 1) (hb1 : b ≠ 1) (hab : a ≠ b) :
    ∏ x : G, x = 1 := by
  classical
  have haa : a * a = 1 := by simpa [pow_two] using ha2
  have hbb : b * b = 1 := by simpa [pow_two] using hb2
  rw [prod_univ_eq_prod_filter_inv_eq_composite]
  set T : Finset G := Finset.univ.filter (fun x : G => x⁻¹ = x)
  set V : Finset G := ({1, a, b, a * b} : Finset G)
  -- Every element of `V` is an involution.
  have hVsq : ∀ v ∈ V, v * v = 1 := by
    intro v hv
    simp only [V, Finset.mem_insert, Finset.mem_singleton] at hv
    rcases hv with rfl | rfl | rfl | rfl
    · simp
    · exact haa
    · exact hbb
    · calc (a * b) * (a * b) = (a * a) * (b * b) := by ac_rfl
        _ = 1 := by rw [haa, hbb, mul_one]
  have hVinv : ∀ v ∈ V, v⁻¹ ∈ V := by
    intro v hv
    have hsq := hVsq v hv
    have hinv : v⁻¹ = v := inv_eq_of_mul_eq_one_right hsq
    rwa [hinv]
  -- `V` is closed under multiplication.
  have hVmul : ∀ u ∈ V, ∀ v ∈ V, u * v ∈ V := by
    intro u hu v hv
    simp only [V, Finset.mem_insert, Finset.mem_singleton] at hu hv
    rcases hu with rfl | rfl | rfl | rfl <;> rcases hv with rfl | rfl | rfl | rfl
    all_goals
      simp only [V, Finset.mem_insert, Finset.mem_singleton]
      simp [haa, hbb, mul_comm, mul_left_comm]
  -- Pairwise distinctness of the four elements of `V`.
  have h1ab : (1 : G) ≠ a * b := by
    intro h
    apply hab
    calc a = a * 1 := (mul_one a).symm
      _ = a * (b * b) := by rw [hbb]
      _ = a * b * b := by rw [mul_assoc]
      _ = 1 * b := by rw [h]
      _ = b := one_mul b
  have haab : a ≠ a * b := by
    intro h
    have h' : a * 1 = a * b := by simpa using h
    exact hb1 (mul_left_cancel h').symm
  have hbab : b ≠ a * b := by
    intro h
    have h' : b * 1 = b * a := by
      calc b * 1 = b := mul_one b
        _ = a * b := h
        _ = b * a := mul_comm a b
    exact ha1 (mul_left_cancel h').symm
  have hVcard : V.card = 4 := by
    have h1 : (1 : G) ∉ ({a, b, a * b} : Finset G) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨Ne.symm ha1, Ne.symm hb1, h1ab⟩
    have h2 : a ∉ ({b, a * b} : Finset G) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨hab, haab⟩
    have h3 : b ∉ ({a * b} : Finset G) := by
      simpa using hbab
    rw [show V = ({1, a, b, a * b} : Finset G) from rfl,
      Finset.card_insert_of_notMem h1, Finset.card_insert_of_notMem h2,
      Finset.card_insert_of_notMem h3, Finset.card_singleton]
  have hVprod : ∏ v ∈ V, v = 1 := by
    have h1 : (1 : G) ∉ ({a, b, a * b} : Finset G) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨Ne.symm ha1, Ne.symm hb1, h1ab⟩
    have h2 : a ∉ ({b, a * b} : Finset G) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨hab, haab⟩
    have h3 : b ∉ ({a * b} : Finset G) := by
      simpa using hbab
    rw [show V = ({1, a, b, a * b} : Finset G) from rfl,
      Finset.prod_insert h1, Finset.prod_insert h2, Finset.prod_insert h3,
      Finset.prod_singleton]
    rw [one_mul]
    calc a * (b * (a * b)) = (a * a) * (b * b) := by ac_rfl
      _ = 1 := by rw [haa, hbb, mul_one]
  -- The equivalence relation given by right cosets of `V`.
  let R : Setoid G :=
    { r := fun x y => y * x⁻¹ ∈ V
      iseqv :=
        { refl := fun x => by simpa using (show (1 : G) ∈ V by simp [V])
          symm := fun {x y} h => by
            have h' := hVinv _ h
            simpa [mul_inv_rev, mul_comm] using h'
          trans := fun {x y z} hxy hyz => by
            have h := hVmul _ hyz _ hxy
            simpa [mul_assoc] using h } }
  refine Finset.prod_cancels_of_partition_cancels (R := R) ?_
  intro x hx
  have hxT : x⁻¹ = x := by simpa [T] using hx
  have hxx : x * x = 1 := inv_eq_iff_mul_eq_one.mp hxT
  -- The class of `x` is the four-element set `x * V`.
  have hclass : T.filter (fun y => R y x) = V.image (fun v => x * v) := by
    ext y
    constructor
    · intro hy
      simp only [Finset.mem_filter, T, Finset.mem_univ, true_and] at hy
      obtain ⟨hyT, hyR⟩ := hy
      exact Finset.mem_image.mpr ⟨x * y⁻¹, hyR, by
        calc x * (x * y⁻¹) = (x * x) * y⁻¹ := by rw [mul_assoc]
          _ = y⁻¹ := by rw [hxx, one_mul]
          _ = y := hyT⟩
    · intro hy
      obtain ⟨v, hv, rfl⟩ := Finset.mem_image.mp hy
      have hv2 : (x * v) * (x * v) = 1 := by
        calc (x * v) * (x * v) = (x * x) * (v * v) := by ac_rfl
          _ = 1 := by rw [hxx, hVsq v hv, mul_one]
      have hxvT : x * v ∈ T := by
        simp only [T, Finset.mem_filter, Finset.mem_univ, true_and]
        exact inv_eq_of_mul_eq_one_right hv2
      refine Finset.mem_filter.mpr ⟨hxvT, ?_⟩
      show x * (x * v)⁻¹ ∈ V
      rw [inv_eq_of_mul_eq_one_right hv2]
      have hxv : x * (x * v) = v := by rw [← mul_assoc, hxx, one_mul]
      rw [hxv]
      exact hv
  rw [hclass]
  rw [Finset.prod_image (fun v _ w _ h => mul_left_cancel h)]
  calc ∏ v ∈ V, x * v = (∏ v ∈ V, x) * (∏ v ∈ V, v) := Finset.prod_mul_distrib
    _ = x ^ V.card * (∏ v ∈ V, v) := by rw [Finset.prod_const]
    _ = x ^ 4 * 1 := by rw [hVcard, hVprod]
    _ = 1 := by
        rw [mul_one, show (4 : ℕ) = 2 * 2 by norm_num, pow_mul,
          show x ^ 2 = 1 by simpa [pow_two] using hxx, one_pow]

/-! ### Products in product groups and the Chinese remainder theorem -/

/-- Product of all elements of a product of two finite commutative groups. -/
theorem prod_univ_prod_eq {G H : Type*} [CommGroup G] [CommGroup H] [Fintype G] [Fintype H] :
    ∏ x : G × H, x =
      ((∏ g : G, g) ^ Fintype.card H, (∏ h : H, h) ^ Fintype.card G) := by
  ext
  · have h := map_prod (MonoidHom.fst G H) (fun x : G × H => x) Finset.univ
    calc (∏ x : G × H, x).1 = (MonoidHom.fst G H) (∏ x : G × H, x) := rfl
      _ = ∏ x : G × H, (MonoidHom.fst G H) x := h
      _ = ∏ x : G × H, x.1 := rfl
      _ = ∏ g : G, ∏ _h : H, g := Fintype.prod_prod_type _
      _ = ∏ g : G, g ^ Fintype.card H := by simp
      _ = (∏ g : G, g) ^ Fintype.card H := by rw [Finset.prod_pow]
  · have h := map_prod (MonoidHom.snd G H) (fun x : G × H => x) Finset.univ
    calc (∏ x : G × H, x).2 = (MonoidHom.snd G H) (∏ x : G × H, x) := rfl
      _ = ∏ x : G × H, (MonoidHom.snd G H) x := h
      _ = ∏ x : G × H, x.2 := rfl
      _ = ∏ h : H, ∏ _g : G, h := Fintype.prod_prod_type_right _
      _ = ∏ h : H, h ^ Fintype.card G := by simp
      _ = (∏ h : H, h) ^ Fintype.card G := by rw [Finset.prod_pow]

/-- In any finite commutative group, the product of all elements is an involution. -/
theorem prod_univ_sq_eq_one {G : Type*} [CommGroup G] [Fintype G] :
    (∏ x : G, x) ^ 2 = 1 := by
  have hinv : (∏ x : G, x)⁻¹ = ∏ x : G, x := by
    rw [← Finset.prod_inv_distrib]
    exact Equiv.prod_comp (Equiv.inv G) id
  calc (∏ x : G, x) ^ 2 = (∏ x : G, x) * (∏ x : G, x)⁻¹ := by
        rw [pow_two, hinv]
    _ = 1 := mul_inv_cancel _

/-- The group of units modulo `m * n` for coprime `m, n`, identified with the product of
the unit groups modulo `m` and modulo `n`. -/
private noncomputable def unitsCRT {m n : ℕ} (h : Nat.Coprime m n) :
    (ZMod (m * n))ˣ ≃* (ZMod m)ˣ × (ZMod n)ˣ :=
  (Units.mapEquiv (ZMod.chineseRemainder h).toMulEquiv).trans MulEquiv.prodUnits

private theorem unitsCRT_neg_one {m n : ℕ} (h : Nat.Coprime m n) :
    unitsCRT h (-1) = (-1, -1) := by
  ext <;> simp [unitsCRT, MulEquiv.prodUnits]

private theorem unitsCRT_prod {m n : ℕ} [NeZero m] [NeZero n] (h : Nat.Coprime m n) :
    unitsCRT h (∏ x : (ZMod (m * n))ˣ, x) =
      ((∏ x : (ZMod m)ˣ, x) ^ Fintype.card (ZMod n)ˣ,
        (∏ x : (ZMod n)ˣ, x) ^ Fintype.card (ZMod m)ˣ) := by
  have hmap : unitsCRT h (∏ x : (ZMod (m * n))ˣ, x) = ∏ x, unitsCRT h x := by simp
  rw [hmap]
  calc ∏ x : (ZMod (m * n))ˣ, unitsCRT h x
      = ∏ y : (ZMod m)ˣ × (ZMod n)ˣ, y :=
        Fintype.prod_equiv (unitsCRT h) (fun x => unitsCRT h x) (fun y => y) (fun _ => rfl)
    _ = _ := prod_univ_prod_eq

/-- For `n > 2`, the unit group modulo `n` has even cardinality. -/
theorem card_units_zmod_even {n : ℕ} [NeZero n] (hn : 2 < n) :
    Even (Fintype.card (ZMod n)ˣ) := by
  rw [ZMod.card_units_eq_totient]
  exact Nat.totient_even hn

/-- **Coprime factorization.**  If `m, n > 2` are coprime, then the product of all units
modulo `m * n` is `1`. -/
theorem prod_univ_units_zmod_mul_eq_one {m n : ℕ} [NeZero m] [NeZero n] (hmn : Nat.Coprime m n)
    (hm : 2 < m) (hn : 2 < n) :
    ∏ x : (ZMod (m * n))ˣ, x = 1 := by
  classical
  apply (unitsCRT hmn).injective
  rw [map_one, unitsCRT_prod]
  have hm_even : Even (Fintype.card (ZMod m)ˣ) := card_units_zmod_even hm
  have hn_even : Even (Fintype.card (ZMod n)ˣ) := card_units_zmod_even hn
  have hPm : (∏ x : (ZMod m)ˣ, x) ^ 2 = 1 := prod_univ_sq_eq_one
  have hPn : (∏ x : (ZMod n)ˣ, x) ^ 2 = 1 := prod_univ_sq_eq_one
  have h1 : (∏ x : (ZMod m)ˣ, x) ^ Fintype.card (ZMod n)ˣ = 1 := by
    obtain ⟨k, hk⟩ := hn_even
    rw [hk, ← two_mul, pow_mul, hPm, one_pow]
  have h2 : (∏ x : (ZMod n)ˣ, x) ^ Fintype.card (ZMod m)ˣ = 1 := by
    obtain ⟨k, hk⟩ := hm_even
    rw [hk, ← two_mul, pow_mul, hPn, one_pow]
  rw [h1, h2]
  rfl

/-- **Twice an odd number.**  For odd `m`, the product of all units modulo `2 * m` is `-1`
if and only if the product of all units modulo `m` is `-1`. -/
theorem prod_univ_units_zmod_two_mul_odd_eq_neg_one_iff {m : ℕ} [NeZero m] (hm : Odd m) :
    (∏ x : (ZMod (2 * m))ˣ, x = -1) ↔ (∏ x : (ZMod m)ˣ, x = -1) := by
  classical
  have hcop : Nat.Coprime 2 m := Nat.coprime_two_left.mpr hm
  have hP2 : (∏ x : (ZMod 2)ˣ, x) = 1 := by decide
  have hcard2 : Fintype.card (ZMod 2)ˣ = 1 := by
    have : NeZero 2 := ⟨by norm_num⟩
    rw [ZMod.card_units_eq_totient]
    decide
  have hneg2 : (-1 : (ZMod 2)ˣ) = 1 := by decide
  constructor
  · intro h
    have h' := congrArg (unitsCRT hcop) h
    rw [unitsCRT_prod, unitsCRT_neg_one] at h'
    simpa [hcard2] using congrArg Prod.snd h'
  · intro h
    apply (unitsCRT hcop).injective
    rw [unitsCRT_prod, unitsCRT_neg_one, h]
    apply Prod.ext
    · rw [hP2, one_pow]
      exact hneg2.symm
    · rw [hcard2, pow_one]

/-- **Twice an odd number.**  For odd `m`, the product of all units modulo `2 * m` is `1`
if and only if the product of all units modulo `m` is `1`. -/
theorem prod_univ_units_zmod_two_mul_odd_eq_one_iff {m : ℕ} [NeZero m] (hm : Odd m) :
    (∏ x : (ZMod (2 * m))ˣ, x = 1) ↔ (∏ x : (ZMod m)ˣ, x = 1) := by
  classical
  have hcop : Nat.Coprime 2 m := Nat.coprime_two_left.mpr hm
  have hP2 : (∏ x : (ZMod 2)ˣ, x) = 1 := by decide
  have hcard2 : Fintype.card (ZMod 2)ˣ = 1 := by
    have : NeZero 2 := ⟨by norm_num⟩
    rw [ZMod.card_units_eq_totient]
    decide
  have hneg2 : (-1 : (ZMod 2)ˣ) = 1 := by decide
  constructor
  · intro h
    have h' := congrArg (unitsCRT hcop) h
    rw [unitsCRT_prod, map_one] at h'
    simpa [hcard2] using congrArg Prod.snd h'
  · intro h
    apply (unitsCRT hcop).injective
    rw [unitsCRT_prod, map_one, h]
    apply Prod.ext
    · rw [hP2, one_pow]
      rfl
    · rw [hcard2, pow_one]
      rfl

/-! ### Odd prime powers -/

private theorem isCyclic_prod_univ_eq_of_sq_eq_one {G : Type*} [CommGroup G] [Fintype G]
    [IsCyclic G] {y : G} (hy : y ^ 2 = 1) (hy1 : y ≠ 1) :
    y = ∏ x : G, x := by
  classical
  rw [prod_univ_eq_prod_filter_inv_eq_composite]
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

private lemma two_lt_prime_pow_composite {p : ℕ} (hp : p.Prime) (hp2 : p ≠ 2) {k : ℕ}
    (hk : 1 ≤ k) : 2 < p ^ k := by
  have h3 : 3 ≤ p := by
    have := hp.two_le
    omega
  have hle : p ≤ p ^ k := Nat.le_self_pow (by omega) p
  omega

/-- Generalized Wilson theorem for odd prime powers: for an odd prime `p` and `k ≥ 1`,
the product of all units modulo `p ^ k` is `-1`. -/
theorem prod_univ_units_zmod_prime_pow_eq_neg_one_composite (p k : ℕ) [Fact p.Prime]
    (hp2 : p ≠ 2) (hk : 1 ≤ k) :
    ∏ x : (ZMod (p ^ k))ˣ, x = -1 := by
  classical
  have hp : p.Prime := Fact.out
  have : Fact (2 < p ^ k) := ⟨two_lt_prime_pow_composite hp hp2 hk⟩
  have hcyc : IsCyclic (ZMod (p ^ k))ˣ := ZMod.isCyclic_units_of_prime_pow p hp hp2 k
  symm
  refine isCyclic_prod_univ_eq_of_sq_eq_one ?_ ?_
  · simp
  · intro h
    refine (ZMod.neg_one_ne_one (n := p ^ k)) ?_
    exact congrArg (Units.val : (ZMod (p ^ k))ˣ → ZMod (p ^ k)) h

/-! ### Powers of two -/

private lemma sq_two_pow_sub_one_composite (k : ℕ) (hk : 2 ≤ k) :
    ((2 : ZMod (2 ^ k)) ^ (k - 1)) ^ 2 = 0 := by
  rw [← pow_mul]
  rw [show (k - 1) * 2 = k + (k - 2) by omega, pow_add]
  have hkzero : (2 : ZMod (2 ^ k)) ^ k = 0 := by
    have hcast : ((2 ^ k : ℕ) : ZMod (2 ^ k)) = (2 : ZMod (2 ^ k)) ^ k := by
      rw [Nat.cast_pow]
      norm_num
    rw [← hcast]
    exact ZMod.natCast_self _
  rw [hkzero, zero_mul]

private lemma two_mul_two_pow_sub_one_composite (k : ℕ) (hk : 1 ≤ k) :
    (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) = 0 := by
  have hpow : (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) =
      (2 : ZMod (2 ^ k)) ^ k := by
    rw [mul_comm, ← pow_succ, show k - 1 + 1 = k by omega]
  rw [hpow]
  have hcast : ((2 ^ k : ℕ) : ZMod (2 ^ k)) = (2 : ZMod (2 ^ k)) ^ k := by
    rw [Nat.cast_pow]
    norm_num
  rw [← hcast]
  exact ZMod.natCast_self _

private lemma two_pow_half_ne_zero_composite (k : ℕ) (hk : 1 ≤ k) :
    (2 : ZMod (2 ^ k)) ^ (k - 1) ≠ 0 := by
  have hcast : (2 : ZMod (2 ^ k)) ^ (k - 1) =
      ((2 ^ (k - 1) : ℕ) : ZMod (2 ^ k)) := by
    rw [Nat.cast_pow]
    norm_num
  rw [hcast]
  intro hzero
  rw [ZMod.natCast_eq_zero_iff] at hzero
  have hpos : 0 < 2 ^ (k - 1) := by positivity
  have hle := Nat.le_of_dvd hpos hzero
  have hlt : 2 ^ (k - 1) < 2 ^ k := Nat.pow_lt_pow_right (by norm_num) (by omega)
  omega

private lemma two_pow_half_add_two_ne_zero_composite (k : ℕ) (hk : 3 ≤ k) :
    (2 : ZMod (2 ^ k)) ^ (k - 1) + 2 ≠ 0 := by
  have hcast : (2 : ZMod (2 ^ k)) ^ (k - 1) + 2 =
      ((2 ^ (k - 1) + 2 : ℕ) : ZMod (2 ^ k)) := by
    rw [Nat.cast_add, Nat.cast_pow]
    norm_num
  rw [hcast]
  intro hzero
  rw [ZMod.natCast_eq_zero_iff] at hzero
  have hpos : 0 < 2 ^ (k - 1) + 2 := by positivity
  have hle := Nat.le_of_dvd hpos hzero
  have hA : 4 ≤ 2 ^ (k - 1) := by
    calc 4 = 2 ^ 2 := by norm_num
      _ ≤ 2 ^ (k - 1) := Nat.pow_le_pow_right (by norm_num) (by omega)
  have hkpow : 2 ^ k = 2 ^ (k - 1) * 2 := by
    conv_lhs => rw [show k = (k - 1) + 1 by omega]
    rw [pow_succ]
  omega

/-- The unit `1 + 2 ^ (k - 1)` of `ZMod (2 ^ k)`, for `k ≥ 3`. -/
private def unitOneAddHalf_composite (k : ℕ) (hk : 3 ≤ k) : (ZMod (2 ^ k))ˣ :=
  ZMod.unitOfCoprime (1 + 2 ^ (k - 1)) (by
    refine Nat.Coprime.pow_right k (Nat.coprime_comm.mp (Nat.prime_two.coprime_iff_not_dvd.mpr ?_))
    have h2 : 2 ∣ 2 ^ (k - 1) := by
      refine ⟨2 ^ (k - 2), ?_⟩
      rw [show k - 1 = (k - 2) + 1 by omega, pow_succ]
      ring
    intro h
    have h1 : 2 ∣ 1 := by
      have := Nat.dvd_sub h h2
      rwa [show 1 + 2 ^ (k - 1) - 2 ^ (k - 1) = 1 by omega] at this
    omega)

@[simp]
private theorem coe_unitOneAddHalf_composite (k : ℕ) (hk : 3 ≤ k) :
    ((unitOneAddHalf_composite k hk : (ZMod (2 ^ k))ˣ) : ZMod (2 ^ k)) =
      1 + (2 : ZMod (2 ^ k)) ^ (k - 1) := by
  simp only [unitOneAddHalf_composite, ZMod.coe_unitOfCoprime]
  push_cast
  rfl

private lemma unitOneAddHalf_ne_one_composite (k : ℕ) (hk : 3 ≤ k) :
    unitOneAddHalf_composite k hk ≠ 1 := by
  intro hEq
  have hc : (1 : ZMod (2 ^ k)) + (2 : ZMod (2 ^ k)) ^ (k - 1) = 1 := by
    have := congrArg Units.val hEq
    simpa using this
  have hzero : (2 : ZMod (2 ^ k)) ^ (k - 1) = 0 := by
    calc (2 : ZMod (2 ^ k)) ^ (k - 1)
        = (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) - 1 := by ring
      _ = 0 := by rw [hc, sub_self]
  exact two_pow_half_ne_zero_composite k (by omega) hzero

private lemma unitOneAddHalf_ne_neg_one_composite (k : ℕ) (hk : 3 ≤ k) :
    unitOneAddHalf_composite k hk ≠ -1 := by
  intro hEq
  have hc : (1 : ZMod (2 ^ k)) + (2 : ZMod (2 ^ k)) ^ (k - 1) = -1 := by
    have := congrArg Units.val hEq
    simpa using this
  have hzero : (2 : ZMod (2 ^ k)) ^ (k - 1) + 2 = 0 := by
    calc (2 : ZMod (2 ^ k)) ^ (k - 1) + 2
        = (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) - (-1) := by ring
      _ = 0 := by rw [hc, sub_self]
  exact two_pow_half_add_two_ne_zero_composite k hk hzero

/-- For `k ≥ 3`, the product of all units modulo `2 ^ k` is `1`. -/
theorem prod_univ_units_zmod_two_pow_eq_one_composite (k : ℕ) (hk : 3 ≤ k) :
    ∏ x : (ZMod (2 ^ k))ˣ, x = 1 := by
  classical
  have hfact : Fact (2 < 2 ^ k) := ⟨by
    calc 2 < 2 ^ 3 := by norm_num
      _ ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) hk⟩
  have hneg1 : (-1 : (ZMod (2 ^ k))ˣ) ≠ 1 := by
    intro hEq
    exact (ZMod.neg_one_ne_one (n := 2 ^ k)) (by simpa using congrArg Units.val hEq)
  have hu2 : (unitOneAddHalf_composite k hk) ^ 2 = 1 := by
    apply Units.ext
    rw [Units.val_pow_eq_pow_val, coe_unitOneAddHalf_composite]
    have hh2 : ((2 : ZMod (2 ^ k)) ^ (k - 1)) ^ 2 = 0 :=
      sq_two_pow_sub_one_composite k (by omega)
    have h2h : (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) = 0 :=
      two_mul_two_pow_sub_one_composite k (by omega)
    calc (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) ^ 2
        = 1 + (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) +
            ((2 : ZMod (2 ^ k)) ^ (k - 1)) ^ 2 := by ring
      _ = 1 := by rw [h2h, hh2]; ring
  have hu1 : unitOneAddHalf_composite k hk ≠ 1 :=
    unitOneAddHalf_ne_one_composite k hk
  have hun : unitOneAddHalf_composite k hk ≠ -1 :=
    unitOneAddHalf_ne_neg_one_composite k hk
  exact prod_univ_eq_one_of_two_distinct_involutions (a := (-1 : (ZMod (2 ^ k))ˣ))
    (b := unitOneAddHalf_composite k hk) (by simp) hu2 hneg1 hu1 (Ne.symm hun)

/-! ### Small moduli and the number-theoretic splitting lemma -/

/-- The moduli `n` for which the product of all units modulo `n` is `-1`:
`n = 1`, `n = 2`, `n = 4`, `n = p ^ k` or `n = 2 * p ^ k` for an odd prime `p`. -/
def WilsonNegOneModuli (n : ℕ) : Prop :=
  n = 1 ∨ n = 2 ∨ n = 4 ∨
    ∃ p k : ℕ, p.Prime ∧ p ≠ 2 ∧ 1 ≤ k ∧ (n = p ^ k ∨ n = 2 * p ^ k)

theorem prod_univ_units_zmod_one_eq_neg_one :
    ∏ x : (ZMod 1)ˣ, x = -1 := by decide

theorem prod_univ_units_zmod_two_eq_neg_one_composite :
    ∏ x : (ZMod 2)ˣ, x = -1 := by decide

theorem prod_univ_units_zmod_four_eq_neg_one_composite :
    ∏ x : (ZMod 4)ˣ, x = -1 := by decide

/-- Any `n ≥ 1` which is neither a power of `2` nor a modulus in
`WilsonNegOneModuli` splits as a product of two coprime numbers both larger than `2`. -/
private lemma exists_coprime_split_or_two_pow {n : ℕ} (hn : 1 ≤ n)
    (hS : ¬ WilsonNegOneModuli n) :
    (∃ a : ℕ, n = 2 ^ a) ∨
      ∃ m k : ℕ, 2 < m ∧ 2 < k ∧ m * k = n ∧ Nat.Coprime m k := by
  classical
  by_cases h2 : ∃ a : ℕ, n = 2 ^ a
  · exact Or.inl h2
  · right
    have hn0 : n ≠ 0 := by omega
    have hodd : ∃ p, p.Prime ∧ p ≠ 2 ∧ p ∣ n := by
      by_contra h
      push Not at h
      have hn1 : n ≠ 1 := by
        intro h1
        exact h2 ⟨0, by simp [h1]⟩
      obtain ⟨p, hp, hpn⟩ := Nat.exists_prime_and_dvd hn1
      have hp2 : p = 2 := by
        by_contra hne
        exact h p hp hne hpn
      subst hp2
      have hpf : n.primeFactors = {2} := by
        ext q
        simp only [Finset.mem_singleton]
        constructor
        · intro hq
          have hqprime := Nat.prime_of_mem_primeFactors hq
          have hqdvd : q ∣ n := Nat.dvd_of_mem_primeFactors hq
          by_contra hq2
          exact h q hqprime hq2 hqdvd
        · intro hq
          rw [hq]
          exact Nat.mem_primeFactors.mpr ⟨hp, hpn, hn0⟩
      have hprod := Nat.prod_primeFactors_pow_factorization hn0
      rw [hpf, Finset.prod_singleton] at hprod
      exact h2 ⟨n.factorization 2, hprod⟩
    obtain ⟨p, hp, hp2, hpdiv⟩ := hodd
    let m := p ^ n.factorization p
    let k := n / m
    have hmul : m * k = n := Nat.ordProj_mul_ordCompl_eq_self n p
    have hcop : Nat.Coprime m k := (Nat.coprime_ordCompl hp hn0).pow_left (n.factorization p)
    have ha : 1 ≤ n.factorization p := (hp.dvd_iff_one_le_factorization hn0).mp hpdiv
    have hm : 2 < m := by
      have hp3 : 3 ≤ p := by
        have := hp.two_le
        omega
      have hle : p ≤ m := Nat.le_self_pow (by omega) p
      omega
    have hkpos : 0 < k := by
      rcases Nat.eq_zero_or_pos k with hk0 | hkpos
      · rw [hk0, mul_zero] at hmul
        omega
      · exact hkpos
    have hk : 2 < k := by
      by_contra hle
      interval_cases k
      · apply hS
        refine Or.inr (Or.inr (Or.inr ⟨p, n.factorization p, hp, hp2, ha, Or.inl ?_⟩))
        simpa [m] using hmul.symm
      · apply hS
        refine Or.inr (Or.inr (Or.inr ⟨p, n.factorization p, hp, hp2, ha, Or.inr ?_⟩))
        simpa [m, mul_comm] using hmul.symm
    exact ⟨m, k, hm, hk, hmul, hcop⟩

/-! ### The classification theorem -/

open Classical in
/-- **Classification of the product of all units.**  For `n ≥ 1`, the product of all
elements of `(ZMod n)ˣ` is `-1` for `n = 1, 2, 4`, `n = p ^ k` and `n = 2 * p ^ k`
(`p` odd prime, `k ≥ 1`), and is `1` otherwise. -/
theorem prod_univ_units_zmod_classification (n : ℕ) [NeZero n] :
    (∏ x : (ZMod n)ˣ, x) = if WilsonNegOneModuli n then -1 else 1 := by
  classical
  by_cases hS : WilsonNegOneModuli n
  · simp only [hS, ↓reduceIte]
    rcases hS with h1 | h2 | h4 | ⟨p, k, hp, hp2, hk, hmul⟩
    · subst h1
      exact prod_univ_units_zmod_one_eq_neg_one
    · subst h2
      exact prod_univ_units_zmod_two_eq_neg_one_composite
    · subst h4
      exact prod_univ_units_zmod_four_eq_neg_one_composite
    · have : Fact p.Prime := ⟨hp⟩
      have hoddp : Odd p := hp.odd_iff.mpr (by
        have := hp.two_le
        omega)
      rcases hmul with rfl | rfl
      · exact prod_univ_units_zmod_prime_pow_eq_neg_one_composite p k hp2 hk
      · rw [prod_univ_units_zmod_two_mul_odd_eq_neg_one_iff (hoddp.pow)]
        exact prod_univ_units_zmod_prime_pow_eq_neg_one_composite p k hp2 hk
  · simp only [hS, ↓reduceIte]
    have hn : 1 ≤ n := NeZero.pos n
    rcases exists_coprime_split_or_two_pow hn hS with ⟨a, ha⟩ | ⟨m, k, hm, hk, hmk, hcop⟩
    · subst ha
      have ha3 : 3 ≤ a := by
        by_contra hlt
        have hle : a ≤ 2 := by omega
        interval_cases a
        · exact hS (by simp [WilsonNegOneModuli])
        · exact hS (by simp [WilsonNegOneModuli])
        · exact hS (by simp [WilsonNegOneModuli])
      exact prod_univ_units_zmod_two_pow_eq_one_composite a ha3
    · have : NeZero m := ⟨by omega⟩
      have : NeZero k := ⟨by omega⟩
      subst n
      exact prod_univ_units_zmod_mul_eq_one hcop hm hk

private lemma one_ne_neg_one_units_of_not_mem {n : ℕ} [NeZero n]
    (h : ¬ WilsonNegOneModuli n) : (1 : (ZMod n)ˣ) ≠ -1 := by
  intro hEq
  have hc : (1 : ZMod n) = -1 := by
    have := congrArg Units.val hEq
    simpa using this
  have h2 : ((2 : ℕ) : ZMod n) = 0 := by
    have hh : (1 : ZMod n) + 1 = 0 := by
      nth_rewrite 1 [hc]
      simp
    calc ((2 : ℕ) : ZMod n) = (1 : ZMod n) + 1 := by norm_num
      _ = 0 := hh
  have hdvd : n ∣ 2 := (ZMod.natCast_eq_zero_iff 2 n).mp h2
  have hle : n ≤ 2 := Nat.le_of_dvd (by norm_num) hdvd
  have hpos : 0 < n := NeZero.pos n
  interval_cases n
  · exact h (by simp [WilsonNegOneModuli])
  · exact h (by simp [WilsonNegOneModuli])

/-- For `n ≥ 1`, the product of all units of `(ZMod n)ˣ` is `-1` if and only if
`n = 1`, `n = 2`, `n = 4`, `n = p ^ k` or `n = 2 * p ^ k` for an odd prime `p`. -/
theorem prod_univ_units_zmod_eq_neg_one_iff (n : ℕ) [NeZero n] :
    (∏ x : (ZMod n)ˣ, x) = -1 ↔ WilsonNegOneModuli n := by
  rw [prod_univ_units_zmod_classification n]
  by_cases h : WilsonNegOneModuli n
  · simp [h]
  · simp only [h, ↓reduceIte]
    exact ⟨fun h1 => absurd h1 (one_ne_neg_one_units_of_not_mem h), fun hf => hf.elim⟩

/-- For `n ≥ 1` outside the exceptional list, the product of all units of `(ZMod n)ˣ`
is `1`. -/
theorem prod_univ_units_zmod_eq_one_of_not (n : ℕ) [NeZero n]
    (h : ¬ WilsonNegOneModuli n) :
    ∏ x : (ZMod n)ˣ, x = 1 := by
  rw [prod_univ_units_zmod_classification n]
  simp [h]

/-! ### The same statements with the product evaluated in `ZMod n` -/

theorem prod_univ_units_coe_zmod_eq_neg_one_iff (n : ℕ) [NeZero n] :
    (∏ x : (ZMod n)ˣ, (x : ZMod n)) = -1 ↔ WilsonNegOneModuli n := by
  rw [← Units.coe_prod]
  constructor
  · intro h
    exact (prod_univ_units_zmod_eq_neg_one_iff n).mp (Units.ext (by simpa using h))
  · intro h
    have hP := (prod_univ_units_zmod_eq_neg_one_iff n).mpr h
    rw [hP]
    simp

theorem prod_univ_units_coe_zmod_eq_one_of_not (n : ℕ) [NeZero n]
    (h : ¬ WilsonNegOneModuli n) :
    (∏ x : (ZMod n)ˣ, (x : ZMod n)) = 1 := by
  rw [← Units.coe_prod, prod_univ_units_zmod_eq_one_of_not n h]
  simp

open Classical in
theorem prod_univ_units_coe_zmod_classification (n : ℕ) [NeZero n] :
    (∏ x : (ZMod n)ˣ, (x : ZMod n)) = if WilsonNegOneModuli n then -1 else 1 := by
  rw [← Units.coe_prod, prod_univ_units_zmod_classification n]
  split_ifs with h
  · simp
  · simp

open Classical in
/-- The classification in the units group, stated with the hypothesis `1 ≤ n`. -/
theorem prod_univ_units_zmod_classification_of_pos (n : ℕ) (hn : 1 ≤ n) :
    haveI : NeZero n := ⟨by omega⟩
    (∏ x : (ZMod n)ˣ, x) = if WilsonNegOneModuli n then -1 else 1 := by
  have : NeZero n := ⟨by omega⟩
  exact prod_univ_units_zmod_classification n

open Classical in
/-- The classification in `ZMod n`, stated with the hypothesis `1 ≤ n`. -/
theorem prod_univ_units_coe_zmod_classification_of_pos (n : ℕ) (hn : 1 ≤ n) :
    haveI : NeZero n := ⟨by omega⟩
    (∏ x : (ZMod n)ˣ, (x : ZMod n)) = if WilsonNegOneModuli n then -1 else 1 := by
  have : NeZero n := ⟨by omega⟩
  exact prod_univ_units_coe_zmod_classification n

/-- The `-1` criterion in `ZMod n`, stated with the hypothesis `1 ≤ n`. -/
theorem prod_univ_units_coe_zmod_eq_neg_one_iff_of_pos (n : ℕ) (hn : 1 ≤ n) :
    haveI : NeZero n := ⟨by omega⟩
    (∏ x : (ZMod n)ˣ, (x : ZMod n)) = -1 ↔ WilsonNegOneModuli n := by
  have : NeZero n := ⟨by omega⟩
  exact prod_univ_units_coe_zmod_eq_neg_one_iff n

/-- The "otherwise" statement in `ZMod n`, stated with the hypothesis `1 ≤ n`. -/
theorem prod_univ_units_coe_zmod_eq_one_of_not_of_pos (n : ℕ) (hn : 1 ≤ n)
    (h : ¬ WilsonNegOneModuli n) :
    haveI : NeZero n := ⟨by omega⟩
    (∏ x : (ZMod n)ˣ, (x : ZMod n)) = 1 := by
  have : NeZero n := ⟨by omega⟩
  exact prod_univ_units_coe_zmod_eq_one_of_not n h

end F2Toy

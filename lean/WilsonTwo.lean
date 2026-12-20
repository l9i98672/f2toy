import Mathlib.RingTheory.ZMod.UnitsCyclic

/-!
# Generalized Wilson theorem for powers of two

For `k ≥ 1`, the product of all units of `ZMod (2 ^ k)` is:

* `-1` for `k = 1, 2` (`prod_univ_units_zmod_two_pow_eq_neg_one`, with the
  explicit cases `prod_univ_units_zmod_two_eq_neg_one` and
  `prod_univ_units_zmod_four_eq_neg_one`);
* `1` for `k ≥ 3` (`prod_univ_units_zmod_two_pow_eq_one`).

The combined statement is `prod_univ_units_zmod_two_pow`. Versions with the
product evaluated in the ring `ZMod (2 ^ k)` itself are
`prod_univ_units_coe_zmod_two_pow_eq_one` and
`prod_univ_units_coe_zmod_two_pow_eq_neg_one`.

The proof for `k ≥ 3` goes through the classification of involutions:

* `sq_eq_one_iff_zmod_two_pow`: for `k ≥ 3`, the solutions of `x ^ 2 = 1` in
  `ZMod (2 ^ k)` are exactly `1`, `-1`, `1 + 2 ^ (k - 1)`, `-1 + 2 ^ (k - 1)`.
  This is proved by lifting `x` to an integer `a`: one shows `a` is odd, writes
  `a = 2b + 1`, and uses that one of `b`, `b + 1` is even.
* `sq_eq_one_iff_units_zmod_two_pow`: the corresponding unit statement, with
  `±(1 + 2 ^ (k - 1))` packaged as `± unitOneAddHalf`.
* `card_sq_eq_one_units_zmod_two_pow`: there are exactly `4` such units.
* `prod_univ_eq_prod_filter_inv_eq'`: in a finite commutative group the product
  of all elements equals the product of the involutions. Applying this to
  `(ZMod (2 ^ k))ˣ` and multiplying the four involutions gives `1`.

The cases `k = 1, 2` are evaluated directly by kernel reduction (`decide`).
No new axioms are used.
-/

namespace F2Toy

open Finset

private lemma zmod_eq_of_int_dvd_sub {n : ℕ} {a b : ℤ} (h : (n : ℤ) ∣ a - b) :
    (a : ZMod n) = (b : ZMod n) := by
  rw [← sub_eq_zero, ← Int.cast_sub]
  exact (ZMod.intCast_zmod_eq_zero_iff_dvd (a - b) n).mpr h

private lemma zmod_eq_one_of_dvd {n : ℕ} {a : ℤ} (h : (n : ℤ) ∣ a - 1) :
    (a : ZMod n) = 1 := by
  simpa using zmod_eq_of_int_dvd_sub h

private lemma zmod_eq_neg_one_of_dvd {n : ℕ} {a : ℤ} (h : (n : ℤ) ∣ a + 1) :
    (a : ZMod n) = -1 := by
  have h' : (n : ℤ) ∣ a - (-1) := by simpa using h
  simpa using zmod_eq_of_int_dvd_sub h'

private lemma two_pow_eq_two_pow_pred_mul_two {k : ℕ} (hk : 1 ≤ k) :
    (2 : ℤ) ^ k = (2 : ℤ) ^ (k - 1) * 2 := by
  conv_lhs => rw [show k = (k - 1) + 1 by omega]
  rw [pow_succ]

private lemma nat_two_pow_eq_two_pow_pred_mul_two {k : ℕ} (hk : 1 ≤ k) :
    ((2 ^ k : ℕ) : ℤ) = (2 : ℤ) ^ (k - 1) * 2 := by
  rw [Nat.cast_pow]
  norm_num
  exact two_pow_eq_two_pow_pred_mul_two hk

private lemma two_pow_dvd_pred_or_succ {k : ℕ} (hk : 3 ≤ k) {a : ℤ}
    (h : ((2 : ℤ) ^ k) ∣ a ^ 2 - 1) :
    ((2 : ℤ) ^ (k - 1)) ∣ a - 1 ∨ ((2 : ℤ) ^ (k - 1)) ∣ a + 1 := by
  have ha2 : (2 : ℤ) ∣ a ^ 2 - 1 := by
    apply dvd_trans ?_ h
    rw [two_pow_eq_two_pow_pred_mul_two (by omega)]
    exact ⟨(2 : ℤ) ^ (k - 1), by ring⟩
  have hodd : ¬ (2 : ℤ) ∣ a := by
    intro h2a
    have h2a2 : (2 : ℤ) ∣ a ^ 2 := by
      obtain ⟨c, rfl⟩ := h2a
      exact ⟨2 * c ^ 2, by ring⟩
    have h21 : (2 : ℤ) ∣ 1 := by
      have h := dvd_sub h2a2 ha2
      rwa [show a ^ 2 - (a ^ 2 - 1) = 1 by ring] at h
    norm_num at h21
  rcases Int.even_or_odd' a with ⟨b, rfl | rfl⟩
  · exact absurd ⟨b, by ring⟩ hodd
  have h' : ((2 : ℤ) ^ (k - 2)) ∣ b * (b + 1) := by
    have he : ((2 : ℤ) ^ k) = 4 * (2 : ℤ) ^ (k - 2) := by
      conv_lhs => rw [show k = (k - 2) + 2 by omega]
      rw [pow_add]
      ring
    have hb : (2 * b + 1) ^ 2 - 1 = 4 * (b * (b + 1)) := by ring
    rw [he, hb] at h
    exact (mul_dvd_mul_iff_left (by norm_num : (4 : ℤ) ≠ 0)).mp (by
      simpa [mul_comm, mul_left_comm, mul_assoc] using h)
  rcases Int.even_or_odd' b with ⟨c, rfl | rfl⟩
  · have h'' : ((2 : ℤ) ^ (k - 3)) ∣ c * (2 * c + 1) := by
      have he : ((2 : ℤ) ^ (k - 2)) = 2 * (2 : ℤ) ^ (k - 3) := by
        rw [show k - 2 = (k - 3) + 1 by omega, pow_succ]
        ring
      have hb : (2 * c) * (2 * c + 1) = 2 * (c * (2 * c + 1)) := by ring
      rw [he, hb] at h'
      exact (mul_dvd_mul_iff_left (by norm_num : (2 : ℤ) ≠ 0)).mp (by
        simpa [mul_comm, mul_left_comm, mul_assoc] using h')
    have hcop : IsCoprime ((2 : ℤ) ^ (k - 3)) (2 * c + 1) := by
      have hodd : Odd (2 * c + 1) := ⟨c, by ring⟩
      exact (isCoprime_comm.mpr hodd.isCoprime_two).pow_left
    have hc : ((2 : ℤ) ^ (k - 3)) ∣ c := by
      exact hcop.dvd_of_dvd_mul_left (by simpa [mul_comm] using h'')
    refine Or.inl ?_
    obtain ⟨q, rfl⟩ := hc
    refine ⟨q, ?_⟩
    have hp : ((2 : ℤ) ^ (k - 1)) = 4 * (2 : ℤ) ^ (k - 3) := by
      rw [show k - 1 = (k - 3) + 2 by omega, pow_add]
      ring
    rw [hp]
    ring
  · have h'' : ((2 : ℤ) ^ (k - 3)) ∣ (c + 1) * (2 * (c + 1) - 1) := by
      have he : ((2 : ℤ) ^ (k - 2)) = 2 * (2 : ℤ) ^ (k - 3) := by
        rw [show k - 2 = (k - 3) + 1 by omega, pow_succ]
        ring
      have hb : (2 * c + 1) * (2 * c + 1 + 1) = 2 * ((c + 1) * (2 * (c + 1) - 1)) := by
        ring
      rw [he, hb] at h'
      exact (mul_dvd_mul_iff_left (by norm_num : (2 : ℤ) ≠ 0)).mp (by
        simpa [mul_comm, mul_left_comm, mul_assoc] using h')
    have hcop : IsCoprime ((2 : ℤ) ^ (k - 3)) (2 * (c + 1) - 1) := by
      have hodd : Odd (2 * (c + 1) - 1) := ⟨c, by ring⟩
      exact (isCoprime_comm.mpr hodd.isCoprime_two).pow_left
    have hc : ((2 : ℤ) ^ (k - 3)) ∣ (c + 1) := by
      exact hcop.dvd_of_dvd_mul_left (by simpa [mul_comm] using h'')
    refine Or.inr ?_
    obtain ⟨q, hq⟩ := hc
    refine ⟨q, ?_⟩
    have hp : ((2 : ℤ) ^ (k - 1)) = 4 * (2 : ℤ) ^ (k - 3) := by
      rw [show k - 1 = (k - 3) + 2 by omega, pow_add]
      ring
    have e : 2 * (2 * c + 1) + 1 + 1 = 4 * (c + 1) := by ring
    rw [e, hq, hp]
    ring

private lemma sq_two_pow_sub_one (k : ℕ) (hk : 2 ≤ k) :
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

private lemma two_mul_two_pow_sub_one (k : ℕ) (hk : 1 ≤ k) :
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

/-- Classification of the solutions of `x ^ 2 = 1` in `ZMod (2 ^ k)` for `k ≥ 3`:
they are `±1` and `±(1 + 2^(k-1))`. -/
theorem sq_eq_one_iff_zmod_two_pow (k : ℕ) (hk : 3 ≤ k) (x : ZMod (2 ^ k)) :
    x ^ 2 = 1 ↔
      x = 1 ∨ x = -1 ∨
      x = 1 + (2 : ZMod (2 ^ k)) ^ (k - 1) ∨
      x = -1 + (2 : ZMod (2 ^ k)) ^ (k - 1) := by
  set h : ZMod (2 ^ k) := (2 : ZMod (2 ^ k)) ^ (k - 1) with hh
  have hh2 : h ^ 2 = 0 := sq_two_pow_sub_one k (by omega)
  have h2h : (2 : ZMod (2 ^ k)) * h = 0 := two_mul_two_pow_sub_one k (by omega)
  constructor
  · intro hx
    obtain ⟨a, ha⟩ := ZMod.intCast_surjective (n := 2 ^ k) x
    have hzero : ((a ^ 2 - 1 : ℤ) : ZMod (2 ^ k)) = 0 := by
      push_cast
      rw [ha, hx]
      ring
    have hdiv : ((2 : ℤ) ^ k) ∣ a ^ 2 - 1 := by
      have := (ZMod.intCast_zmod_eq_zero_iff_dvd (a ^ 2 - 1) (2 ^ k)).mp hzero
      simpa using this
    have hpk : ((2 ^ k : ℕ) : ℤ) = (2 : ℤ) ^ (k - 1) * 2 :=
      nat_two_pow_eq_two_pow_pred_mul_two (by omega)
    rcases two_pow_dvd_pred_or_succ hk hdiv with hd | hd
    · obtain ⟨t, ht⟩ := hd
      rcases Int.even_or_odd' t with ⟨s, rfl | rfl⟩
      · left
        rw [← ha]
        apply zmod_eq_one_of_dvd
        refine ⟨s, ?_⟩
        calc a - 1 = (2 : ℤ) ^ (k - 1) * (2 * s) := ht
          _ = ((2 ^ k : ℕ) : ℤ) * s := by rw [hpk]; ring
      · right; right; left
        rw [← ha]
        have hb : (a : ZMod (2 ^ k)) =
            (((1 : ℤ) + (2 : ℤ) ^ (k - 1) : ℤ) : ZMod (2 ^ k)) := by
          apply zmod_eq_of_int_dvd_sub
          refine ⟨s, ?_⟩
          calc a - (1 + (2 : ℤ) ^ (k - 1)) = (a - 1) - (2 : ℤ) ^ (k - 1) := by ring
            _ = (2 : ℤ) ^ (k - 1) * (2 * s + 1) - (2 : ℤ) ^ (k - 1) := by rw [ht]
            _ = ((2 ^ k : ℕ) : ℤ) * s := by rw [hpk]; ring
        rw [hb]
        push_cast
        rfl
    · obtain ⟨t, ht⟩ := hd
      rcases Int.even_or_odd' t with ⟨s, rfl | rfl⟩
      · right; left
        rw [← ha]
        apply zmod_eq_neg_one_of_dvd
        refine ⟨s, ?_⟩
        calc a + 1 = (2 : ℤ) ^ (k - 1) * (2 * s) := ht
          _ = ((2 ^ k : ℕ) : ℤ) * s := by rw [hpk]; ring
      · right; right; right
        rw [← ha]
        have hb : (a : ZMod (2 ^ k)) =
            (((-1 : ℤ) + (2 : ℤ) ^ (k - 1) : ℤ) : ZMod (2 ^ k)) := by
          apply zmod_eq_of_int_dvd_sub
          refine ⟨s, ?_⟩
          calc a - (-1 + (2 : ℤ) ^ (k - 1)) = (a + 1) - (2 : ℤ) ^ (k - 1) := by ring
            _ = (2 : ℤ) ^ (k - 1) * (2 * s + 1) - (2 : ℤ) ^ (k - 1) := by rw [ht]
            _ = ((2 ^ k : ℕ) : ℤ) * s := by rw [hpk]; ring
        rw [hb]
        push_cast
        rfl
  · rintro (rfl | rfl | rfl | rfl)
    · norm_num
    · norm_num
    · calc (1 + h) ^ 2 = 1 + (2 : ZMod (2 ^ k)) * h + h ^ 2 := by ring
        _ = 1 := by rw [h2h, hh2]; ring
    · calc (-1 + h) ^ 2 = 1 - (2 : ZMod (2 ^ k)) * h + h ^ 2 := by ring
        _ = 1 := by rw [h2h, hh2]; ring

/-- The unit `1 + 2 ^ (k - 1)` of `ZMod (2 ^ k)`, for `k ≥ 3`. -/
def unitOneAddHalf (k : ℕ) (hk : 3 ≤ k) : (ZMod (2 ^ k))ˣ :=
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
theorem coe_unitOneAddHalf (k : ℕ) (hk : 3 ≤ k) :
    ((unitOneAddHalf k hk : (ZMod (2 ^ k))ˣ) : ZMod (2 ^ k)) =
      1 + (2 : ZMod (2 ^ k)) ^ (k - 1) := by
  simp only [unitOneAddHalf, ZMod.coe_unitOfCoprime]
  push_cast
  rfl

/-- The units of `ZMod (2 ^ k)` squaring to `1` are exactly
`±1` and `±(1 + 2 ^ (k - 1))`, for `k ≥ 3`. -/
theorem sq_eq_one_iff_units_zmod_two_pow (k : ℕ) (hk : 3 ≤ k)
    (u : (ZMod (2 ^ k))ˣ) :
    u ^ 2 = 1 ↔
      u = 1 ∨ u = -1 ∨ u = unitOneAddHalf k hk ∨ u = -unitOneAddHalf k hk := by
  constructor
  · intro hu
    have hx : ((u : ZMod (2 ^ k))) ^ 2 = 1 := by
      rw [← Units.val_pow_eq_pow_val, hu]
      rfl
    rcases (sq_eq_one_iff_zmod_two_pow k hk (u : ZMod (2 ^ k))).mp hx with h | h | h | h
    · left
      exact Units.ext h
    · right; left
      exact Units.ext (by simpa using h)
    · right; right; left
      apply Units.ext
      rw [h, coe_unitOneAddHalf]
    · right; right; right
      apply Units.ext
      rw [h]
      simp only [Units.val_neg, coe_unitOneAddHalf]
      have h2h : (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) = 0 :=
        two_mul_two_pow_sub_one k (by omega)
      calc -1 + (2 : ZMod (2 ^ k)) ^ (k - 1)
          = -(1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) +
              (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) := by ring
        _ = -(1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) := by rw [h2h, add_zero]
  · rintro (rfl | rfl | rfl | rfl)
    · simp
    · simp
    · apply Units.ext
      rw [Units.val_pow_eq_pow_val, coe_unitOneAddHalf]
      exact (sq_eq_one_iff_zmod_two_pow k hk _).mpr (Or.inr (Or.inr (Or.inl rfl)))
    · apply Units.ext
      rw [Units.val_pow_eq_pow_val]
      simp only [Units.val_neg, coe_unitOneAddHalf]
      have h2h : (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) = 0 :=
        two_mul_two_pow_sub_one k (by omega)
      have hneg : -(1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) =
          -1 + (2 : ZMod (2 ^ k)) ^ (k - 1) := by
        calc -(1 + (2 : ZMod (2 ^ k)) ^ (k - 1))
            = (-1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) -
                (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) := by ring
          _ = -1 + (2 : ZMod (2 ^ k)) ^ (k - 1) := by rw [h2h, sub_zero]
      rw [hneg]
      exact (sq_eq_one_iff_zmod_two_pow k hk _).mpr (Or.inr (Or.inr (Or.inr rfl)))

private lemma two_pow_half_ne_zero (k : ℕ) (hk : 1 ≤ k) :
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

private lemma two_pow_half_add_two_ne_zero (k : ℕ) (hk : 3 ≤ k) :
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

private lemma two_ne_zero_zmod_two_pow (k : ℕ) (hk : 3 ≤ k) :
    (2 : ZMod (2 ^ k)) ≠ 0 := by
  have : Fact (2 < 2 ^ k) := ⟨by
    calc 2 < 2 ^ 3 := by norm_num
      _ ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) hk⟩
  intro htwo
  apply ZMod.neg_one_ne_one (n := 2 ^ k)
  calc (-1 : ZMod (2 ^ k)) = 1 - 2 := by ring
    _ = 1 := by rw [htwo, sub_zero]

private lemma one_ne_neg_one_units_two_pow (k : ℕ) (hk : 3 ≤ k) :
    (1 : (ZMod (2 ^ k))ˣ) ≠ -1 := by
  have : Fact (2 < 2 ^ k) := ⟨by
    calc 2 < 2 ^ 3 := by norm_num
      _ ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) hk⟩
  intro hEq
  have hc : (-1 : ZMod (2 ^ k)) = 1 := by
    have := congrArg Units.val hEq
    simpa using this.symm
  exact ZMod.neg_one_ne_one hc

private lemma unitOneAddHalf_ne_one (k : ℕ) (hk : 3 ≤ k) :
    unitOneAddHalf k hk ≠ 1 := by
  intro hEq
  have hc : (1 : ZMod (2 ^ k)) + (2 : ZMod (2 ^ k)) ^ (k - 1) = 1 := by
    have := congrArg Units.val hEq
    simpa using this
  have hzero : (2 : ZMod (2 ^ k)) ^ (k - 1) = 0 := by
    calc (2 : ZMod (2 ^ k)) ^ (k - 1)
        = (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) - 1 := by ring
      _ = 0 := by rw [hc, sub_self]
  exact two_pow_half_ne_zero k (by omega) hzero

private lemma unitOneAddHalf_ne_neg_one (k : ℕ) (hk : 3 ≤ k) :
    unitOneAddHalf k hk ≠ -1 := by
  intro hEq
  have hc : (1 : ZMod (2 ^ k)) + (2 : ZMod (2 ^ k)) ^ (k - 1) = -1 := by
    have := congrArg Units.val hEq
    simpa using this
  have hzero : (2 : ZMod (2 ^ k)) ^ (k - 1) + 2 = 0 := by
    calc (2 : ZMod (2 ^ k)) ^ (k - 1) + 2
        = (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) - (-1) := by ring
      _ = 0 := by rw [hc, sub_self]
  exact two_pow_half_add_two_ne_zero k hk hzero

private lemma unitOneAddHalf_ne_neg_self (k : ℕ) (hk : 3 ≤ k) :
    unitOneAddHalf k hk ≠ -unitOneAddHalf k hk := by
  intro hEq
  have hc : (1 : ZMod (2 ^ k)) + (2 : ZMod (2 ^ k)) ^ (k - 1) =
      -(1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) := by
    have := congrArg Units.val hEq
    simpa using this
  have hsum : (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) +
      (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) = 0 := by
    calc (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) + (1 + (2 : ZMod (2 ^ k)) ^ (k - 1))
        = (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) -
            (-(1 + (2 : ZMod (2 ^ k)) ^ (k - 1))) := by ring
      _ = 0 := by
        nth_rewrite 1 [hc]
        exact sub_self _
  have h2h : (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) = 0 :=
    two_mul_two_pow_sub_one k (by omega)
  have htwo : (2 : ZMod (2 ^ k)) = 0 := by
    calc (2 : ZMod (2 ^ k))
        = 2 + (2 : ZMod (2 ^ k)) * (2 : ZMod (2 ^ k)) ^ (k - 1) := by rw [h2h, add_zero]
      _ = (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) +
            (1 + (2 : ZMod (2 ^ k)) ^ (k - 1)) := by ring
      _ = 0 := hsum
  exact two_ne_zero_zmod_two_pow k hk htwo

private theorem prod_univ_eq_prod_filter_inv_eq' {G : Type*} [CommGroup G] [Fintype G]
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

theorem sq_eq_one_iff_units_zmod_two (u : (ZMod 2)ˣ) :
    u ^ 2 = 1 ↔ u = 1 := by
  revert u
  decide

theorem sq_eq_one_iff_units_zmod_four (u : (ZMod 4)ˣ) :
    u ^ 2 = 1 ↔ u = 1 ∨ u = -1 := by
  revert u
  decide

theorem sq_eq_one_iff_zmod_two (x : ZMod 2) :
    x ^ 2 = 1 ↔ x = 1 := by
  revert x
  decide

theorem sq_eq_one_iff_zmod_four (x : ZMod 4) :
    x ^ 2 = 1 ↔ x = 1 ∨ x = -1 := by
  revert x
  decide

/-- Generalized Wilson theorem for powers of two, `k ≥ 3`: the product of all units
modulo `2 ^ k` is `1`. -/
theorem prod_univ_units_zmod_two_pow_eq_one (k : ℕ) (hk : 3 ≤ k) :
    ∏ x : (ZMod (2 ^ k))ˣ, x = 1 := by
  classical
  set uH : (ZMod (2 ^ k))ˣ := unitOneAddHalf k hk with huHdef
  have huH : (uH : ZMod (2 ^ k)) = 1 + (2 : ZMod (2 ^ k)) ^ (k - 1) := by
    rw [huHdef]
    exact coe_unitOneAddHalf k hk
  have h1neg : (1 : (ZMod (2 ^ k))ˣ) ≠ -1 := one_ne_neg_one_units_two_pow k hk
  have hu1 : uH ≠ 1 := by rw [huHdef]; exact unitOneAddHalf_ne_one k hk
  have hun1 : uH ≠ -1 := by rw [huHdef]; exact unitOneAddHalf_ne_neg_one k hk
  have hunegh : uH ≠ -uH := by rw [huHdef]; exact unitOneAddHalf_ne_neg_self k hk
  have hnegU1 : (-uH) ≠ 1 := by
    intro hEq
    apply hun1
    have := congrArg Neg.neg hEq
    simpa using this
  have hnegUneg1 : (-uH) ≠ -1 := by
    intro hEq
    exact hu1 (neg_inj.mp hEq)
  rw [prod_univ_eq_prod_filter_inv_eq']
  have hT : Finset.univ.filter (fun x : (ZMod (2 ^ k))ˣ => x⁻¹ = x) =
      {1, -1, uH, -uH} := by
    ext u
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert,
      Finset.mem_singleton]
    constructor
    · intro hu
      have hu2 : u ^ 2 = 1 := by
        have hm := inv_eq_iff_mul_eq_one.mp hu
        simpa [pow_two] using hm
      exact (sq_eq_one_iff_units_zmod_two_pow k hk u).mp hu2
    · intro hu
      have hu2 : u ^ 2 = 1 := (sq_eq_one_iff_units_zmod_two_pow k hk u).mpr hu
      have hm : u * u = 1 := by simpa [pow_two] using hu2
      exact inv_eq_iff_mul_eq_one.mpr hm
  rw [hT]
  have hnot1 : (1 : (ZMod (2 ^ k))ˣ) ∉ ({-1, uH, -uH} : Finset (ZMod (2 ^ k))ˣ) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨h1neg, fun h => hu1 h.symm, fun h => hnegU1 h.symm⟩
  have hnot2 : (-1 : (ZMod (2 ^ k))ˣ) ∉ ({uH, -uH} : Finset (ZMod (2 ^ k))ˣ) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨hun1.symm, hnegUneg1.symm⟩
  have hnot3 : uH ∉ ({-uH} : Finset (ZMod (2 ^ k))ˣ) := by
    simpa using hunegh
  rw [Finset.prod_insert hnot1, Finset.prod_insert hnot2, Finset.prod_insert hnot3,
    Finset.prod_singleton]
  have hsq : uH ^ 2 = 1 :=
    (sq_eq_one_iff_units_zmod_two_pow k hk uH).mpr (Or.inr (Or.inr (Or.inl rfl)))
  apply Units.ext
  simp only [Units.val_mul, Units.val_neg, Units.val_one]
  rw [show (1 : ZMod (2 ^ k)) * (-1 * ((uH : ZMod (2 ^ k)) * -(uH : ZMod (2 ^ k)))) =
      (uH : ZMod (2 ^ k)) ^ 2 by ring]
  rw [← Units.val_pow_eq_pow_val, hsq]
  rfl

/-- Generalized Wilson theorem for powers of two, `k ≤ 2`: the product of all units
modulo `2 ^ k` is `-1` (which is `1` in `ZMod 2`). -/
theorem prod_univ_units_zmod_two_pow_eq_neg_one (k : ℕ) (hk1 : 1 ≤ k) (hk2 : k ≤ 2) :
    ∏ x : (ZMod (2 ^ k))ˣ, x = -1 := by
  interval_cases k <;> decide

theorem prod_univ_units_zmod_two_eq_neg_one :
    ∏ x : (ZMod 2)ˣ, x = -1 := by decide

theorem prod_univ_units_zmod_four_eq_neg_one :
    ∏ x : (ZMod 4)ˣ, x = -1 := by decide

/-- Generalized Wilson theorem for powers of two: the product of all units modulo
`2 ^ k` (`k ≥ 1`) is `-1` for `k ≤ 2` and `1` for `k ≥ 3`. -/
theorem prod_univ_units_zmod_two_pow (k : ℕ) (hk : 1 ≤ k) :
    ∏ x : (ZMod (2 ^ k))ˣ, x = if k ≤ 2 then -1 else 1 := by
  split_ifs with h
  · exact prod_univ_units_zmod_two_pow_eq_neg_one k hk h
  · exact prod_univ_units_zmod_two_pow_eq_one k (by omega)

/-- For `k ≥ 3`, exactly `4` units of `ZMod (2 ^ k)` square to `1`. -/
theorem card_sq_eq_one_units_zmod_two_pow (k : ℕ) (hk : 3 ≤ k) :
    Nat.card {u : (ZMod (2 ^ k))ˣ // u ^ 2 = 1} = 4 := by
  classical
  set uH : (ZMod (2 ^ k))ˣ := unitOneAddHalf k hk with huHdef
  have h1neg : (1 : (ZMod (2 ^ k))ˣ) ≠ -1 := one_ne_neg_one_units_two_pow k hk
  have hu1 : uH ≠ 1 := by rw [huHdef]; exact unitOneAddHalf_ne_one k hk
  have hun1 : uH ≠ -1 := by rw [huHdef]; exact unitOneAddHalf_ne_neg_one k hk
  have hunegh : uH ≠ -uH := by rw [huHdef]; exact unitOneAddHalf_ne_neg_self k hk
  have hnegU1 : (-uH) ≠ 1 := by
    intro hEq
    apply hun1
    have := congrArg Neg.neg hEq
    simpa using this
  have hnegUneg1 : (-uH) ≠ -1 := by
    intro hEq
    exact hu1 (neg_inj.mp hEq)
  have hset : Finset.univ.filter (fun u : (ZMod (2 ^ k))ˣ => u ^ 2 = 1) =
      {1, -1, uH, -uH} := by
    ext u
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert,
      Finset.mem_singleton]
    exact sq_eq_one_iff_units_zmod_two_pow k hk u
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype, hset]
  have hnot1 : (1 : (ZMod (2 ^ k))ˣ) ∉ ({-1, uH, -uH} : Finset (ZMod (2 ^ k))ˣ) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨h1neg, fun h => hu1 h.symm, fun h => hnegU1 h.symm⟩
  have hnot2 : (-1 : (ZMod (2 ^ k))ˣ) ∉ ({uH, -uH} : Finset (ZMod (2 ^ k))ˣ) := by
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
    exact ⟨hun1.symm, hnegUneg1.symm⟩
  have hnot3 : uH ∉ ({-uH} : Finset (ZMod (2 ^ k))ˣ) := by
    simpa using hunegh
  rw [Finset.card_insert_of_notMem hnot1, Finset.card_insert_of_notMem hnot2,
    Finset.card_insert_of_notMem hnot3, Finset.card_singleton]

/-- The same product taken in the ring `ZMod (2 ^ k)` itself, for `k ≥ 3`. -/
theorem prod_univ_units_coe_zmod_two_pow_eq_one (k : ℕ) (hk : 3 ≤ k) :
    ∏ x : (ZMod (2 ^ k))ˣ, (x : ZMod (2 ^ k)) = 1 := by
  rw [← Units.coe_prod, prod_univ_units_zmod_two_pow_eq_one k hk]
  rfl

/-- The same product taken in the ring `ZMod (2 ^ k)` itself, for `1 ≤ k ≤ 2`. -/
theorem prod_univ_units_coe_zmod_two_pow_eq_neg_one (k : ℕ) (hk1 : 1 ≤ k) (hk2 : k ≤ 2) :
    ∏ x : (ZMod (2 ^ k))ˣ, (x : ZMod (2 ^ k)) = -1 := by
  rw [← Units.coe_prod, prod_univ_units_zmod_two_pow_eq_neg_one k hk1 hk2]
  rfl

end F2Toy

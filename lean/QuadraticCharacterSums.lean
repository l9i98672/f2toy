import Mathlib.NumberTheory.LegendreSymbol.Basic
import Mathlib.Tactic

/-!
# Quadratic character sums and square-root counts over finite fields

Let `F` be a finite field whose characteristic is not `2`, and write
`χ = quadraticChar F` and `q = Fintype.card F`.

Mathlib already provides the two basic identities
`quadraticChar_card_sqrts` (`#{x : F | x ^ 2 = a}.toFinset = χ a + 1`) and
`quadraticChar_sum_zero` (`∑ a : F, χ a = 0`), as well as the prime-field
specialization `legendreSym.card_sqrts`.  This file turns those identities into
explicit counting and character-sum corollaries that are not stated directly in
Mathlib:

* `card_sqrts_zero`, `card_sqrts_of_isSquare`, `card_sqrts_of_not_isSquare` and
  the `iff` versions package `quadraticChar_card_sqrts` into the natural-number
  trichotomy: one root for `a = 0`, two for a nonzero square, none for a
  nonsquare.
* `sum_card_sqrts` counts all pairs `(a, x)` with `x ^ 2 = a` by fibres;
  `card_nonzero_squares`, `card_nonzero_nonsquares` and `card_squares` deduce
  the number of squares and nonsquares in an arbitrary finite field of odd
  cardinality from it.
* `quadraticChar_sq_sum` (`∑ χ a ^ 2 = q - 1`) and `sum_card_sqrts_sq`
  (`∑ a, (#roots of a) ^ 2 = 2 q - 1`) are the squared orthogonality relation
  and the second moment of the square-root count.  The first of these holds
  in every characteristic.
* `quadraticChar_sum_mul_shift` (`∑ x, χ x * χ (x + t) = -1` for `t ≠ 0`) and
  `quadraticChar_jacobi_sum` (`∑ x, χ x * χ (1 - x) = -χ(-1)`) are elementary
  Jacobi-sum identities obtained by bijective substitution.
* The last section specializes everything to `ZMod p` for an odd prime `p`:
  sums over `Finset.range p` of `legendreSym p`, the squared sum (valid for
  every prime `p`), the root-count trichotomy in `ℕ`, the square/nonsquare
  counts, and the shifted and Jacobi Legendre-symbol sums.

The file contains no placeholders, no computational decision shortcuts, and
no new axioms.
-/

namespace F2Toy

open Finset

/-! ### Square-root counts in an odd finite field -/

section FiniteField

variable {F : Type*} [Field F] [Fintype F] [DecidableEq F]

/-- The finset of square roots of `a` in `F`. -/
def sqrts (a : F) : Finset F := Finset.univ.filter fun x => x ^ 2 = a

@[simp]
theorem mem_sqrts {a x : F} : x ∈ sqrts a ↔ x ^ 2 = a := by
  simp [sqrts]

/-- Mathlib's `quadraticChar_card_sqrts`, restated for `F2Toy.sqrts`. -/
theorem card_sqrts_eq (hF : ringChar F ≠ 2) (a : F) :
    ((sqrts a).card : ℤ) = quadraticChar F a + 1 := by
  simpa [sqrts] using quadraticChar_card_sqrts (F := F) hF a

/-- In odd characteristic, `0` has exactly one square root. -/
theorem card_sqrts_zero (hF : ringChar F ≠ 2) :
    (sqrts (0 : F)).card = 1 := by
  have h := card_sqrts_eq hF 0
  rw [quadraticChar_zero, zero_add] at h
  exact_mod_cast h

/-- In odd characteristic, a nonzero square has exactly two square roots. -/
theorem card_sqrts_of_isSquare (hF : ringChar F ≠ 2) {a : F} (ha : a ≠ 0)
    (hs : IsSquare a) : (sqrts a).card = 2 := by
  have h := card_sqrts_eq hF a
  rw [(quadraticChar_one_iff_isSquare ha).mpr hs] at h
  norm_num at h
  exact_mod_cast h

/-- In odd characteristic, a nonsquare has no square root. -/
theorem card_sqrts_of_not_isSquare (hF : ringChar F ≠ 2) {a : F}
    (hs : ¬ IsSquare a) : (sqrts a).card = 0 := by
  have h := card_sqrts_eq hF a
  rw [quadraticChar_neg_one_iff_not_isSquare.mpr hs] at h
  have h' : ((sqrts a).card : ℤ) = 0 := by omega
  exact_mod_cast h'

/-- Natural-number trichotomy for the number of square roots. -/
theorem card_sqrts_trichotomy (hF : ringChar F ≠ 2) (a : F) :
    (a = 0 ∧ (sqrts a).card = 1) ∨
      (a ≠ 0 ∧ IsSquare a ∧ (sqrts a).card = 2) ∨
      (¬ IsSquare a ∧ (sqrts a).card = 0) := by
  by_cases h0 : a = 0
  · subst h0
    exact Or.inl ⟨rfl, card_sqrts_zero hF⟩
  · by_cases hs : IsSquare a
    · exact Or.inr (Or.inl ⟨h0, hs, card_sqrts_of_isSquare hF h0 hs⟩)
    · exact Or.inr (Or.inr ⟨hs, card_sqrts_of_not_isSquare hF hs⟩)

theorem card_sqrts_eq_one_iff (hF : ringChar F ≠ 2) (a : F) :
    (sqrts a).card = 1 ↔ a = 0 := by
  constructor
  · intro h
    have h' := card_sqrts_eq hF a
    rw [h] at h'
    have hχ : quadraticChar F a = 0 := by omega
    exact quadraticChar_eq_zero_iff.mp hχ
  · rintro rfl
    exact card_sqrts_zero hF

theorem card_sqrts_eq_two_iff (hF : ringChar F ≠ 2) (a : F) :
    (sqrts a).card = 2 ↔ a ≠ 0 ∧ IsSquare a := by
  constructor
  · intro h
    have h' := card_sqrts_eq hF a
    rw [h] at h'
    have hχ : quadraticChar F a = 1 := by omega
    have ha : a ≠ 0 := by
      intro h0
      rw [h0, quadraticChar_zero] at hχ
      norm_num at hχ
    exact ⟨ha, (quadraticChar_one_iff_isSquare ha).mp hχ⟩
  · rintro ⟨ha, hs⟩
    exact card_sqrts_of_isSquare hF ha hs

theorem card_sqrts_eq_zero_iff (hF : ringChar F ≠ 2) (a : F) :
    (sqrts a).card = 0 ↔ ¬ IsSquare a := by
  constructor
  · intro h
    have h' := card_sqrts_eq hF a
    rw [h] at h'
    have hχ : quadraticChar F a = -1 := by omega
    exact quadraticChar_neg_one_iff_not_isSquare.mp hχ
  · intro hs
    exact card_sqrts_of_not_isSquare hF hs

/-! ### Counting squares and nonsquares by fibre counting -/

/-- The total number of square roots over all right-hand sides is the number of
elements of `F`. -/
theorem sum_card_sqrts :
    ∑ a : F, (sqrts a).card = Fintype.card F := by
  calc
    ∑ a : F, (sqrts a).card
        = ∑ a : F, ∑ x : F, if x ^ 2 = a then (1 : ℕ) else 0 := by
          refine Finset.sum_congr rfl fun a _ => ?_
          exact Finset.card_filter (fun x : F => x ^ 2 = a) Finset.univ
    _ = ∑ x : F, ∑ a : F, if x ^ 2 = a then (1 : ℕ) else 0 := Finset.sum_comm
    _ = ∑ _x : F, (1 : ℕ) := by
          refine Finset.sum_congr rfl fun x _ => ?_
          simp
    _ = Fintype.card F := by simp

/-- Pointwise form of the root-count trichotomy used for fibre counting. -/
theorem card_sqrts_eq_one_add_indicator (hF : ringChar F ≠ 2) (a : F) :
    (sqrts a).card =
      (if a = 0 then 1 else 0) + 2 * (if a ≠ 0 ∧ IsSquare a then 1 else 0) := by
  by_cases h0 : a = 0
  · simp [h0, card_sqrts_zero hF]
  · by_cases hs : IsSquare a
    · simp [h0, hs, card_sqrts_of_isSquare hF h0 hs]
    · rw [card_sqrts_of_not_isSquare hF hs]
      simp [h0, hs]

theorem sum_card_sqrts_eq_indicator (hF : ringChar F ≠ 2) :
    ∑ a : F, (sqrts a).card =
      (1 : ℕ) + 2 * (Finset.univ.filter fun a : F => a ≠ 0 ∧ IsSquare a).card := by
  rw [Finset.sum_congr rfl fun a _ => card_sqrts_eq_one_add_indicator hF a,
    Finset.sum_add_distrib]
  congr 1
  · rw [Finset.sum_ite_eq']
    simp
  · rw [← Finset.mul_sum]
    congr 1
    exact (Finset.card_filter (fun a : F => a ≠ 0 ∧ IsSquare a) Finset.univ).symm

/-- In a finite field of odd cardinality, exactly `(q - 1) / 2` nonzero elements
are squares. -/
theorem card_nonzero_squares (hF : ringChar F ≠ 2) :
    (Finset.univ.filter fun a : F => a ≠ 0 ∧ IsSquare a).card =
      (Fintype.card F - 1) / 2 := by
  have h1 := sum_card_sqrts (F := F)
  have h2 := sum_card_sqrts_eq_indicator hF
  rw [h1] at h2
  have hmod := FiniteField.odd_card_of_char_ne_two hF
  omega

/-- In a finite field of odd cardinality, exactly `(q - 1) / 2` elements are
nonsquares. -/
theorem card_nonzero_nonsquares (hF : ringChar F ≠ 2) :
    (Finset.univ.filter fun a : F => ¬ IsSquare a).card =
      (Fintype.card F - 1) / 2 := by
  have hN := card_nonzero_squares hF
  have hpart := Finset.card_filter_add_card_filter_not
    (s := (Finset.univ : Finset F)) (p := fun a : F => IsSquare a)
  have hsq : (Finset.univ.filter fun a : F => IsSquare a).card =
      1 + (Finset.univ.filter fun a : F => a ≠ 0 ∧ IsSquare a).card := by
    have hset : (Finset.univ.filter fun a : F => IsSquare a) =
        insert (0 : F) (Finset.univ.filter fun a : F => a ≠ 0 ∧ IsSquare a) := by
      ext a
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert]
      constructor
      · intro hs
        by_cases h0 : a = 0
        · exact Or.inl h0
        · exact Or.inr ⟨h0, hs⟩
      · rintro (rfl | ⟨_, hs⟩)
        · exact IsSquare.zero
        · exact hs
    have hnot : (0 : F) ∉ Finset.univ.filter (fun a : F => a ≠ 0 ∧ IsSquare a) := by
      simp
    rw [hset, Finset.card_insert_of_notMem hnot]
    omega
  rw [Finset.card_univ] at hpart
  have hmod := FiniteField.odd_card_of_char_ne_two hF
  omega

/-- In a finite field of odd cardinality, exactly `(q + 1) / 2` elements are
squares, counting `0 = 0 ^ 2`. -/
theorem card_squares (hF : ringChar F ≠ 2) :
    (Finset.univ.filter fun a : F => IsSquare a).card =
      (Fintype.card F + 1) / 2 := by
  have hset : (Finset.univ.filter fun a : F => IsSquare a) =
      insert (0 : F) (Finset.univ.filter fun a : F => a ≠ 0 ∧ IsSquare a) := by
    ext a
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert]
    constructor
    · intro hs
      by_cases h0 : a = 0
      · exact Or.inl h0
      · exact Or.inr ⟨h0, hs⟩
    · rintro (rfl | ⟨_, hs⟩)
      · exact IsSquare.zero
      · exact hs
  have hnot : (0 : F) ∉ Finset.univ.filter (fun a : F => a ≠ 0 ∧ IsSquare a) := by
    simp
  have hN := card_nonzero_squares hF
  rw [hset, Finset.card_insert_of_notMem hnot, hN]
  have hmod := FiniteField.odd_card_of_char_ne_two hF
  omega

/-! ### Orthogonality and moments of the quadratic character -/

/-- The squared quadratic character sums to the number of nonzero elements. -/
theorem quadraticChar_sq_sum :
    ∑ a : F, quadraticChar F a ^ 2 = (Fintype.card F : ℤ) - 1 := by
  have hpt : ∀ a : F, quadraticChar F a ^ 2 = if a = 0 then (0 : ℤ) else 1 := by
    intro a
    split_ifs with h0
    · rw [h0, quadraticChar_zero]
      norm_num
    · exact quadraticChar_sq_one h0
  have hcard : (Finset.univ.filter fun a : F => a ≠ 0).card = Fintype.card F - 1 := by
    have h := Finset.card_filter_add_card_filter_not
      (s := (Finset.univ : Finset F)) (p := fun a : F => a = 0)
    simp only [Finset.card_univ] at h
    have hone : (Finset.univ.filter fun a : F => a = 0).card = 1 := by
      have hset : (Finset.univ.filter fun a : F => a = 0) = {(0 : F)} := by
        ext a
        simp
      rw [hset, Finset.card_singleton]
    have hpos : 0 < Fintype.card F := Fintype.card_pos
    have hne : (Finset.univ.filter fun a : F => ¬ a = 0).card =
        (Finset.univ.filter fun a : F => a ≠ 0).card := rfl
    rw [hne] at h
    omega
  calc
    ∑ a : F, quadraticChar F a ^ 2
        = ∑ a : F, (if a = 0 then (0 : ℤ) else 1) :=
          Finset.sum_congr rfl fun a _ => hpt a
    _ = ((Finset.univ.filter fun a : F => a ≠ 0).card : ℤ) := by
          rw [Finset.card_filter (fun a : F => a ≠ 0)]
          push_cast
          refine Finset.sum_congr rfl fun a _ => ?_
          by_cases h0 : a = 0 <;> simp [h0]
    _ = (Fintype.card F : ℤ) - 1 := by
          have hcast : ((Fintype.card F - 1 : ℕ) : ℤ) = (Fintype.card F : ℤ) - 1 := by
            have hpos : 0 < Fintype.card F := Fintype.card_pos
            omega
          rw [hcard, hcast]

/-- The second moment of the square-root count is `2 q - 1`. -/
theorem sum_card_sqrts_sq (hF : ringChar F ≠ 2) :
    ∑ a : F, ((sqrts a).card : ℤ) ^ 2 = 2 * (Fintype.card F : ℤ) - 1 := by
  calc
    ∑ a : F, ((sqrts a).card : ℤ) ^ 2
        = ∑ a : F, (quadraticChar F a ^ 2 + 2 * quadraticChar F a + 1) := by
          refine Finset.sum_congr rfl fun a _ => ?_
          rw [card_sqrts_eq hF a]
          ring
    _ = (∑ a : F, quadraticChar F a ^ 2) + 2 * (∑ a : F, quadraticChar F a) +
          (Fintype.card F : ℤ) := by
          rw [Finset.sum_add_distrib, Finset.sum_add_distrib, Finset.mul_sum,
            Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
          ring
    _ = 2 * (Fintype.card F : ℤ) - 1 := by
          rw [quadraticChar_sq_sum, quadraticChar_sum_zero hF]
          ring

/-- Natural-number form of the second moment. -/
theorem sum_card_sqrts_sq_nat (hF : ringChar F ≠ 2) :
    ∑ a : F, (sqrts a).card ^ 2 = 2 * Fintype.card F - 1 := by
  apply Nat.cast_injective (R := ℤ)
  have hpos : 0 < Fintype.card F := Fintype.card_pos
  rw [Nat.cast_sum, Nat.cast_sub (by omega : 1 ≤ 2 * Fintype.card F)]
  push_cast
  exact sum_card_sqrts_sq hF

/-! ### Shifted sums and the Jacobi sum -/

/-- For `t ≠ 0`, the shifted product `χ x * χ (x + t)` has sum `-1`. -/
theorem quadraticChar_sum_mul_shift (hF : ringChar F ≠ 2) {t : F} (ht : t ≠ 0) :
    ∑ x : F, quadraticChar F x * quadraticChar F (x + t) = -1 := by
  have hpt : ∀ x : F, quadraticChar F x * quadraticChar F (x + t) =
      quadraticChar F (x / (x + t)) := by
    intro x
    by_cases h : x + t = 0
    · rw [h, div_zero, quadraticChar_zero, mul_zero]
    · have hx : x = (x / (x + t)) * (x + t) := (div_mul_cancel₀ x h).symm
      have hx' : quadraticChar F x =
          quadraticChar F (x / (x + t)) * quadraticChar F (x + t) := by
        conv_lhs => rw [hx]
        rw [map_mul]
      rw [hx', mul_assoc, ← pow_two, quadraticChar_sq_one h, mul_one]
  simp_rw [hpt]
  rw [← Finset.add_sum_erase (s := (Finset.univ : Finset F))
    (f := fun x : F => quadraticChar F (x / (x + t))) (a := -t) (Finset.mem_univ _)]
  have hzero : quadraticChar F ((-t) / ((-t) + t)) = 0 := by
    rw [neg_add_cancel, div_zero, quadraticChar_zero]
  rw [hzero, zero_add]
  have hbij : ∑ x ∈ Finset.univ.erase (-t), quadraticChar F (x / (x + t)) =
      ∑ y ∈ Finset.univ.erase (1 : F), quadraticChar F y := by
    refine Finset.sum_nbij' (fun x : F => x / (x + t))
      (fun y : F => t * y / (1 - y)) ?_ ?_ ?_ ?_ ?_
    · intro x hx
      simp only [Finset.mem_erase, Finset.mem_univ, and_true] at hx ⊢
      intro h1
      have hxt : x + t ≠ 0 := by
        intro h0
        apply hx
        linear_combination h0
      have hxeq : x = x + t := (div_eq_one_iff_eq hxt).mp h1
      exact ht (by linear_combination -hxeq)
    · intro y hy
      simp only [Finset.mem_erase, Finset.mem_univ, and_true] at hy ⊢
      intro h
      have h1y : 1 - y ≠ 0 := by
        intro h0
        apply hy
        linear_combination -h0
      field_simp [h1y] at h
      have h10 : (1 : F) = 0 := by linear_combination h
      exact one_ne_zero h10
    · intro x hx
      simp only [Finset.mem_erase, Finset.mem_univ, and_true] at hx
      have hxt : x + t ≠ 0 := by
        intro h0
        apply hx
        linear_combination h0
      have h1y : 1 - x / (x + t) ≠ 0 := by
        intro h0
        have hxeq : x = x + t := (div_eq_one_iff_eq hxt).mp (by linear_combination -h0)
        exact ht (by linear_combination -hxeq)
      field_simp [hxt, h1y, ht]
      ring
    · intro y hy
      simp only [Finset.mem_erase, Finset.mem_univ, and_true] at hy
      have h1y : 1 - y ≠ 0 := by
        intro h0
        apply hy
        linear_combination -h0
      field_simp [h1y, ht]
      ring
    · intro x _
      rfl
  rw [hbij]
  have hsum := Finset.add_sum_erase (s := (Finset.univ : Finset F))
    (f := fun y : F => quadraticChar F y) (a := (1 : F)) (Finset.mem_univ 1)
  rw [map_one, quadraticChar_sum_zero hF] at hsum
  omega

/-- The Jacobi sum of the quadratic character: `∑ x, χ x * χ (1 - x) = -χ(-1)`. -/
theorem quadraticChar_jacobi_sum (hF : ringChar F ≠ 2) :
    ∑ x : F, quadraticChar F x * quadraticChar F (1 - x) =
      -quadraticChar F (-1) := by
  calc
    ∑ x : F, quadraticChar F x * quadraticChar F (1 - x)
        = ∑ y : F, quadraticChar F (-y) * quadraticChar F (1 + y) := by
          rw [← Equiv.sum_comp (Equiv.neg F)
            (fun x : F => quadraticChar F x * quadraticChar F (1 - x))]
          refine Finset.sum_congr rfl fun y _ => ?_
          change quadraticChar F (-y) * quadraticChar F (1 - -y) =
            quadraticChar F (-y) * quadraticChar F (1 + y)
          rw [sub_neg_eq_add]
    _ = quadraticChar F (-1) * ∑ y : F, quadraticChar F y * quadraticChar F (y + 1) := by
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun y _ => ?_
          have hneg : quadraticChar F (-y) = quadraticChar F (-1) * quadraticChar F y := by
            rw [show -y = (-1 : F) * y by ring, map_mul]
          rw [hneg, show (1 : F) + y = y + 1 by ring]
          ring
    _ = -quadraticChar F (-1) := by
          rw [quadraticChar_sum_mul_shift hF one_ne_zero]
          ring

end FiniteField

/-! ### Specialization to `ZMod p` for an odd prime `p` -/

section ZModPrime

theorem ringChar_zmod_ne_two (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    ringChar (ZMod p) ≠ 2 := by
  rw [ZMod.ringChar_zmod_n p]
  exact hp

/-- Transport a sum over `ZMod p` to a sum over `Finset.range p`. -/
theorem sum_range_zmod (p : ℕ) [NeZero p] (f : ZMod p → ℤ) :
    ∑ a ∈ Finset.range p, f (a : ZMod p) = ∑ x : ZMod p, f x := by
  symm
  refine Finset.sum_nbij' (fun x : ZMod p => x.val) (fun a : ℕ => (a : ZMod p)) ?_ ?_ ?_ ?_ ?_
  · intro x _
    rw [Finset.mem_range]
    exact x.val_lt
  · intro a _
    exact Finset.mem_univ _
  · intro x _
    exact ZMod.natCast_zmod_val x
  · intro a ha
    simp only [Finset.mem_range] at ha
    exact ZMod.val_natCast_of_lt ha
  · intro x _
    rw [ZMod.natCast_zmod_val x]

/-- `∑ x : ZMod p, χ x = 0` for an odd prime `p`. -/
theorem quadraticChar_zmod_sum_zero (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    ∑ x : ZMod p, quadraticChar (ZMod p) x = 0 :=
  quadraticChar_sum_zero (ringChar_zmod_ne_two p hp)

/-- `∑ a ∈ range p, legendreSym p a = 0` for an odd prime `p`. -/
theorem legendreSym_sum_range_zero (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    ∑ a ∈ Finset.range p, legendreSym p (a : ℤ) = 0 := by
  have : NeZero p := ⟨(Fact.out : p.Prime).ne_zero⟩
  have h : (∑ a ∈ Finset.range p, legendreSym p (a : ℤ)) =
      ∑ a ∈ Finset.range p, quadraticChar (ZMod p) (a : ZMod p) := by
    refine Finset.sum_congr rfl fun a _ => ?_
    simp [legendreSym]
  rw [h, sum_range_zmod]
  exact quadraticChar_zmod_sum_zero p hp

/-- `∑ a ∈ range p, (legendreSym p a) ^ 2 = p - 1` for a prime `p`. -/
theorem legendreSym_sq_sum_range (p : ℕ) [Fact p.Prime] :
    ∑ a ∈ Finset.range p, (legendreSym p (a : ℤ)) ^ 2 = (p : ℤ) - 1 := by
  have : NeZero p := ⟨(Fact.out : p.Prime).ne_zero⟩
  have h : (∑ a ∈ Finset.range p, (legendreSym p (a : ℤ)) ^ 2) =
      ∑ a ∈ Finset.range p, (quadraticChar (ZMod p) (a : ZMod p)) ^ 2 := by
    refine Finset.sum_congr rfl fun a _ => ?_
    simp [legendreSym]
  rw [h, sum_range_zmod p (fun x : ZMod p => quadraticChar (ZMod p) x ^ 2),
    quadraticChar_sq_sum (F := ZMod p), ZMod.card]

/-- The Legendre-symbol form of Mathlib's `quadraticChar_card_sqrts` in `ZMod p`. -/
theorem card_sqrts_zmod_eq (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) (a : ℤ) :
    ((sqrts (a : ZMod p)).card : ℤ) = legendreSym p a + 1 := by
  simpa [legendreSym] using
    card_sqrts_eq (F := ZMod p) (ringChar_zmod_ne_two p hp) (a : ZMod p)

theorem card_sqrts_zmod_eq_one_iff (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) (a : ℤ) :
    (sqrts (a : ZMod p)).card = 1 ↔ (a : ZMod p) = 0 :=
  card_sqrts_eq_one_iff (F := ZMod p) (ringChar_zmod_ne_two p hp) (a : ZMod p)

theorem card_sqrts_zmod_eq_two_iff (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) (a : ℤ) :
    (sqrts (a : ZMod p)).card = 2 ↔
      (a : ZMod p) ≠ 0 ∧ IsSquare (a : ZMod p) :=
  card_sqrts_eq_two_iff (F := ZMod p) (ringChar_zmod_ne_two p hp) (a : ZMod p)

theorem card_sqrts_zmod_eq_zero_iff (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) (a : ℤ) :
    (sqrts (a : ZMod p)).card = 0 ↔ ¬ IsSquare (a : ZMod p) :=
  card_sqrts_eq_zero_iff (F := ZMod p) (ringChar_zmod_ne_two p hp) (a : ZMod p)

theorem card_sqrts_zmod_of_dvd (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) {a : ℤ}
    (ha : (a : ZMod p) = 0) : (sqrts (a : ZMod p)).card = 1 :=
  (card_sqrts_zmod_eq_one_iff p hp a).mpr ha

theorem card_sqrts_zmod_of_isSquare (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) {a : ℤ}
    (ha : (a : ZMod p) ≠ 0) (hs : IsSquare (a : ZMod p)) :
    (sqrts (a : ZMod p)).card = 2 :=
  (card_sqrts_zmod_eq_two_iff p hp a).mpr ⟨ha, hs⟩

theorem card_sqrts_zmod_of_not_isSquare (p : ℕ) [Fact p.Prime] (hp : p ≠ 2)
    {a : ℤ} (hs : ¬ IsSquare (a : ZMod p)) : (sqrts (a : ZMod p)).card = 0 :=
  (card_sqrts_zmod_eq_zero_iff p hp a).mpr hs

/-- The number of nonzero squares in `ZMod p` is `(p - 1) / 2`. -/
theorem card_nonzero_squares_zmod (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    (Finset.univ.filter fun a : ZMod p => a ≠ 0 ∧ IsSquare a).card = (p - 1) / 2 := by
  rw [card_nonzero_squares (ringChar_zmod_ne_two p hp), ZMod.card]

/-- The number of nonsquares in `ZMod p` is `(p - 1) / 2`. -/
theorem card_nonzero_nonsquares_zmod (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    (Finset.univ.filter fun a : ZMod p => ¬ IsSquare a).card = (p - 1) / 2 := by
  rw [card_nonzero_nonsquares (ringChar_zmod_ne_two p hp), ZMod.card]

/-- The number of squares in `ZMod p`, including zero, is `(p + 1) / 2`. -/
theorem card_squares_filter_zmod (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    (Finset.univ.filter fun a : ZMod p => IsSquare a).card = (p + 1) / 2 := by
  rw [card_squares (ringChar_zmod_ne_two p hp), ZMod.card]

/-- The shifted Legendre-symbol sum `∑ a ∈ range p, χ(a(a + 1)) = -1`. -/
theorem legendreSym_mul_shift_sum_range (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    ∑ a ∈ Finset.range p, legendreSym p ((a : ℤ) * ((a : ℤ) + 1)) = -1 := by
  have : NeZero p := ⟨(Fact.out : p.Prime).ne_zero⟩
  have h : (∑ a ∈ Finset.range p, legendreSym p ((a : ℤ) * ((a : ℤ) + 1))) =
      ∑ a ∈ Finset.range p, quadraticChar (ZMod p) (a : ZMod p) *
        quadraticChar (ZMod p) ((a : ZMod p) + 1) := by
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [legendreSym, Int.cast_mul, Int.cast_add, Int.cast_natCast, Int.cast_one, map_mul]
  rw [h, sum_range_zmod p (fun x : ZMod p =>
    quadraticChar (ZMod p) x * quadraticChar (ZMod p) (x + 1))]
  exact quadraticChar_sum_mul_shift (ringChar_zmod_ne_two p hp) one_ne_zero

/-- The Jacobi-sum identity in Legendre-symbol form. -/
theorem legendreSym_jacobi_sum_range (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    ∑ a ∈ Finset.range p, legendreSym p ((a : ℤ) * (1 - (a : ℤ))) =
      -legendreSym p (-1) := by
  have : NeZero p := ⟨(Fact.out : p.Prime).ne_zero⟩
  have h : (∑ a ∈ Finset.range p, legendreSym p ((a : ℤ) * (1 - (a : ℤ)))) =
      ∑ a ∈ Finset.range p, quadraticChar (ZMod p) (a : ZMod p) *
        quadraticChar (ZMod p) (1 - (a : ZMod p)) := by
    refine Finset.sum_congr rfl fun a _ => ?_
    rw [legendreSym, Int.cast_mul, Int.cast_sub, Int.cast_natCast, Int.cast_one, map_mul]
  rw [h, sum_range_zmod p (fun x : ZMod p =>
    quadraticChar (ZMod p) x * quadraticChar (ZMod p) (1 - x))]
  simpa [legendreSym] using quadraticChar_jacobi_sum (ringChar_zmod_ne_two p hp)

end ZModPrime

end F2Toy

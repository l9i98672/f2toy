import Mathlib.FieldTheory.Finite.GaloisField
import Mathlib.GroupTheory.SpecificGroups.Cyclic

/-!
# Frobenius on `F_{2^d}`: order and fixed points

This file formalizes CONJECTURES.md §19 for the Mathlib model
`GaloisField 2 d` of the finite field with `2 ^ d` elements:

* `frobenius_order`: the Frobenius `x ↦ x ^ 2` has order exactly `d`;
* `frobenius_fixed_card`: for every `k`, the fixed points of `x ↦ x ^ (2 ^ k)`
  number `2 ^ gcd d k`.

No new axioms are introduced.
-/

namespace F2Toy

open FiniteField

/-- The Frobenius automorphism `x ↦ x^2` on `GaloisField 2 d` has order `d`. -/
theorem frobenius_order (d : ℕ) [NeZero d] :
    orderOf (frobeniusAlgHom (ZMod 2) (GaloisField 2 d)) = d := by
  rw [FiniteField.orderOf_frobeniusAlgHom]
  exact GaloisField.finrank 2 (NeZero.ne d)

theorem frobenius_iterate_apply (d k : ℕ) (x : GaloisField 2 d) :
    (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x ^ (2 ^ k) := by
  induction k generalizing x with
  | zero => simp
  | succ k ih =>
      rw [Function.iterate_succ_apply', ih, FiniteField.coe_frobeniusAlgHom, ZMod.card]
      change (x ^ 2 ^ k) ^ 2 = x ^ 2 ^ (k + 1)
      rw [← pow_mul]
      congr 1

/-- Fixed points of `x ↦ x ^ (2 ^ k)` in `F_{2^d}`: there are `2 ^ gcd d k` of them. -/
theorem frobenius_fixed_card (d k : ℕ) [NeZero d] :
    Nat.card {x : GaloisField 2 d //
      (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x} =
      2 ^ Nat.gcd d k := by
  classical
  have : Fintype (GaloisField 2 d) := Fintype.ofFinite _
  have : Fintype (GaloisField 2 d)ˣ := Fintype.ofFinite _
  set L := GaloisField 2 d
  set σ : L →ₐ[ZMod 2] L := frobeniusAlgHom (ZMod 2) L
  set n := 2 ^ k - 1
  have hpow : ∀ x : L, σ^[k] x = x ^ (2 ^ k) := frobenius_iterate_apply d k
  have hp : 1 ≤ 2 ^ k := Nat.one_le_two_pow
  -- bijection: fixed points are `0` together with the `n`-torsion of `Lˣ`.
  have hcard : Nat.card {x : L // σ^[k] x = x} =
      Nat.card (Option {u : Lˣ // u ^ n = 1}) := by
    refine Nat.card_congr ?_
    let toFun : {x : L // σ^[k] x = x} → Option {u : Lˣ // u ^ n = 1} := fun x =>
      if hx : (x : L) = 0 then none
      else some ⟨Units.mk0 (x : L) hx, by
        have hfix : (x : L) ^ (2 ^ k) = (x : L) := by
          simpa [hpow] using x.2
        have hmul : (x : L) ^ n * (x : L) = (x : L) := by
          rw [show n = 2 ^ k - 1 from rfl, ← pow_succ, Nat.sub_add_cancel hp]
          exact hfix
        have hL : (x : L) ^ n = 1 := mul_right_cancel₀ hx (by simpa using hmul)
        exact Units.ext (by simpa using hL)⟩
    let invFun : Option {u : Lˣ // u ^ n = 1} → {x : L // σ^[k] x = x} := fun o =>
      match o with
      | none => ⟨0, by
          rw [hpow]
          exact zero_pow (by positivity : (2 ^ k : ℕ) ≠ 0)⟩
      | some u => ⟨(u.1 : L), by
          have hu : ((u.1 : L)) ^ n = 1 := by
            have := congrArg (fun v : Lˣ => (v : L)) u.2
            simpa using this
          rw [hpow, show 2 ^ k = n + 1 by omega, pow_succ, hu, one_mul]⟩
    refine ⟨toFun, invFun, ?_, ?_⟩
    · intro x
      by_cases hx : (x : L) = 0
      · simp only [toFun, hx, ↓reduceDIte]
        exact Subtype.ext hx.symm
      · simp only [toFun, hx, ↓reduceDIte]
        exact Subtype.ext rfl
    · intro o
      cases o with
      | none =>
          simp only [invFun, toFun, ↓reduceDIte]
      | some u =>
          have hx : ((u.1 : L)) ≠ 0 := Units.ne_zero u.1
          simp only [invFun, toFun, hx, ↓reduceDIte]
          exact congrArg some (Subtype.ext (Units.ext rfl))
  rw [hcard]
  have hopt : Nat.card (Option {u : Lˣ // u ^ n = 1}) =
      Nat.card {u : Lˣ // u ^ n = 1} + 1 := by
    rw [Nat.card_eq_fintype_card, Fintype.card_option, Nat.card_eq_fintype_card]
  rw [hopt]
  have hker : Nat.card {u : Lˣ // u ^ n = 1} =
      Nat.card (powMonoidHom n : Lˣ →* Lˣ).ker := by
    refine Nat.card_congr (Equiv.subtypeEquivRight ?_)
    intro u
    rw [MonoidHom.mem_ker, powMonoidHom_apply]
  rw [hker, IsCyclic.card_powMonoidHom_ker, Nat.card_units, GaloisField.card 2 d (NeZero.ne d),
    Nat.pow_sub_one_gcd_pow_sub_one]
  have hg : 1 ≤ 2 ^ Nat.gcd d k := Nat.one_le_two_pow
  omega

/-- The fixed points of the Frobenius `x ↦ x^2` on `F_{2^d}` are exactly
`0` and `1` (the prime field `F_2`). -/
theorem frobenius_fixed_eq_zero_or_one (d : ℕ) [NeZero d]
    {x : GaloisField 2 d}
    (h : frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x) :
    x = 0 ∨ x = 1 := by
  have hx : x ^ 2 = x := by
    simpa [FiniteField.coe_frobeniusAlgHom, ZMod.card] using h
  have hfac : x * (x - 1) = 0 := by
    calc
      x * (x - 1) = x ^ 2 - x := by ring
      _ = 0 := by rw [hx, sub_self]
  rcases mul_eq_zero.mp hfac with h0 | h1
  · exact Or.inl h0
  · exact Or.inr (sub_eq_zero.mp h1)

end F2Toy

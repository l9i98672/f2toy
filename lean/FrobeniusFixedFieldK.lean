import Mathlib.FieldTheory.Finite.GaloisField
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Frobenius

/-!
# The fixed-point subfield of `Frobenius^k` on `GaloisField 2 d`

Let `L = GaloisField 2 d` and let `σ : L →ₐ[ZMod 2] L` be the Frobenius
`x ↦ x ^ 2`. For every `k : ℕ` this file defines the fixed points of the
`k`-fold iterate of `σ`,

`{x : L | σ^[k] x = x}`,

as a subfield `frobeniusFixedSubfieldK d k` of `L`, gives the
additive/multiplicative/inverse closure lemmas explicitly, and proves that its
cardinality is `2 ^ Nat.gcd d k` whenever `d ≠ 0` (the same hypothesis as in
`F2Toy.frobenius_fixed_card`). In particular `k = 1` recovers the prime
subfield `⊥` from `FrobeniusFixedField.lean`, and `k = 0` gives `⊤`.

The file imports Mathlib and `Frobenius.lean` (for the iteration formula and
the fixed-point count); `FrobeniusFixedField.lean` specializes this file to
`k = 1`. No new axioms are introduced.
-/

namespace F2Toy

open FiniteField

/-- `RingHom`-valued description of the `k`-fold iterate of the Frobenius
`x ↦ x ^ 2` on `GaloisField 2 d`. -/
noncomputable def frobeniusIterateHom (d : ℕ) :
    ℕ → (GaloisField 2 d →+* GaloisField 2 d)
  | 0 => RingHom.id _
  | k + 1 =>
      (frobeniusAlgHom (ZMod 2) (GaloisField 2 d)).toRingHom.comp
        (frobeniusIterateHom d k)

/-- The underlying function of `frobeniusIterateHom d k` is the `k`-fold
iterate of `frobeniusAlgHom`. -/
@[simp] theorem frobeniusIterateHom_apply (d k : ℕ) (x : GaloisField 2 d) :
    frobeniusIterateHom d k x =
      (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x := by
  induction k generalizing x with
  | zero => rfl
  | succ k ih =>
      rw [Function.iterate_succ_apply']
      exact congrArg (frobeniusAlgHom (ZMod 2) (GaloisField 2 d)) (ih x)

/-- The set of fixed points of the `k`-fold iterate of Frobenius
`x ↦ x ^ 2` on `GaloisField 2 d`, as a subfield. -/
noncomputable def frobeniusFixedSubfieldK (d k : ℕ) : Subfield (GaloisField 2 d) where
  carrier := {x | (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x}
  zero_mem' := by
    simp only [Set.mem_ofPred_eq, ← frobeniusIterateHom_apply]
    exact map_zero _
  one_mem' := by
    simp only [Set.mem_ofPred_eq, ← frobeniusIterateHom_apply]
    exact map_one _
  add_mem' := by
    intro x y hx hy
    simp only [Set.mem_ofPred_eq, ← frobeniusIterateHom_apply] at hx hy ⊢
    rw [map_add, hx, hy]
  neg_mem' := by
    intro x hx
    simp only [Set.mem_ofPred_eq, ← frobeniusIterateHom_apply] at hx ⊢
    rw [map_neg, hx]
  mul_mem' := by
    intro x y hx hy
    simp only [Set.mem_ofPred_eq, ← frobeniusIterateHom_apply] at hx hy ⊢
    rw [map_mul, hx, hy]
  inv_mem' := by
    intro x hx
    simp only [Set.mem_ofPred_eq, ← frobeniusIterateHom_apply] at hx ⊢
    rw [map_inv₀, hx]

@[simp]
theorem mem_frobeniusFixedSubfieldK_iff (d k : ℕ) (x : GaloisField 2 d) :
    x ∈ frobeniusFixedSubfieldK d k ↔
      (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x :=
  Iff.rfl

/-- The carrier of `frobeniusFixedSubfieldK d k` is exactly the set of fixed
points of `σ^[k]`. -/
theorem coe_frobeniusFixedSubfieldK (d k : ℕ) :
    (frobeniusFixedSubfieldK d k : Set (GaloisField 2 d)) =
      {x | (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x} :=
  rfl

theorem zero_mem_frobeniusFixedSubfieldK (d k : ℕ) :
    (0 : GaloisField 2 d) ∈ frobeniusFixedSubfieldK d k :=
  (frobeniusFixedSubfieldK d k).zero_mem

theorem one_mem_frobeniusFixedSubfieldK (d k : ℕ) :
    (1 : GaloisField 2 d) ∈ frobeniusFixedSubfieldK d k :=
  (frobeniusFixedSubfieldK d k).one_mem

theorem add_mem_frobeniusFixedSubfieldK {d k : ℕ} {x y : GaloisField 2 d}
    (hx : (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x)
    (hy : (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] y = y) :
    (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] (x + y) = x + y :=
  (frobeniusFixedSubfieldK d k).add_mem hx hy

theorem neg_mem_frobeniusFixedSubfieldK {d k : ℕ} {x : GaloisField 2 d}
    (hx : (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x) :
    (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] (-x) = -x :=
  (frobeniusFixedSubfieldK d k).neg_mem hx

theorem mul_mem_frobeniusFixedSubfieldK {d k : ℕ} {x y : GaloisField 2 d}
    (hx : (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x)
    (hy : (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] y = y) :
    (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] (x * y) = x * y :=
  (frobeniusFixedSubfieldK d k).mul_mem hx hy

theorem inv_mem_frobeniusFixedSubfieldK {d k : ℕ} {x : GaloisField 2 d}
    (hx : (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x) :
    (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x⁻¹ = x⁻¹ :=
  (frobeniusFixedSubfieldK d k).inv_mem hx

/-- For `k = 0`, `σ^[0]` is the identity, so the fixed subfield is `⊤`. -/
theorem frobeniusFixedSubfieldK_zero (d : ℕ) :
    frobeniusFixedSubfieldK d 0 = ⊤ := by
  ext x
  simp

/-- For `k = 1`, the fixed subfield is the prime subfield `⊥`, matching
`FrobeniusFixedField.frobeniusFixedSubfield_eq_bot`. -/
theorem frobeniusFixedSubfieldK_one_eq_bot (d : ℕ) :
    frobeniusFixedSubfieldK d 1 = ⊥ := by
  ext x
  rw [mem_frobeniusFixedSubfieldK_iff,
    Subfield.mem_bot_iff_pow_eq_self (F := GaloisField 2 d) (p := 2)]
  simp [ZMod.card, eq_comm]

/-- The `k`-fold iterate of Frobenius on `GaloisField 2 d` is the
`2 ^ k`-th power map. Alias for `frobenius_iterate_apply` from `Frobenius.lean`. -/
theorem frobeniusIterate_apply_pow (d k : ℕ) (x : GaloisField 2 d) :
    (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x ^ (2 ^ k) :=
  frobenius_iterate_apply d k x

/-- Fixed points of `σ^[k]` in `GaloisField 2 d`: there are `2 ^ gcd d k` of
them. Alias for `frobenius_fixed_card` from `Frobenius.lean`. -/
theorem frobeniusIterate_fixed_card (d k : ℕ) [NeZero d] :
    Nat.card {x : GaloisField 2 d //
      (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x} =
      2 ^ Nat.gcd d k :=
  frobenius_fixed_card d k

/-- The cardinality of the subfield agrees definitionally with the cardinality
of the subtype of fixed points of `σ^[k]` counted in
`F2Toy.frobenius_fixed_card`. -/
theorem frobeniusFixedSubfieldK_card_eq_fixedPoints (d k : ℕ) :
    Nat.card (frobeniusFixedSubfieldK d k) =
      Nat.card {x : GaloisField 2 d //
        (frobeniusAlgHom (ZMod 2) (GaloisField 2 d))^[k] x = x} :=
  rfl

/-- The fixed-point subfield of `σ^[k]` has `2 ^ gcd d k` elements. This is the
subfield form of `F2Toy.frobenius_fixed_card`. -/
theorem frobeniusFixedSubfieldK_card (d k : ℕ) [NeZero d] :
    Nat.card (frobeniusFixedSubfieldK d k) = 2 ^ Nat.gcd d k := by
  rw [frobeniusFixedSubfieldK_card_eq_fixedPoints]
  exact frobeniusIterate_fixed_card d k

end F2Toy

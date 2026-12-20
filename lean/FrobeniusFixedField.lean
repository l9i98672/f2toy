import Mathlib.FieldTheory.Finite.GaloisField

/-!
# The fixed-point subfield of Frobenius on `GaloisField 2 d`

Let `L = GaloisField 2 d` and let `σ : L →ₐ[ZMod 2] L` be the Frobenius
`x ↦ x ^ 2`.  This file proves that

`{x : L | σ x = x}`

is the carrier of a subfield `frobeniusFixedSubfield d` of `L`, gives the
additive/multiplicative/inverse closure lemmas explicitly, and identifies this
subfield with the prime subfield `⊥ : Subfield L`.  Consequently its cardinality
is `2`, matching the `k = 1` case of `F2Toy.frobenius_fixed_card`.

The file is self-contained and imports only Mathlib, so it can be checked from
the mathlib4 checkout without first building the rest of the Lean package.
No new axioms are introduced.
-/

namespace F2Toy

open FiniteField

/-- The set of fixed points of the Frobenius `x ↦ x ^ 2` on `GaloisField 2 d`,
as a subfield. -/
noncomputable def frobeniusFixedSubfield (d : ℕ) : Subfield (GaloisField 2 d) where
  carrier := {x | frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x}
  zero_mem' := by simp
  one_mem' := by simp
  add_mem' := by
    intro x y hx hy
    simp only [Set.mem_ofPred_eq] at hx hy ⊢
    rw [map_add, hx, hy]
  neg_mem' := by
    intro x hx
    simp only [Set.mem_ofPred_eq] at hx ⊢
    rw [map_neg, hx]
  mul_mem' := by
    intro x y hx hy
    simp only [Set.mem_ofPred_eq] at hx hy ⊢
    rw [map_mul, hx, hy]
  inv_mem' := by
    intro x hx
    simp only [Set.mem_ofPred_eq] at hx ⊢
    rw [map_inv₀, hx]

@[simp]
theorem mem_frobeniusFixedSubfield_iff (d : ℕ) (x : GaloisField 2 d) :
    x ∈ frobeniusFixedSubfield d ↔
      frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x :=
  Iff.rfl

/-- The carrier of `frobeniusFixedSubfield d` is exactly the set of fixed points
written in the statement of the task. -/
theorem coe_frobeniusFixedSubfield (d : ℕ) :
    (frobeniusFixedSubfield d : Set (GaloisField 2 d)) =
      {x | frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x} :=
  rfl

theorem zero_mem_frobeniusFixedSubfield (d : ℕ) :
    (0 : GaloisField 2 d) ∈ frobeniusFixedSubfield d :=
  (frobeniusFixedSubfield d).zero_mem

theorem one_mem_frobeniusFixedSubfield (d : ℕ) :
    (1 : GaloisField 2 d) ∈ frobeniusFixedSubfield d :=
  (frobeniusFixedSubfield d).one_mem

theorem add_mem_frobeniusFixedSubfield {d : ℕ} {x y : GaloisField 2 d}
    (hx : frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x)
    (hy : frobeniusAlgHom (ZMod 2) (GaloisField 2 d) y = y) :
    frobeniusAlgHom (ZMod 2) (GaloisField 2 d) (x + y) = x + y :=
  (frobeniusFixedSubfield d).add_mem hx hy

theorem neg_mem_frobeniusFixedSubfield {d : ℕ} {x : GaloisField 2 d}
    (hx : frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x) :
    frobeniusAlgHom (ZMod 2) (GaloisField 2 d) (-x) = -x :=
  (frobeniusFixedSubfield d).neg_mem hx

theorem mul_mem_frobeniusFixedSubfield {d : ℕ} {x y : GaloisField 2 d}
    (hx : frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x)
    (hy : frobeniusAlgHom (ZMod 2) (GaloisField 2 d) y = y) :
    frobeniusAlgHom (ZMod 2) (GaloisField 2 d) (x * y) = x * y :=
  (frobeniusFixedSubfield d).mul_mem hx hy

theorem inv_mem_frobeniusFixedSubfield {d : ℕ} {x : GaloisField 2 d}
    (hx : frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x) :
    frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x⁻¹ = x⁻¹ :=
  (frobeniusFixedSubfield d).inv_mem hx

/-- The fixed points of Frobenius are exactly `0` and `1`.  This is the
fixed-field counterpart of `F2Toy.frobenius_fixed_eq_zero_or_one`. -/
theorem frobeniusFixedSubfield_eq_zero_or_one (d : ℕ) {x : GaloisField 2 d}
    (hx : x ∈ frobeniusFixedSubfield d) :
    x = 0 ∨ x = 1 := by
  have hx' : x ^ 2 = x := by
    simpa [FiniteField.coe_frobeniusAlgHom, ZMod.card] using
      (mem_frobeniusFixedSubfield_iff d x).mp hx
  have hfac : x * (x - 1) = 0 := by
    calc
      x * (x - 1) = x ^ 2 - x := by ring
      _ = 0 := by rw [hx', sub_self]
  rcases mul_eq_zero.mp hfac with h0 | h1
  · exact Or.inl h0
  · exact Or.inr (sub_eq_zero.mp h1)

/-- The Frobenius fixed-point subfield is the prime subfield `⊥`, i.e. the
image of `ZMod 2` in `GaloisField 2 d`. -/
theorem frobeniusFixedSubfield_eq_bot (d : ℕ) :
    frobeniusFixedSubfield d = ⊥ := by
  ext x
  rw [mem_frobeniusFixedSubfield_iff,
    Subfield.mem_bot_iff_pow_eq_self (F := GaloisField 2 d) (p := 2)]
  simp [ZMod.card, eq_comm]

/-- The fixed points of Frobenius on `GaloisField 2 d` form a field with
`2` elements.  This is the `k = 1` case of `F2Toy.frobenius_fixed_card`,
expressed directly for the subfield `frobeniusFixedSubfield d`. -/
theorem frobeniusFixedSubfield_card (d : ℕ) :
    Nat.card (frobeniusFixedSubfield d) = 2 := by
  rw [frobeniusFixedSubfield_eq_bot d]
  exact Subfield.card_bot (GaloisField 2 d) 2

/-- The cardinality of the subfield agrees definitionally with the cardinality
of the subtype of fixed points used in `F2Toy.frobenius_fixed_card`. -/
theorem frobeniusFixedSubfield_card_eq_fixedPoints (d : ℕ) :
    Nat.card (frobeniusFixedSubfield d) =
      Nat.card {x : GaloisField 2 d //
        frobeniusAlgHom (ZMod 2) (GaloisField 2 d) x = x} :=
  rfl

/-- The subfield cardinal matches the `k = 1` value of
`F2Toy.frobenius_fixed_card`, namely `2 ^ gcd d 1 = 2`. -/
theorem frobeniusFixedSubfield_card_eq_frobenius_fixed_card (d : ℕ) :
    Nat.card (frobeniusFixedSubfield d) = 2 ^ Nat.gcd d 1 := by
  rw [frobeniusFixedSubfield_card d, Nat.gcd_one_right, pow_one]

end F2Toy

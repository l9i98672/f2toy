import Mathlib.FieldTheory.Finite.Basic
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Mathlib.NumberTheory.LegendreSymbol.Basic

/-!
# Quadratic residues in `ZMod p`, including zero

For an odd prime `p` this file proves:

* `card_squares_zmod`: the number of squares in `ZMod p`, counting `0 = 0 ^ 2`,
  is `(p + 1) / 2`;
* `card_nonsquares_zmod`: consequently the number of non-squares is `(p - 1) / 2`;
* `isSquare_neg_one_iff_mod_four`: `-1` is a square in `ZMod p` iff
  `p % 4 ≠ 3`;
* `isSquare_neg_one_iff_mod_four_eq_one`: for odd prime `p`, equivalently
  `-1` is a square iff `p % 4 = 1`.

## Proof outline and dependencies

`card_squares_zmod` splits the squares into `0` and the nonzero squares, which
are exactly the squares of units of `(ZMod p)ˣ`.  The resulting equivalence
`{x : ZMod p // IsSquare x} ≃ Option {u : (ZMod p)ˣ // ∃ v, v ^ 2 = u}` together
with `Nat.card_option` gives the count as the unit count plus one.  The unit
count is proved locally in `card_squares_units'`: the same argument as
`F2Toy.card_squares_units` in `NumberTheory.lean` (squaring is the image of
`powMonoidHom 2` on the cyclic unit group), restated here so that this file
compiles standalone with `lake env lean` without a prebuilt `NumberTheory`
module.

`isSquare_neg_one_iff_mod_four` is derived from Mathlib's Euler criterion
(`ZMod.euler_criterion`) together with parity of `p / 2`
(`neg_one_pow_eq_one_iff_even`).  It does not use Mathlib's
`ZMod.exists_sq_eq_neg_one_iff`, which states the same equivalence directly.

## Scope

Everything is for an odd prime `p` (the `p = 2` case is excluded by `hp`), and
no new axioms, `sorry`, `admit`, or `native_decide` are used.
-/

namespace F2Toy

/-- For an odd prime `p`, exactly `(p - 1) / 2` units of `ZMod p` are squares
of units.

This is a local restatement of `F2Toy.card_squares_units` from
`NumberTheory.lean`, kept here so that this file compiles standalone.  The
proof counts the image of `powMonoidHom 2` on the cyclic group `(ZMod p)ˣ`. -/
theorem card_squares_units' (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    Nat.card {u : (ZMod p)ˣ // ∃ v : (ZMod p)ˣ, v ^ 2 = u} = (p - 1) / 2 := by
  classical
  have hcard : Nat.card {u : (ZMod p)ˣ // ∃ v : (ZMod p)ˣ, v ^ 2 = u} =
      Nat.card (powMonoidHom 2 : (ZMod p)ˣ →* (ZMod p)ˣ).range := by
    refine Nat.card_congr (Equiv.subtypeEquivRight ?_)
    intro u
    simp only [MonoidHom.mem_range, powMonoidHom_apply]
  rw [hcard, IsCyclic.card_powMonoidHom_range, Nat.card_units, Nat.card_zmod]
  have hpodd : Odd p := (Fact.out : p.Prime).odd_of_ne_two hp
  have htwo : 2 ∣ p - 1 := by
    obtain ⟨k, hk⟩ := hpodd
    use k
    omega
  rw [Nat.gcd_eq_right_iff_dvd.mpr htwo]

/-- For an odd prime `p`, the set of squares in `ZMod p`, including `0`,
has `(p + 1) / 2` elements.

The squares are `0` together with the nonzero squares, and the latter
correspond to squares in the unit group `(ZMod p)ˣ`; the unit count is
`card_squares_units'`. -/
theorem card_squares_zmod (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    Nat.card {x : ZMod p // IsSquare x} = (p + 1) / 2 := by
  classical
  have hcard : Nat.card {x : ZMod p // IsSquare x} =
      Nat.card (Option {u : (ZMod p)ˣ // ∃ v : (ZMod p)ˣ, v ^ 2 = u}) := by
    refine Nat.card_congr ?_
    let toFun : {x : ZMod p // IsSquare x} →
        Option {u : (ZMod p)ˣ // ∃ v : (ZMod p)ˣ, v ^ 2 = u} := fun x =>
      if hx : (x : ZMod p) = 0 then none
      else
        some ⟨Units.mk0 (x : ZMod p) hx, by
          obtain ⟨r, hr⟩ := x.2
          have hr0 : r ≠ 0 := by
            rintro rfl
            simp at hr
            exact hx hr
          refine ⟨Units.mk0 r hr0, Units.ext ?_⟩
          simp [pow_two, hr]⟩
    let invFun : Option {u : (ZMod p)ˣ // ∃ v : (ZMod p)ˣ, v ^ 2 = u} →
        {x : ZMod p // IsSquare x} := fun o =>
      match o with
      | none => ⟨0, IsSquare.zero⟩
      | some u => ⟨(u.1 : ZMod p), by
          obtain ⟨v, hv⟩ := u.2
          refine ⟨(v : ZMod p), ?_⟩
          have hv' : ((v : ZMod p)) ^ 2 = (u.1 : ZMod p) := by
            simpa using congrArg (fun w : (ZMod p)ˣ => (w : ZMod p)) hv
          rw [pow_two] at hv'
          exact hv'.symm⟩
    refine ⟨toFun, invFun, ?_, ?_⟩
    · intro x
      by_cases hx : (x : ZMod p) = 0
      · simp only [toFun, hx, ↓reduceDIte, invFun]
        exact Subtype.ext hx.symm
      · simp only [toFun, hx, ↓reduceDIte, invFun]
        exact Subtype.ext rfl
    · intro o
      cases o with
      | none =>
          simp only [invFun, toFun, ↓reduceDIte]
      | some u =>
          have hx : ((u.1 : ZMod p)) ≠ 0 := Units.ne_zero u.1
          simp only [invFun, toFun, hx, ↓reduceDIte]
          exact congrArg some (Subtype.ext (Units.ext rfl))
  have hopt : Nat.card (Option {u : (ZMod p)ˣ // ∃ v : (ZMod p)ˣ, v ^ 2 = u}) =
      Nat.card {u : (ZMod p)ˣ // ∃ v : (ZMod p)ˣ, v ^ 2 = u} + 1 := by
    rw [Nat.card_eq_fintype_card, Fintype.card_option, Nat.card_eq_fintype_card]
  rw [hcard, hopt, card_squares_units' p hp]
  obtain ⟨k, hk⟩ := (Fact.out : p.Prime).odd_of_ne_two hp
  omega

/-- For an odd prime `p`, the number of non-squares in `ZMod p` is
`(p - 1) / 2`. -/
theorem card_nonsquares_zmod (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    Nat.card {x : ZMod p // ¬ IsSquare x} = (p - 1) / 2 := by
  classical
  have htot : Nat.card {x : ZMod p // ¬ IsSquare x} +
      Nat.card {x : ZMod p // IsSquare x} = p := by
    rw [Nat.card_eq_fintype_card, Nat.card_eq_fintype_card, Fintype.card_subtype_compl,
      Fintype.card_subtype, ZMod.card]
    have hle : Finset.card {x : ZMod p | IsSquare x} ≤ p := by
      simpa using Finset.card_filter_le (Finset.univ : Finset (ZMod p)) (fun x => IsSquare x)
    omega
  have hmain := card_squares_zmod p hp
  obtain ⟨k, hk⟩ := (Fact.out : p.Prime).odd_of_ne_two hp
  omega

/-- For an odd prime `p`, `-1` is a square in `ZMod p` iff `p % 4 ≠ 3`.

This is derived from Euler's criterion (`ZMod.euler_criterion`) and parity of
`p / 2` (`neg_one_pow_eq_one_iff_even`), independently of Mathlib's
`ZMod.exists_sq_eq_neg_one_iff`. -/
theorem isSquare_neg_one_iff_mod_four (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    IsSquare (-1 : ZMod p) ↔ p % 4 ≠ 3 := by
  have hne : (-1 : ZMod p) ≠ 0 := neg_ne_zero.mpr one_ne_zero
  rw [ZMod.euler_criterion p hne]
  have hneg1 : (-1 : ZMod p) ≠ 1 := by
    intro h
    rw [ZMod.neg_one_eq_one_iff] at h
    have h2 := (Fact.out : p.Prime).two_le
    have h1 := (Fact.out : p.Prime).ne_one
    omega
  rw [neg_one_pow_eq_one_iff_even hneg1]
  obtain ⟨k, hk⟩ := (Fact.out : p.Prime).odd_of_ne_two hp
  rw [hk]
  have hdiv : (2 * k + 1) / 2 = k := by omega
  rw [hdiv]
  rcases Nat.even_or_odd k with he | ho
  · have h4 : (2 * k + 1) % 4 = 1 := by
      obtain ⟨m, rfl⟩ := he
      omega
    rw [h4, Nat.even_iff, Nat.even_iff.mp he]
    simp
  · have h4 : (2 * k + 1) % 4 = 3 := by
      obtain ⟨m, rfl⟩ := ho
      omega
    rw [h4, Nat.even_iff, Nat.odd_iff.mp ho]
    simp

/-- For an odd prime `p`, `-1` is a square in `ZMod p` iff `p % 4 = 1`. -/
theorem isSquare_neg_one_iff_mod_four_eq_one (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
    IsSquare (-1 : ZMod p) ↔ p % 4 = 1 := by
  rw [isSquare_neg_one_iff_mod_four p hp]
  have hpodd : Odd p := (Fact.out : p.Prime).odd_of_ne_two hp
  have h2 : p % 2 = 1 := Nat.odd_iff.mp hpodd
  obtain h | h := Nat.odd_mod_four_iff.mp h2
  · simp [h]
  · simp [h]

end F2Toy

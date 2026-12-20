import Mathlib.FieldTheory.Finite.Basic
import Mathlib.NumberTheory.Wilson
import Mathlib.NumberTheory.LegendreSymbol.Basic

/-!
# Elementary number-theory bridge

This file records four classical number-theory theorems as Lean theorems with
Mathlib proof terms:

* `fermat_little`: for prime `p`, `a ^ p = a` in `ZMod p`;
* `euler_totient`: for coprime `a n`, `a ^ φ n ≡ 1 [MOD n]`;
* `wilson`: for prime `p`, `(p - 1)! = -1` in `ZMod p`;
* `euler_criterion`: for prime `p` and nonzero `a : ZMod p`,
  `a` is a square iff `a ^ (p / 2) = 1`.

These are wrappers around existing Mathlib theorems, not new mathematical
results.  They establish a checked number-theory entry point for f2toy's
proof ledger and CI, and give downstream files named statements to build on.
No new axioms are introduced.
-/

namespace F2Toy

open scoped Nat

/-- Fermat's little theorem in `ZMod p`: `a ^ p = a` for every `a`. -/
theorem fermat_little (p : ℕ) [Fact p.Prime] (a : ZMod p) :
    a ^ p = a := by
  exact ZMod.pow_card a

/-- Fermat's little theorem in `Nat.ModEq` form:
`a ^ p ≡ a [MOD p]` for every natural `a`. -/
theorem fermat_little_nat {p : ℕ} (hp : p.Prime) (a : ℕ) :
    a ^ p ≡ a [MOD p] := by
  have : Fact p.Prime := ⟨hp⟩
  rw [← ZMod.natCast_eq_natCast_iff]
  simp [Nat.cast_pow]

/-- Euler's totient theorem: if `a` and `n` are coprime then
`a ^ φ n ≡ 1 [MOD n]`. -/
theorem euler_totient {a n : ℕ} (h : Nat.Coprime a n) :
    a ^ n.totient ≡ 1 [MOD n] := by
  exact Nat.ModEq.pow_totient h

/-- Wilson's theorem: for prime `p`, `(p - 1)! = -1` in `ZMod p`. -/
theorem wilson (p : ℕ) [Fact p.Prime] : ((p - 1)! : ZMod p) = -1 := by
  exact ZMod.wilsons_lemma p

/-- Euler's criterion: for prime `p` and nonzero `a : ZMod p`,
`a` is a square iff `a ^ (p / 2) = 1`. -/
theorem euler_criterion (p : ℕ) [Fact p.Prime] {a : ZMod p} (ha : a ≠ 0) :
    IsSquare a ↔ a ^ (p / 2) = 1 := by
  exact ZMod.euler_criterion p ha

/-- For an odd prime `p`, exactly `(p - 1) / 2` units of `ZMod p` are
squares of units. -/
theorem card_squares_units (p : ℕ) [Fact p.Prime] (hp : p ≠ 2) :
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

end F2Toy

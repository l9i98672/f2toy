import Mathlib

/-!
# Finite set-valued cost operators and their orbits

This little module formalises two facts behind the Python `set_cost` and
`turing` toys:

* a self-map of a finite type has an eventually periodic orbit
  (`exists_eventually_periodic`);
* a deterministic one-step function on encoded configurations lifts to a
  `CostOperator` on finite sets by the image operator, and its singleton
  orbits are exactly the machine runs (`deterministicOperator_iterate_singleton`).

The module does not formalise Turing-machine tapes or the undecidability of
halting; it only records the finite set-level statements.
-/

namespace F2Toy

/-- A set-valued cost operator on a finite collection of values. -/
abbrev CostOperator (α : Type*) := Finset α → Finset α

private lemma iterate_eq_of_lt_period {α : Type*} (f : α → α) {s : α} {i j : ℕ}
    (hij : i < j) (h : f^[i] s = f^[j] s) :
    ∀ n : ℕ, i ≤ n → f^[n + (j - i)] s = f^[n] s := by
  intro n hn
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hn
  have hk : f^[i + k] s = f^[j + k] s := by
    calc
      f^[i + k] s = f^[k] (f^[i] s) := by
        rw [Nat.add_comm i k, Function.iterate_add_apply]
      _ = f^[k] (f^[j] s) := by rw [h]
      _ = f^[j + k] s := by
        rw [Nat.add_comm j k, Function.iterate_add_apply]
  have hidx : i + k + (j - i) = j + k := by omega
  rw [hidx]
  exact hk.symm

/-- Every orbit of a self-map on a finite type is eventually periodic. -/
theorem exists_eventually_periodic {α : Type*} [Finite α] (f : α → α) (s : α) :
    ∃ μ p : ℕ, 0 < p ∧ ∀ n : ℕ, μ ≤ n → f^[n + p] s = f^[n] s := by
  obtain ⟨i, j, hij, hEq⟩ :=
    Finite.exists_ne_map_eq_of_infinite (fun n : ℕ => (f^[n]) s)
  rcases lt_or_gt_of_ne hij with hlt | hgt
  · refine ⟨i, j - i, by omega, ?_⟩
    exact iterate_eq_of_lt_period f hlt hEq
  · refine ⟨j, i - j, by omega, ?_⟩
    exact iterate_eq_of_lt_period f hgt hEq.symm

/-- The finite-set version: every `CostOperator` orbit is eventually periodic. -/
theorem finset_cost_orbit_eventually_periodic {α : Type*} [Fintype α] [DecidableEq α]
    (op : CostOperator α) (s : Finset α) :
    ∃ μ p : ℕ, 0 < p ∧ ∀ n : ℕ, μ ≤ n → op^[n + p] s = op^[n] s :=
  exists_eventually_periodic op s

/-- Lift a deterministic one-step function to the finite-set image operator. -/
def deterministicOperator {α : Type*} [DecidableEq α] (step : α → α) : CostOperator α :=
  fun S => S.image step

theorem deterministicOperator_apply {α : Type*} [DecidableEq α] (step : α → α)
    (S : Finset α) :
    deterministicOperator step S = S.image step := rfl

/-- Iterating the lifted operator applies the original step to every element. -/
theorem deterministicOperator_iterate_apply {α : Type*} [DecidableEq α] (step : α → α)
    (S : Finset α) (n : ℕ) :
    (deterministicOperator step)^[n] S = S.image (step^[n]) := by
  induction n generalizing S with
  | zero => simp
  | succ n ih =>
      rw [Function.iterate_succ_apply']
      rw [deterministicOperator_apply, ih, Finset.image_image]
      have hstep : step ∘ step^[n] = step^[n + 1] := by
        funext x
        rw [Function.comp_apply, Function.iterate_succ_apply']
      rw [hstep]

/-- A singleton orbit is the usual deterministic machine run. -/
theorem deterministicOperator_iterate_singleton {α : Type*} [DecidableEq α] (step : α → α)
    (c : α) (n : ℕ) :
    (deterministicOperator step)^[n] {c} = {step^[n] c} := by
  rw [deterministicOperator_iterate_apply]
  simp

end F2Toy

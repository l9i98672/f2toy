import SetCost

/-!
# Finite-tape Turing configurations as finite sets

This module records the encoding used by the Python `turing` toy:
a configuration is a finite set of tagged tokens (state, head, nonblank
tape cells).  A deterministic machine step is then a `CostOperator` on
those sets.  Only finite-support tapes are represented; no claim is made
about general Turing-machine halting or undecidability.
-/

namespace F2Toy

/-- Tagged tokens of a finite Turing-machine configuration. -/
inductive TuringToken (Q Γ : Type*) where
  | state : Q → TuringToken Q Γ
  | head : ℤ → TuringToken Q Γ
  | tape : ℤ → Γ → TuringToken Q Γ
deriving DecidableEq

/-- A finite-support Turing configuration with an explicit blank symbol. -/
structure TuringConfig (Q Γ : Type*) where
  state : Q
  head : ℤ
  tape : Finset (ℤ × Γ)

variable {Q Γ : Type*} [DecidableEq Q] [DecidableEq Γ]

/-- Read the symbol under the head, using `blank` outside the finite tape. -/
noncomputable def TuringConfig.read (c : TuringConfig Q Γ) (blank : Γ) : Γ := by
  classical
  exact if h : ∃ sym, (c.head, sym) ∈ c.tape then Classical.choose h else blank

/-- Replace the symbol at `pos`; writing the blank removes the cell. -/
def tapeWrite (blank : Γ) (tape : Finset (ℤ × Γ)) (pos : ℤ) (sym : Γ) :
    Finset (ℤ × Γ) :=
  (tape.filter (fun cell => cell.1 ≠ pos)) ∪
    (if sym = blank then ∅ else {(pos, sym)})

/-- A deterministic Turing machine on finite-support tapes. -/
structure TuringMachine (Q Γ : Type*) where
  start : Q
  halt : Q
  blank : Γ
  transition : Q → Γ → Option (Q × Γ × ℤ)

/-- One step; halt is absorbing and a missing transition also stays put. -/
noncomputable def TuringMachine.step (M : TuringMachine Q Γ) (c : TuringConfig Q Γ) :
    TuringConfig Q Γ :=
  if c.state = M.halt then c
  else
    match M.transition c.state (c.read M.blank) with
    | none => c
    | some (nextState, write, move) =>
        { state := nextState
          head := c.head + move
          tape := tapeWrite M.blank c.tape c.head write }

/-- Encode a finite configuration as a finite set of tagged tokens. -/
def encodeConfig (c : TuringConfig Q Γ) : Finset (TuringToken Q Γ) :=
  {TuringToken.state c.state, TuringToken.head c.head} ∪
    c.tape.image (fun cell => TuringToken.tape cell.1 cell.2)

private lemma mem_encode_state (c : TuringConfig Q Γ) (q : Q) :
    TuringToken.state q ∈ encodeConfig c ↔ q = c.state := by
  simp [encodeConfig]

private lemma mem_encode_head (c : TuringConfig Q Γ) (i : ℤ) :
    TuringToken.head i ∈ encodeConfig c ↔ i = c.head := by
  simp [encodeConfig]

private lemma mem_encode_tape (c : TuringConfig Q Γ) (pos : ℤ) (sym : Γ) :
    TuringToken.tape pos sym ∈ encodeConfig c ↔ (pos, sym) ∈ c.tape := by
  simp [encodeConfig]

/-- The finite-set encoding is injective. -/
theorem encodeConfig_injective : Function.Injective (encodeConfig (Q := Q) (Γ := Γ)) := by
  intro c d h
  have hState : c.state = d.state := by
    exact (mem_encode_state d c.state).mp
      (by rw [← h]; exact (mem_encode_state c c.state).mpr rfl)
  have hHead : c.head = d.head := by
    exact (mem_encode_head d c.head).mp
      (by rw [← h]; exact (mem_encode_head c c.head).mpr rfl)
  have hTape : c.tape = d.tape := by
    apply Finset.ext
    intro cell
    constructor
    · intro hc
      have := (mem_encode_tape d cell.1 cell.2).mp
        (by rw [← h]; exact (mem_encode_tape c cell.1 cell.2).mpr hc)
      exact this
    · intro hd
      have := (mem_encode_tape c cell.1 cell.2).mp
        (by rw [h]; exact (mem_encode_tape d cell.1 cell.2).mpr hd)
      exact this
  cases c
  cases d
  simp only at hState hHead hTape
  subst hState
  subst hHead
  subst hTape
  rfl

/-- The set-level step on encoded configurations (identity on non-images). -/
noncomputable def encodeStep (M : TuringMachine Q Γ)
    (S : Finset (TuringToken Q Γ)) : Finset (TuringToken Q Γ) :=
  by
    classical
    exact if h : ∃ c : TuringConfig Q Γ, encodeConfig c = S then
      encodeConfig (M.step (Classical.choose h))
    else S

theorem encodeStep_encode (M : TuringMachine Q Γ) (c : TuringConfig Q Γ) :
    encodeStep M (encodeConfig c) = encodeConfig (M.step c) := by
  classical
  unfold encodeStep
  split_ifs with h
  · have hc : Classical.choose h = c :=
      encodeConfig_injective (Classical.choose_spec h)
    rw [hc]
  · exact (h ⟨c, rfl⟩).elim

/-- The encoded machine step is a `CostOperator` on token sets. -/
noncomputable def turingCostOperator (M : TuringMachine Q Γ) :
    CostOperator (TuringToken Q Γ) :=
  encodeStep M

/-- Iterating the encoded operator is iterating the machine step. -/
theorem turingCostOperator_iterate_encode (M : TuringMachine Q Γ)
    (c : TuringConfig Q Γ) (n : ℕ) :
    (turingCostOperator M)^[n] (encodeConfig c) =
      encodeConfig ((M.step)^[n] c) := by
  induction n with
  | zero => rfl
  | succ n ih =>
      rw [Function.iterate_succ_apply']
      change encodeStep M ((turingCostOperator M)^[n] (encodeConfig c)) =
        encodeConfig (M.step^[n + 1] c)
      rw [ih, encodeStep_encode]
      rw [Function.iterate_succ_apply']

end F2Toy

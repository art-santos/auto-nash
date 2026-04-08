import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

section OpenNash

-- 1. Core Properties (Addressing Von Neumann's Mixed Strategy Critique)
variable {MixedPolicy : Type}

-- We now explicitly define SEPARATE utility functions for Player 1 and Player 2
-- to mathematically support asymmetric (general-sum) games.
variable (expected_utility_1 : MixedPolicy → MixedPolicy → ℝ)
variable (expected_utility_2 : MixedPolicy → MixedPolicy → ℝ)

-- 2. The Exact Best Response Oracles
-- Separate best response oracles maximizing each player's distinct utility.
variable (exact_best_response_1 : MixedPolicy → MixedPolicy)
variable (exact_best_response_2 : MixedPolicy → MixedPolicy)

-- Axioms: An EXACT best response always yields at least as much expected utility 
-- as the current mixed policy for that specific player.
axiom exact_br_is_max_1 (p1 p2 : MixedPolicy) : 
  expected_utility_1 (exact_best_response_1 p2) p2 - expected_utility_1 p1 p2 ≥ 0

axiom exact_br_is_max_2 (p1 p2 : MixedPolicy) : 
  expected_utility_2 p1 (exact_best_response_2 p1) - expected_utility_2 p1 p2 ≥ 0

-- 3. Define Exact Exploitability for an asymmetric 2-player game
def exact_exploitability (p1 p2 : MixedPolicy) : ℝ :=
  (expected_utility_1 (exact_best_response_1 p2) p2 - expected_utility_1 p1 p2) + 
  (expected_utility_2 p1 (exact_best_response_2 p1) - expected_utility_2 p1 p2)

-- 4. Define Nash Equilibrium in Mixed Strategies
def is_mixed_nash_equilibrium (p1 p2 : MixedPolicy) : Prop :=
  (expected_utility_1 (exact_best_response_1 p2) p2 - expected_utility_1 p1 p2 = 0) ∧ 
  (expected_utility_2 p1 (exact_best_response_2 p1) - expected_utility_2 p1 p2 = 0)

-- 5. THE OPEN NASH THEOREM (Updated for Asymmetric Games)
set_option linter.style.longLine false in
theorem open_nash_proof (p1_H p2_H : MixedPolicy) 
  (h : exact_exploitability expected_utility_1 expected_utility_2 exact_best_response_1 exact_best_response_2 p1_H p2_H = 0) :
    is_mixed_nash_equilibrium expected_utility_1 expected_utility_2 exact_best_response_1 exact_best_response_2 p1_H p2_H :=
by
  let a := expected_utility_1 (exact_best_response_1 p2_H) p2_H - expected_utility_1 p1_H p2_H
  let b := expected_utility_2 p1_H (exact_best_response_2 p1_H) - expected_utility_2 p1_H p2_H
  
  -- Apply the strict exact_br axioms for each player independently
  have ha : a ≥ 0 := exact_br_is_max_1 expected_utility_1 exact_best_response_1 p1_H p2_H
  have hb : b ≥ 0 := exact_br_is_max_2 expected_utility_2 exact_best_response_2 p1_H p2_H
  have hab : a + b = 0 := h
  
  -- Linarith proves that sum of non-negatives equalling zero means both are zero
  have ha_zero : a = 0 := by linarith
  have hb_zero : b = 0 := by linarith
  
  exact ⟨ha_zero, hb_zero⟩

end OpenNash
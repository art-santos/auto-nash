import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

section OpenNash

-- 1. Define the core properties
variable {Policy : Type}
variable (utility : Policy → Policy → ℝ)
variable (best_response : Policy → Policy)

-- Axiom: Best response always yields at least as much utility as the current policy
-- u_i(BR_i) - u_i(current) >= 0
axiom br_is_max (p1 p2 : Policy) : utility (best_response p2) p2 - utility p1 p2 ≥ 0

-- 2. Define Exploitability for a 2-player game
-- e(p1, p2) = [u1(BR1) - u1(p1)] + [u2(BR2) - u2(p2)]
def exploitability (p1 p2 : Policy) : ℝ :=
  (utility (best_response p2) p2 - utility p1 p2) + 
  (utility (best_response p1) p1 - utility p2 p1)

-- 3. Define Nash Equilibrium
-- No player can improve their utility by switching to a best response
def is_nash_equilibrium (p1 p2 : Policy) : Prop :=
  (utility (best_response p2) p2 - utility p1 p2 = 0) ∧ 
  (utility (best_response p1) p1 - utility p2 p1 = 0)

-- 4. THE OPEN NASH THEOREM
-- If Exploitability = 0, then the policies form a Nash Equilibrium.
theorem open_nash_proof (p1_H p2_H : Policy) (h : exploitability utility best_response p1_H p2_H = 0) : 
  is_nash_equilibrium utility best_response p1_H p2_H :=
by
  -- Let a = regret of player 1, b = regret of player 2
  let a := utility (best_response p2_H) p2_H - utility p1_H p2_H
  let b := utility (best_response p1_H) p1_H - utility p2_H p1_H
  
  -- From our axiom, we know both regrets are non-negative (>= 0)
  have ha : a ≥ 0 := br_is_max utility best_response p1_H p2_H
  have hb : b ≥ 0 := br_is_max utility best_response p2_H p1_H
  
  -- The hypothesis 'h' states that a + b = 0
  have hab : a + b = 0 := h
  
  -- In real numbers, if a >= 0, b >= 0, and a + b = 0, then a = 0 and b = 0
  have ha_zero : a = 0 := by linarith
  have hb_zero : b = 0 := by linarith
  
  -- Therefore, the conditions for a Nash Equilibrium are met
  exact ⟨ha_zero, hb_zero⟩

end OpenNash
# Formal Verification of the Open Nash Architecture

This directory contains the formal mathematical proof of the Open Nash architecture, written and verified in Lean 4. 

## Abstract
Open Nash uses Large Language Models (LLMs) to generate heuristic pruning functions, guiding Monte Carlo Tree Search (MCTS) algorithms to find optimal game theory policies. Because LLM heuristics are inherently empirical and unprovable, the system relies on a two-stage evaluation pipeline. This document provides the formal proof that if the second stage (OpenSpiel's Exact Exploitability metric) evaluates to `0.0`, the generated policy is mathematically guaranteed to be a Nash Equilibrium.

## 1. Mathematical Formulation

To construct the proof, we define the environment as a finite 2-player game.

### 1.1 Mixed Strategies and Utility
Let $\Pi$ represent the space of all **Mixed Policies** (probability distributions over pure strategies). By defining the space as mixed, we invoke John Nash's (and Brouwer's) theorems guaranteeing that an equilibrium point always exists.
Let $u(\pi_1, \pi_2) \in \mathbb{R}$ represent the **Expected Utility** for player 1 given policies $\pi_1$ and $\pi_2$.

### 1.2 The Exact Best Response
Let $BR(\pi_{-i})$ be the **Exact Best Response** oracle. This assumes a full traversal of the game tree. 
**Axiom:** The expected utility of playing an exact best response is strictly greater than or equal to the expected utility of playing any arbitrary policy $\pi_i$.
$$ u(BR(\pi_{-i}), \pi_{-i}) - u(\pi_i, \pi_{-i}) \ge 0 $$

### 1.3 Exploitability
Exploitability $e(\pi)$ is defined as the sum of "regret" for both players:
$$ e(\pi_1, \pi_2) = [u(BR(\pi_2), \pi_2) - u(\pi_1, \pi_2)] + [u(BR(\pi_1), \pi_1) - u(\pi_2, \pi_1)] $$

---

## 2. Theoretical Boundaries: Search vs. Verification

It is critical to distinguish between the search phase (which uses approximations) and the verification phase (which is formally proven).

| Phase | Engine Mechanism | Proof Status | Von Neumann's Axiom Status |
| :--- | :--- | :--- | :--- |
| **Stage 1: Heuristic Search** | LLM + Approximate Best Response (RL) | **Unprovable** | Fails: An RL agent might fail to find the true Best Response. |
| **Stage 2: Verification** | OpenSpiel Exact Tree Traversal | **100% Proven** | Holds: Exact traversal guarantees $u(BR) \ge u(current)$. |

*Note: The Lean theorem `open_nash_proof` strictly applies to Stage 2.*

---

## 3. Step-by-Step Lean 4 Formalization

The file `OpenNashProof/OpenNash.lean` translates the mathematics above into verified type theory.

1. **Variables:** We declare `MixedPolicy` as a generic Type, ensuring the theorem holds regardless of the specific game's state representation.
2. **The Axiom:** We formalize the non-negative regret axiom using `exact_br_is_max`.
3. **The Definitions:** We translate the algebraic definitions of `exact_exploitability` and `is_mixed_nash_equilibrium`.
4. **The Proof:** We use Lean's `linarith` (Linear Arithmetic) tactic. We bind the regrets of player 1 and 2 to variables `a` and `b`. The compiler automatically verifies that if $a \ge 0$, $b \ge 0$, and $a + b = 0$ (our hypothesis), then $a=0$ and $b=0$.

Because Lean successfully compiles this sequence with `No goals`, the theorem is fundamentally undeniable.

---

## 4. Local Verification Guide

To compile and verify this proof locally:

1. Install `elan` (the Lean version manager):
   ```bash
   curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh
   ```
2. Restart your terminal or run `source $HOME/.elan/env`.
3. Navigate to this directory and run the builder:
   ```bash
   lake build
   ```
If the command finishes silently, the math is officially verified.
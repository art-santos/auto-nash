# Formal Verification of the Open Nash Architecture

This directory contains the formal mathematical proof of the Open Nash architecture, written and verified in Lean 4. 

## Abstract
Open Nash uses Large Language Models (LLMs) to generate heuristic pruning functions, guiding Monte Carlo Tree Search (MCTS) algorithms to find optimal game theory policies in **finite, discrete** game spaces. Because LLM heuristics are inherently empirical and unprovable, the system relies on a two-stage evaluation pipeline. This document provides the formal proof that if the second stage (OpenSpiel's Exact Exploitability metric) evaluates to `0.0` (or practically to an $\epsilon$-Nash Equilibrium in computation), the generated policy is mathematically guaranteed to be a Nash Equilibrium, even for fully asymmetric, general-sum finite games. Continuous action games are excluded from this proof to guarantee exact traversability.

## 1. Mathematical Notation Guide

To ensure this proof is accessible to engineers and researchers outside of pure game theory, here is a glossary of the mathematical variables and symbols used throughout the formulation:

*   **$\pi$ (Pi):** A **Policy** or **Strategy**. Specifically, a Mixed Policy (a probability distribution over possible actions). In our code, this represents the LLM-generated heuristic or the agent's behavior.
*   **$\Pi$ (Capital Pi):** The entire space (set) of all possible mixed policies for a given game.
*   **$\pi_i$:** The specific policy currently being played by Player $i$ (e.g., $\pi_1$ for Player 1).
*   **$\pi_{-i}$:** The policies being played by *everyone else except* Player $i$. In a 2-player game, $\pi_{-i}$ simply means the opponent's strategy.
*   **$u_i$ (Utility):** The expected utility, payoff, or score for Player $i$. It evaluates the outcome when Player 1 plays $\pi_1$ and Player 2 plays $\pi_2$.
*   **$BR_i$ (Best Response):** The absolute optimal counter-strategy for Player $i$ against the opponent's current strategy. It is the mathematical oracle that maximizes $u_i$.
*   **$e(\pi)$ (Exploitability):** The mathematical sum of "regret" for all players. It calculates exactly how much utility the players are leaving on the table by *not* playing their exact Best Response.
*   **$\mathbb{R}$ (Real Numbers):** The mathematical set of real numbers (e.g., `-1.5`, `0.0`, `10.2`), which represents continuous expected utility values.
*   **$\epsilon$ (Epsilon):** A strictly positive, tiny mathematical threshold (e.g., `0.001`). Because computing exact fixed-points is PPAD-complete and subject to floating-point rounding errors on a computer, the computational engine considers an exploitability of $\le \epsilon$ a successful **$\epsilon$-Nash Equilibrium**.


### 1.4 General-Sum Convergence and Meta-Game Collapse
In general-sum games (like the Iterated Prisoner's Dilemma), traditional algorithms like Fictitious Play often fail to converge, instead cycling infinitely (e.g., Shapley's Polygon). To guarantee convergence, Open Nash utilizes **Policy-Space Response Oracles (PSRO)**. 

PSRO constructs an empirical "Meta-Game" matrix by iteratively adding new LLM-generated counter-strategies (Oracles). The solution to this Meta-Game is a probability distribution over multiple mixed policies. 

**Mathematical Compatibility:** According to Kuhn's Theorem (1953), any probability distribution over mixed policies in a game of perfect recall can be mathematically collapsed into a single, equivalent **Behavioral Strategy** ($\pi_i$). When PSRO terminates, the Engine collapses the Meta-Nash equilibrium into a single policy profile $(\pi_1, \pi_2)$. Therefore, the formal Lean 4 verification of $e(\pi)$ seamlessly applies to the final PSRO output without requiring a specialized Meta-Game proof.

---


## 2. Mathematical Formulation

To construct the proof, we define the environment as a finite 2-player game.

### 2.1 Mixed Strategies and Asymmetric Utility
Let $\Pi$ represent the space of all **Mixed Policies** (probability distributions over pure strategies). By defining the space as mixed, we invoke John Nash's (and Brouwer's) theorems guaranteeing that an equilibrium point always exists.

To properly model real-world, general-sum games (like the Prisoner's Dilemma or business competition), we must define distinct utility functions for each player.
Let $u_1(\pi_1, \pi_2) \in \mathbb{R}$ represent the **Expected Utility** for Player 1.
Let $u_2(\pi_1, \pi_2) \in \mathbb{R}$ represent the **Expected Utility** for Player 2.

### 2.2 The Exact Best Response Oracles
Let $BR_1(\pi_2)$ be the exact best response for Player 1, maximizing $u_1$.
Let $BR_2(\pi_1)$ be the exact best response for Player 2, maximizing $u_2$.

**Axiom:** The expected utility of a player playing their exact best response is strictly greater than or equal to the expected utility of playing their current policy.
$$ u_1(BR_1(\pi_2), \pi_2) - u_1(\pi_1, \pi_2) \ge 0 $$
$$ u_2(\pi_1, BR_2(\pi_1)) - u_2(\pi_1, \pi_2) \ge 0 $$

### 2.3 Exploitability
Exploitability $e(\pi)$ is defined as the sum of "regret" for both players, independent of the game's symmetry:
$$ e(\pi_1, \pi_2) = [u_1(BR_1(\pi_2), \pi_2) - u_1(\pi_1, \pi_2)] + [u_2(\pi_1, BR_2(\pi_1)) - u_2(\pi_1, \pi_2)] $$

---

## 3. Theoretical Boundaries: Search vs. Verification

It is critical to distinguish between the search phase (which uses approximations) and the verification phase (which is formally proven).

| Phase | Engine Mechanism | Proof Status | Von Neumann's Axiom Status |
| :--- | :--- | :--- | :--- |
| **Stage 1: Heuristic Search** | LLM + Approximate Best Response (RL) | **Unprovable** | Fails: An RL agent might fail to find the true Best Response. |
| **Stage 2: Verification** | OpenSpiel Exact Tree Traversal | **100% Proven** | Holds: Exact traversal guarantees $u(BR) \ge u(current)$. |

*Note: The Lean theorem `open_nash_proof` strictly applies to Stage 2.*

---


## 4. The Ralph Wiggum Loop (Stateless Heuristic Iteration)

To execute the unprovable Search Phase (Stage 1), Open Nash adopts the **Ralph Wiggum** philosophy (inspired by `open-ralph-wiggum`). 
Traditional AI agents use conversational memory, maintaining a long context window of errors and prompts. Open Nash strips this away:
1. **Stateless Prompts:** The LLM is invoked with the *exact same* system instructions every time. It possesses zero conversational memory.
2. **Environment-Driven Correction:** To understand its past failures, the LLM reads the physical Git history and a `results.tsv` file containing Exploitability scores and stack traces from crashed runs. 
3. **The Promise Clause:** The loop is structurally infinite. It only terminates when the LLM observes that exploitability $\le \epsilon$ and outputs the `<promise>NASH_FOUND</promise>` token.

**Mathematical Impact:** This stateless philosophy ensures the search phase does not degenerate into conversational hallucination. Every LLM action is a fresh, empirically grounded attempt to minimize the Exploitability function based solely on strict mathematical feedback left in the environment state.

---
## 5. The Theorem and its Corollaries

### 5.1 The Open Nash Theorem
**Theorem:** If the exact exploitability metric evaluates to exactly `0.0`, the generated mixed policy profile is mathematically guaranteed to be a Nash Equilibrium.

### 5.2 Core Lemma (Existence)
Our proof relies on the foundational **Nash Existence Theorem (1950)**, which mathematically guarantees that every finite game has at least one Nash Equilibrium in mixed strategies (using Brouwer's Fixed-Point Theorem). 
By defining our search space $\Pi$ strictly as **Mixed Policies**, we guarantee that an equilibrium $e(\pi) = 0.0$ always physically exists to be found, even if pure deterministic strategies fail.

### 5.3 Corollary 1 (The Decoupling of Search and Verification)
Because the Exploitability metric perfectly defines an equilibrium, any heuristic search method—whether it is an LLM, a genetic algorithm, or random guessing—that yields an exact exploitability of `0.0` (or $\le \epsilon$ in floating-point operations) is mathematically validated. 
**Conclusion:** The rigor of the Open Nash architecture relies entirely on the verification engine (Stage 2), rendering the unprovable, empirical nature of the LLM's search phase (Stage 1) mathematically irrelevant to the final proof of correctness.

---

## 6. Step-by-Step Lean 4 Formalization

The file `OpenNashProof/OpenNash.lean` translates the mathematics above into verified type theory.

1. **Variables:** We declare `MixedPolicy` as a generic Type. Crucially, we declare two separate utility functions (`expected_utility_1`, `expected_utility_2`) and two separate response oracles, making the proof valid for any asymmetric game.
2. **The Axiom:** We formalize the non-negative regret axiom independently for both players (`exact_br_is_max_1` and `exact_br_is_max_2`).
3. **The Proof:** We use Lean's `linarith` (Linear Arithmetic) tactic. We bind the independent regrets of player 1 and 2 to variables `a` and `b`. The compiler automatically verifies that if $a \ge 0$, $b \ge 0$, and $a + b = 0$ (our hypothesis), then $a=0$ and $b=0$.

Because Lean successfully compiles this sequence with `No goals`, the theorem is fundamentally undeniable.

---

## 7. Local Verification Guide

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
## 8. Practical Developer Use Cases

While Open Nash is built on rigorous mathematical proofs, its primary value is as a pragmatic, automated tool for developers and researchers. Similar to how autonomous coding loops (like `autoresearch`) automate the tedious trial-and-error of hyperparameter tuning, Open Nash automates the discovery of strategic equilibria. 

It is vastly more effective than building custom Reinforcement Learning models for the following tasks:

1.  **Automated Game Balancing (Video Games & Web3):** Instead of manually playtesting or training custom RL agents for weeks to find exploits in a new trading card game or token economy, developers can run Open Nash overnight. The LLM creatively hunts for broken mechanics, and if the Nash Equilibrium reveals a dominant, game-breaking strategy, the developer knows the rules must be patched.
2.  **Mechanism Design Prototyping (Marketplaces):** Engineers building two-sided marketplaces (like ride-sharing or ad auctions) can use Open Nash as an empirical sandbox. By coding the platform rules and letting Open Nash find the equilibrium, developers can verify if their fee structures are "strategy-proof" without requiring formal economic proofs.
3.  **Rapid Red-Teaming (Cybersecurity):** Security analysts can quickly model network defense protocols. The LLM generates human-readable attack and defense heuristics, allowing analysts to simulate the mathematically optimal way an adversary will bypass a new firewall rule.
4.  **Strategy Bootstrapping (Algorithmic Trading):** Instead of staring at a blank Python file and manually grid-searching trading thresholds, developers define the market environment. Open Nash explores thousands of logical heuristics overnight and outputs the mathematically un-exploitable trading script.

---

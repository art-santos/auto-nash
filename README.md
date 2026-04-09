# Open Nash Autoresearch

> **An autonomous AI framework that iteratively discovers game-theoretic Nash Equilibria by writing, evaluating, and evolving Python heuristics in a continuous, stateless loop.**

Open Nash is a fully autonomous Game Theory research framework. Instead of a brittle, hard-coded Python orchestrator managing an LLM via API calls, this repository runs a **true autoresearch architecture**. You delegate the entire research loop to an autonomous AI coding agent (like OpenCode, Claude Code, or Aider).

The goal of the agent is to continuously modify a single heuristic function (`algorithms.py`) to discover strategies that minimize Exploitability in OpenSpiel environments, eventually arriving at an $\epsilon$-Nash Equilibrium.

## How it works

The repository architecture is deliberately minimal. It uses the file system and Git as the core state management system:

- **`algorithms.py`** — The single file the agent edits. It contains the mathematical heuristic `evaluate_state(state)` that assigns value estimates and action probabilities to game nodes.
- **`evaluate.py`** — A standalone execution script. The agent runs this script to evaluate `algorithms.py` within the OpenSpiel framework against a pool of adversaries. It prints the Exploitability score to the terminal.
- **`engine/evaluator.py`** — Read-only execution logic. This contains the `asteval` sandbox that safely parses the LLM's heuristic code and integrates it into OpenSpiel policies. 
- **`program.md`** — The instructions for the agent. This markdown file tells the LLM exactly what its goals are, what files it can edit, how to run evaluations, and how to maintain the research loop indefinitely.

## System Architecture

The system avoids complex Python-based LLM orchestration in favor of a raw, file-based interaction model driven by a generic AI coding agent.

```mermaid
graph TD
    A[AI Agent (e.g., OpenCode)] -->|Reads instructions| B(program.md)
    A -->|1. Writes heuristic code| C[algorithms.py]
    A -->|2. Commits changes| D[(Git Repository)]
    A -->|3. Runs evaluation| E[evaluate.py]
    
    E -->|Executes Sandbox| F[engine/evaluator.py]
    F -->|Plays against bots| G[OpenSpiel Engine]
    G -->|Returns Exploitability| E
    
    E -->|Terminal Output| A
    A -->|4. Logs result| H[results.tsv]
    A -->|5. Keeps or Reverts| D
```

### The 5 Key Pillars
1. **The Orchestrator (The AI Agent):** Driven entirely by the system prompt defined in `program.md`. It writes code, runs terminal commands, and manages Git autonomously.
2. **The Target (`algorithms.py`):** The isolated mathematical heuristic function (`evaluate_state(state)`) that the agent iteratively rewrites and optimizes.
3. **The Sandbox (`engine/evaluator.py`):** Uses `asteval` to safely parse the agent's generated code without allowing dangerous Python built-ins. It wraps the dictionary-based code into a formal OpenSpiel `Policy`.
4. **The Engine (OpenSpiel):** Plays the wrapped policy against a pool of adversary bots (e.g., Always Defect, Tit-for-Tat, Random) across hundreds of rounds to empirically calculate the Approximate Exploitability.
5. **State Management (Git & TSV):** 
   - **Git** acts as the immediate rollback mechanism. If the agent's code crashes or underperforms, it executes `git reset --hard HEAD~1` to revert.
   - **`results.tsv`** acts as the agent's persistent memory, allowing it to look at past mistakes and successes to decide its next mathematical approach.

## Quick Start

**Requirements:** Python 3.10+

1. Create a virtual environment and install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Point your autonomous AI agent at `program.md`. 
For example, using [OpenCode](https://github.com/opencode-ai/opencode):
```bash
opencode run "Hi! Please read program.md and start the experiment loop." --allow-all
```

## The Autoresearch Loop

Once invoked, the agent operates entirely autonomously according to the rules in `program.md`:

1. **Tune**: The agent rewrites the math logic in `algorithms.py`.
2. **Commit**: It saves its experiment using `git commit`.
3. **Evaluate**: It runs `python evaluate.py` to calculate Exploitability.
4. **Log**: It parses the terminal output and logs the exploitability score into `results.tsv`.
5. **Decide**: 
    - If the score improved, the agent keeps the commit and advances.
    - If the code crashed or the score worsened, the agent executes a `git reset --hard HEAD~1` to instantly rewind the repository state back to the previous best strategy.
6. **Repeat**: The agent loops forever until the exploitability mathematically converges to a Nash Equilibrium ($\le 0.001$).

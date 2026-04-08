# 📋 Open Nash: Hyper-Detailed Autoresearch Blueprint (Version 4)

## **Phase 1: Environment, Git & Scaffolding**
**Objective:** Establish a sandboxed execution environment and initialize the Git state manager.
*   **1.1: Virtual Environment Creation**
    *   Plan command: `python3.10 -m venv venv`.
*   **1.2: Git Initialization (Crucial for State)**
    *   Plan command: `git init`.
    *   Plan `.gitignore` generation (exclude `venv/`, `__pycache__/`, but track `algorithms.py`).
*   **1.3: Dependency Declaration (`requirements.txt`)**
    *   Plan exact packages:
        *   `open_spiel` (Game theory engine).
        *   `google-genai` (Gemini SDK).
        *   `pydantic>=2.0` (Strict output validation).
        *   `asteval` (Safe AST execution for heuristics).
        *   `numpy` (Matrix operations).
        *   `rich` (Terminal logging).
        *   *(Note: SciPy is explicitly removed to restrict V1 to discrete game trees. SQLite/TinyDB are removed in favor of TSV).*
*   **1.4: Directory & File Scaffolding**
    *   Plan `engine/` directory.
    *   Plan `engine/__init__.py`, `engine/evaluator.py`, `engine/orchestrator.py`, `engine/llm.py`.
    *   Plan `main.py` (Entry point).
    *   Plan `algorithms.py` (The Git-tracked target file the LLM edits).
    *   Plan `results.tsv` (The data dashboard).

## **Phase 2: The TSV Dashboard & Git State Management**
**Objective:** Manage state cleanly using filesystem tools rather than heavy databases, ensuring context windows stay small.
*   **2.1: TSV Initialization (`engine/orchestrator.py`)**
    *   If `results.tsv` does not exist, initialize it with headers:
        `commit_hash \t exploitability \t status \t description`
*   **2.2: Context Window Filter (Top K + Recent N)**
    *   Plan `get_context_dashboard()` function using Python's `csv` module.
    *   Read `results.tsv`.
    *   *Top 5:* Filter rows where `status == "keep"`, sort by `exploitability` ASC, take top 5.
    *   *Recent 10:* Take the last 10 rows of the file regardless of status.
    *   Format these extracted rows into a dense Markdown table string (e.g., `| Hash | Score | Status | Desc |`) to inject into the LLM prompt.
*   **2.3: Git Wrapper Functions**
    *   Write `git_commit(description)`: Executes `git add algorithms.py && git commit -m "Experiment: {description}"`. Returns the short hash.
    *   Write `git_reset()`: Executes `git reset --hard HEAD~1` to instantly revert bad code.

## **Phase 3: Mathematical Engine (Discrete Trees & MCTS)**
**Objective:** Safely execute LLM-generated heuristic pruning functions to guide OpenSpiel's native mathematical solvers for discrete, finite games (MCTS/Fictitious Play). Continuous action spaces (calculus) are explicitly excluded from V1 to unify the architecture.
*   **3.1: The AST Sandbox (`engine/evaluator.py`)**
    *   Initialize `asteval.Interpreter()`.
    *   Explicitly strip out `open`, `__import__`, `eval`, `exec`.
    *   Inject strictly necessary tools: the `math` module, `numpy`.
    *   **Semantic State Dictionaries (Overcoming Tensor Opacity):** The AST Sandbox is strictly forbidden from passing raw OpenSpiel float tensors to the LLM's heuristic function, as this destroys white-box interpretability. The Engine must intercept the `state`, parse it using the game's specific rules, and convert it into a human-readable Python dictionary (e.g., `{"current_round": 3, "opponent_history": ["C", "D", "C"]}`). This semantic dictionary is what gets passed to the LLM.
*   **3.2: Dynamic Pydantic Schema Injection (Separation of Logic & Distribution)**
    *   Plan `get_game_schema(game_name)`.
    *   Dynamically generate a Pydantic `BaseModel` requiring an `ExperimentConfig` with `description: str` and `code: str`. 
    *   **Crucial Rule (White-Box):** The `code` must define `evaluate_state(state)` returning an AlphaZero-style tuple `(value_estimate, action_priors)`. The LLM uses readable Python to filter/bias the legal actions (the Support), while OpenSpiel's MCTS computes the exact floating-point mixed probabilities (the Distribution) over that restricted support.
*   **3.3: 1-Step Dry Run Validation**
    *   Plan `dry_run(code_string)`: Initialize a game state. Step through exactly one random trajectory using the AST-evaluated heuristic function.
    *   Catch `RuntimeError`, `NameError`, or `asteval` exceptions.
*   **3.4: Guided Monte Carlo Evaluation Pipeline (Decaying Prior & PSRO)**
    *   **The Decaying Prior:** Inject the LLM's AST-evaluated `evaluate_state(state)` heuristic into the OpenSpiel MCTS solver. Apply a mathematical decay function to the LLM's `value_estimate` as node visit counts increase, ensuring true empirical simulation overrides bad LLM intuition (preventing "Negative Transfer").
    *   **PSRO Meta-Game:** For general-sum games, orchestrate Policy-Space Response Oracles to build an empirical meta-game, bypassing infinite cyclic traps.
    *   **The Abstraction ε-Floor:** Run the solver to convergence and calculate exploitability. If the LLM utilized lossy state abstraction, dynamically accept a higher ε threshold (Bounded Rationality). If exploitability is ≤ ε (e.g. 0.001), flag as `NASH_FOUND`.

## **Phase 4: The Git-Backed Orchestrator**
**Objective:** Route execution, handle the Commit-and-Run loop, and perform rollbacks.
*   **4.1: Code Application (`engine/orchestrator.py`)**
    *   Receive the validated Pydantic model from the LLM.
    *   Overwrite `algorithms.py` entirely with `model.code`.
*   **4.2: The Commit-and-Run Protocol**
    *   Call `git_commit(model.description)`.
    *   Pass the code to Phase 3 (`evaluator.py`).
*   **4.3: The Git Rollback & TSV Logging**
    *   *If New Score < Best Score:*
        *   Append to `results.tsv`: `{hash} \t {score} \t keep \t {description}`.
        *   Update internal `best_score`.
    *   *If New Score >= Best Score (or Dry Run crash):*
        *   Append to `results.tsv`: `{hash} \t {score} \t discard \t {description}`.
        *   Call `git_reset()` to instantly restore `algorithms.py` to the previous commit.

## **Phase 5: LLM Integration (The Ralph Wiggum Loop)**
**Objective:** Adopt the **Ralph Wiggum** philosophy. The LLM is a completely stateless agent that receives the exact same prompt every iteration. It does not converse. It observes the environment (TSV, Git, Code), makes changes, and loops until it outputs a specific promise token.
*   **5.1: API Initialization (`engine/llm.py`)**
    *   Initialize `google.genai.Client()`.
*   **5.2: The Stateless Master Prompt**
    *   *System Instructions:* "You are an autonomous Game Theory Researcher operating in a Ralph Wiggum loop."
    *   *The Promise Clause:* "You will be continually invoked until the exploitability reaches ≤ 0.001. When you mathematically verify this, output exactly `<promise>NASH_FOUND</promise>`. Otherwise, output your updated code."
    *   *Context Dashboard (The Environment):* Inject the TSV Markdown table. This is the LLM's *only* memory of past iterations.
    *   *Meta-Nash Target Prompting (For PSRO Games):* Inject the current empirical Meta-Nash target.
    *   *Instruction:* "Read the environment state. Output a JSON configuration defining the heuristic math code to minimize Exploitability."
*   **5.3: Structured Output Enforcement**
    *   Pass the dynamically generated Pydantic schema (from Step 3.2) to the Gemini API call to guarantee parseable JSON.
*   **5.4: Ralph-Style Error Handling (State-Driven)**
    *   Instead of a conversational "retry" prompt, errors (`asteval` crashes, Pydantic validation) are written directly to `results.tsv` as a `crash` status with the traceback.
    *   The LLM wakes up fresh in the next iteration, reads the TSV, sees its previous commit crashed with a specific traceback, and autonomously self-corrects based on the environment state.

## **Phase 6: End-to-End Main Loop (`main.py`)**
**Objective:** The singular entry point that wires all components into the autonomous infinite loop.
*   **6.1: Component Initialization**
    *   Load TSV, define `best_score`. Instantiate `LLMClient` and `Orchestrator`.
*   **6.2: The Autonomous `while True:` Loop**
    *   Step 1: Fetch TSV Context Dashboard.
    *   Step 2: Generate LLM Config (Phase 5).
    *   Step 3: Overwrite file & Git Commit (Phase 4).
    *   Step 4: Execute Dry Run -> Two-Stage Evaluation (Phase 3).
    *   Step 5: Log to TSV.
    *   Step 6: Git Reset (if discarded).
*   **6.3: Terminal Logging Setup (`rich`)**
    *   Print live, color-coded updates:
        *   `[CYAN] Iteration 45: LLM generating...`
        *   `[YELLOW] Stage 1 Eval: Approx Exploitability = 0.45`
        *   `[RED] Discarded & Reset. (Did not beat 0.3)`
*   **6.4: Ralph Loop Termination & Interruption**
    *   Wrap the `while True:` loop in a `try / except KeyboardInterrupt:`.
    *   On `Ctrl+C`, print a graceful exit summary showing the best TSV entry found so far.
    *   If the LLM outputs `<promise>NASH_FOUND</promise>` (verified by the Engine hitting Exploitability ≤ 0.001), break the Ralph loop automatically and print a success banner.
## **Known Limitations: The Incredible Threat (Subgame Perfection)**
**Note:** As established during the architectural roundtable, this system evaluates policies using standard Nash Equilibrium (NE) Exploitability provided by OpenSpiel. 
It does *not* calculate Subgame Perfect Equilibrium (SPE). This means the LLM may discover policies that rely on "incredible threats" (irrational behaviors in subgames that are never reached during standard evaluation). 
While the Lean proof mathematically guarantees an NE, applying SPE verification would require evaluating exploitability from every possible mid-game node, which is computationally intractable for the V1 Autoresearch loop. We accept this limitation for the prototype to ensure rapid iteration speed.

## **Known Limitations: Computational Intractability & ε-Nash Equilibria**
**Note:** As proved by Daskalakis et al., finding an exact Nash Equilibrium (a fixed point) is computationally intractable (PPAD-complete) for general games, and computers suffer from floating-point arithmetic imprecision. 
While the Lean proof mathematically guarantees an equilibrium at exactly `0.0`, the runtime engine accepts an **ε-Nash Equilibrium** (Exploitability ≤ 0.001) as a successful termination condition. This prevents the autonomous loop from running infinitely due to microscopic floating-point rounding errors when it has practically reached the fixed point.

## **Known Limitations: State Abstraction Bounded Rationality**
**Note:** If the LLM generates lossy state abstractions to shrink the game tree (e.g., grouping $1001 and $9999 as identical states), the resulting policy is mathematically capped in its precision. Exact exploitability will never reach `0.0` in the real, unabstracted game. The engine dynamically raises the $\epsilon$-Nash threshold to accommodate this bounded rationality, accepting a highly interpretable, approximate equilibrium over an intractable exact one.

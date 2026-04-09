# Open Nash Autoresearch

This is an autonomous experiment to discover heuristic functions that minimize Exploitability in game theory environments, eventually reaching an epsilon-Nash Equilibrium (<= 0.001).

## Setup

To set up a new experiment, work with the user to:
1. **Agree on a run tag**: propose a tag based on today's date (e.g., `apr8`).
2. **Create the branch**: `git checkout -b autoresearch/<tag>` from the current branch.
3. **Read the in-scope files**:
   - `algorithms.py` — The only file you modify. It contains the `evaluate_state(state)` heuristic.
   - `engine/evaluator.py` — Contains the evaluation logic, sandbox execution, and OpenSpiel wrappers. Read it for context, but do NOT modify.
   - `evaluate.py` — The command-line script you run to evaluate `algorithms.py`.
4. **Initialize results.tsv**: Create `results.tsv` with just the header row if it doesn't exist (`commit\texploitability\tstatus\tdescription`).

## Experimentation

The game environment is the 100-round Iterated Prisoner's Dilemma. 
Your goal is to edit `algorithms.py` to write a python function `evaluate_state(state)` that minimizes the Exploitability score returned by `evaluate.py`. 

**What you CAN do:**
- Modify `algorithms.py` — this is the only file you edit. You must write standard, multi-line Python. 
- Access the `state` parameter as a pure Python dictionary (e.g., `state["history"]`). 

**What you CANNOT do:**
- Modify `engine/evaluator.py` or `evaluate.py`.
- Use built-in functions like `getattr`, `hasattr`, `eval`, or `exec` in `algorithms.py` (they are strictly forbidden by the sandbox).

**Simplicity criterion**: All else being equal, simpler is better. Removing code and getting equal or better results is a great outcome. A 0.1 improvement that adds massive hacky complexity is not worth it.

## Output format

When you run `python evaluate.py`, it will print either:
`exploitability: 500.0`
OR
`CRASH: AST Dry Run Failed...`

Extract the key metric from the script output.

## Logging results

When an experiment is done, log it to `results.tsv` (tab-separated).
Columns: `commit	exploitability	status	description`
1. git commit hash (short, 7 chars)
2. exploitability achieved (e.g., 500.0) — use `CRASH` for crashes.
3. status: `keep`, `discard`, or `crash`
4. short text description of what this experiment tried (one line, no commas or tabs)

## The experiment loop

LOOP FOREVER:

1. **Tune**: Modify `algorithms.py` with an experimental mathematical heuristic.
2. **Commit**: `git add algorithms.py` and `git commit -m "Experiment: <short description>"`
3. **Evaluate**: Run `python evaluate.py > run.log 2>&1`
4. **Read Results**: Read `run.log`. Extract the `exploitability:` score or the `CRASH:` trace.
5. **Log**: Record the results in `results.tsv`.
6. **Branch Decision**:
   - If the exploitability improved (lower is better), keep the commit! Advance the branch.
   - If it crashed, read the Python stack trace in `run.log`, attempt a fix on the next iteration. Then `git reset --hard HEAD~1` to rewind.
   - If the exploitability is equal or worse, `git reset --hard HEAD~1` to rewind to the previous best commit.

**NEVER STOP**: Once the experiment loop has begun, do NOT pause to ask the human if you should continue. The loop runs indefinitely until the human explicitly interrupts you or you hit an exploitability of <= 0.001.

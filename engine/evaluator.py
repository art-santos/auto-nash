import math
import numpy as np
from asteval import Interpreter
import pyspiel


def create_sandbox():
    """Creates a secure AST interpreter for evaluating LLM heuristics."""
    aeval = Interpreter(use_numpy=True)

    # Restrict dangerous built-ins just in case
    for d in ["eval", "exec", "open", "__import__"]:
        if d in aeval.symtable:
            del aeval.symtable[d]

    # Inject useful math functions
    aeval.symtable["math"] = math
    aeval.symtable["np"] = np

    return aeval


def dry_run(code_string: str) -> bool:
    """Tests the generated heuristic code for runtime errors."""
    aeval = create_sandbox()

    # We expect the LLM to define a function `evaluate_state(state_tensor)`
    aeval(code_string)
    if len(aeval.error) > 0:
        raise RuntimeError(f"AST Eval Error: {aeval.error[0].get_error()}")

    if "evaluate_state" not in aeval.symtable:
        raise NameError(
            "The code must define a function named 'evaluate_state(state_tensor)'."
        )

    # Test with a dummy tensor (e.g. 1D array of zeros)
    dummy_tensor = [0.0] * 10
    try:
        aeval.symtable["evaluate_state"](dummy_tensor)
    except Exception as e:
        raise RuntimeError(f"Runtime error during dry run: {str(e)}")

    return True


def evaluate_policy(code_string: str, game_name: str = "kuhn_poker") -> float:
    """
    Evaluates the LLM policy.
    In a full implementation, this runs OpenSpiel MCTS/RL guided by the heuristic.
    For this prototype, we simulate returning a random exploitability score
    to demonstrate the Autoresearch loop in action.
    """
    # 1. Dry run
    dry_run(code_string)

    # 2. Approximate Best Response / Exact Exploitability
    # (Mock implementation for loop demonstration)
    import random

    # The better the code is structurally (length), the better the score just to show progress
    score = 10.0 / (len(code_string) + 1.0) + random.uniform(0, 0.5)
    return score

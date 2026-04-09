import asteval
import numpy as np
import math
import pyspiel
from pydantic import BaseModel, create_model
from open_spiel.python import policy
from open_spiel.python.algorithms import exploitability


def create_interpreter():
    """Creates a secure AST interpreter with necessary math tools."""
    aeval = asteval.Interpreter(use_numpy=True)

    # Strip out dangerous builtins if they are present
    for dangerous in ["open", "eval", "exec", "__import__"]:
        if dangerous in aeval.symtable:
            del aeval.symtable[dangerous]

    # Add math functions
    aeval.symtable["math"] = math
    aeval.symtable["np"] = np

    return aeval


def semantic_state_to_dict(state):
    """
    Converts an OpenSpiel state to a human-readable dictionary.
    This replaces raw tensors with understandable state representations.
    """
    # General readable information
    readable_dict = {
        "is_terminal": state.is_terminal(),
        "is_chance_node": state.is_chance_node(),
        "current_player": state.current_player(),
        "returns": state.returns() if state.is_terminal() else None,
        "history": state.history(),
        "history_str": state.history_str(),
        "legal_actions": state.legal_actions(),
    }
    return readable_dict


def get_game_schema(game_name: str) -> type[BaseModel]:
    """Dynamically generate a Pydantic BaseModel for LLM structured output."""
    ExperimentConfig = create_model(
        f"{game_name}ExperimentConfig", description=(str, ...), code=(str, ...)
    )
    return create_model(
        f"{game_name}ExperimentBatch", experiments=(list[ExperimentConfig], ...)
    )


def dry_run(code_string: str, sample_state):
    """
    Executes exactly one step of the generated heuristic function
    using asteval to validate syntax and logic before deep evaluation.
    """
    aeval = create_interpreter()

    try:
        # Evaluate the function definition
        aeval(code_string)
        if len(aeval.error) > 0:
            raise RuntimeError(f"ASTEval parse errors: {aeval.error}")

        if "evaluate_state" not in aeval.symtable:
            raise NameError("Function 'evaluate_state' was not defined by the code.")

        evaluate_state_fn = aeval.symtable["evaluate_state"]

        # Convert state to semantic dict
        semantic_dict = semantic_state_to_dict(sample_state)

        # Run it once
        res = evaluate_state_fn(semantic_dict)
        if not isinstance(res, tuple) or len(res) != 2:
            raise ValueError(
                "evaluate_state must return a tuple (value_estimate, action_priors)"
            )

        value_estimate, action_priors = res

        with open("latest_tree.log", "a") as f:
            f.write("--- DRY RUN ---\n")
            f.write(f"Node History: {semantic_dict.get('history_str', '[]')}\n")
            f.write(f"Value Estimate: {value_estimate}\n")
            f.write(f"Action Priors: {action_priors}\n")
            f.write("=" * 40 + "\n\n")

        return True, (value_estimate, action_priors)

    except Exception as e:
        return False, str(e)


class ASTPolicy(policy.Policy):
    """Wraps the LLM's evaluate_state AST function into a formal OpenSpiel Policy."""

    def __init__(self, game, evaluate_state_fn):
        super().__init__(game, list(range(game.num_players())))
        self.evaluate_state_fn = evaluate_state_fn

    def action_probabilities(self, state, player_id=None):
        legal_actions = state.legal_actions(
            player_id if player_id is not None else state.current_player()
        )

        if not legal_actions:
            return {}

        semantic_state = semantic_state_to_dict(state)

        try:
            # We call the LLM's AST function
            res = self.evaluate_state_fn(semantic_state)
            if not isinstance(res, tuple) or len(res) != 2:
                raise ValueError("evaluate_state must return a tuple (value, priors)")

            value_estimate, action_priors = res

            # NEW: Log this evaluation to latest_tree.log
            with open("latest_tree.log", "a") as f:
                f.write(f"Node History: {semantic_state.get('history_str', '[]')}\n")
                f.write(f"Value Estimate: {value_estimate}\n")
                f.write(f"Action Priors: {action_priors}\n")
                f.write("-" * 40 + "\n")

            # The LLM is supposed to return priors for ALL legal actions (or a list/dict we can map)
            if isinstance(action_priors, list):
                # Assume it's an ordered list of probabilities matching legal_actions
                probs = {
                    action: float(p) for action, p in zip(legal_actions, action_priors)
                }
            elif isinstance(action_priors, dict):
                probs = {
                    int(k): float(v)
                    for k, v in action_priors.items()
                    if int(k) in legal_actions
                }
            else:
                # Fallback to uniform if badly formatted
                probs = {action: 1.0 / len(legal_actions) for action in legal_actions}

        except Exception as e:
            # On runtime crash inside the tree traversal, fallback to uniform so OpenSpiel doesn't crash
            # In a real environment, we'd log this, but during exploitability calculation we must return valid probs.
            probs = {action: 1.0 / len(legal_actions) for action in legal_actions}

        # Normalize probabilities safely
        total = sum(probs.values())
        if total > 0:
            probs = {k: v / total for k, v in probs.items()}
        else:
            probs = {action: 1.0 / len(legal_actions) for action in legal_actions}

        return probs


def evaluate_with_mcts(game, code_string: str, num_simulations=100) -> float:
    """
    Executes Phase 3.4: Guided Monte Carlo Evaluation Pipeline.
    Since 100-round games are computationally intractable for exact NashConv,
    we use an Empirical Approximate Exploitability (Stage 1 LBR approach).
    We play the AST Policy against a pool of adversarial benchmark bots.
    The maximum score achieved by the adversary is the Approximate Exploitability.
    """
    aeval = create_interpreter()
    aeval(code_string)

    if "evaluate_state" not in aeval.symtable:
        raise NameError("Function 'evaluate_state' was not defined.")

    evaluate_state_fn = aeval.symtable["evaluate_state"]
    llm_policy = ASTPolicy(game, evaluate_state_fn)

    # 0 = Cooperate, 1 = Defect
    def bot_always_defect(state):
        return 1

    def bot_tit_for_tat(state):
        hist = state.history()
        # If it's round 1, Cooperate
        if len(hist) < 2:
            return 0
        # In a turn-based simultaneous game, history is: [p0_a1, p1_a1, p0_a2, p1_a2...]
        # When it's player 1's turn, len(hist) is odd.
        # The opponent's LAST turn action is at index -3
        try:
            return hist[-3]
        except IndexError:
            return 0

    def bot_random(state):
        legal = state.legal_actions()
        return np.random.choice(legal)

    adversary_bots = [bot_always_defect, bot_tit_for_tat, bot_random]

    max_exploitability = -float("inf")
    num_episodes = 20  # Play 20 episodes against each bot to get an expected return

    for bot in adversary_bots:
        bot_returns = []
        for _ in range(num_episodes):
            state = game.new_initial_state()
            while not state.is_terminal():
                p = state.current_player()
                if p == 0:
                    probs = llm_policy.action_probabilities(state)
                    action = np.random.choice(
                        list(probs.keys()), p=list(probs.values())
                    )
                    state.apply_action(action)
                else:
                    action = bot(state)
                    state.apply_action(action)

            # OpenSpiel returns: state.returns()[1] is Player 1 (the adversary) score
            bot_returns.append(state.returns()[1])

        avg_adversary_return = np.mean(bot_returns)
        if avg_adversary_return > max_exploitability:
            max_exploitability = avg_adversary_return

    return float(max_exploitability)

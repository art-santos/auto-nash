def evaluate_state(state):
    """
    Evaluates a given game state.

    Args:
        state: A pure Python dictionary representing the current game state.
               Use dictionary keys to access data (e.g., state["legal_actions"]).
               Do NOT use object attributes (e.g., state.legal_actions).

    Returns:
        A tuple of (value_estimate, action_priors)
    """
    legal = state["legal_actions"]
    priors = {a: 1.0 / len(legal) for a in legal}
    return (0.0, priors)

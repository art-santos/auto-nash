def evaluate_state(state):
    """
    Evaluates a given game state.
    Strategy: Always Defect (action 1).
    This is the theoretical Nash Equilibrium for finitely repeated Prisoner's Dilemma.
    """
    legal = state.get("legal_actions", [])

    priors = {a: 0.0 for a in legal}
    if 1 in legal:
        priors[1] = 1.0
    elif len(legal) > 0:
        priors[legal[0]] = 1.0

    return (0.0, priors)

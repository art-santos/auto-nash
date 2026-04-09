def evaluate_state(state):
    legal_actions = state["legal_actions"]
    history = state.get("history", [])
    action_priors = {a: 0.0 for a in legal_actions}

    default_action = 'C' if 'C' in legal_actions else (legal_actions[0] if legal_actions else None)
    if default_action is None:
        return (0.0, {})

    if not history:
        # First move, cooperate
        action_priors[default_action] = 1.0
        return (0.0, action_priors)

    N = 5 # Look at last N rounds
    cooperation_score = 0
    total_weight = 0

    # Iterate from most recent to N rounds back
    for i in range(1, min(len(history) + 1, N + 1)):
        # Assign higher weight to more recent actions
        # history[-1] (most recent) gets weight N, history[-N] (least recent in window) gets weight 1
        current_weight = N - i + 1
        
        opponent_action = history[-i][1]
        
        if opponent_action == 'C':
            cooperation_score += current_weight
        
        total_weight += current_weight

    # If no history or very short history, default to cooperation. 
    # This case should be mostly covered by `if not history` and `default_action` logic.
    if total_weight == 0:
        action_priors[default_action] = 1.0
        return (0.0, action_priors)

    cooperation_rate = cooperation_score / total_weight
    
    threshold = 0.6 # If opponent's weighted cooperation rate is above 60%, cooperate.

    if cooperation_rate >= threshold:
        next_action = 'C'
    else:
        next_action = 'D'

    if next_action not in legal_actions:
        next_action = default_action

    action_priors[next_action] = 1.0
    return (0.0, action_priors)
def evaluate_state(state):
    legal_actions = state["legal_actions"]
    history = state.get("history", [])  # Expects history as a list of (my_action, opponent_action) tuples

    action_priors = {a: 0.0 for a in legal_actions}

    if not history:
        # First move or no history available, default to Cooperate
        if 'C' in legal_actions:
            action_priors['C'] = 1.0
        elif legal_actions:
            # Fallback if 'C' isn't a legal action (unlikely for PD)
            action_priors[legal_actions[0]] = 1.0
    else:
        # Get opponent's last move from the most recent history entry
        _, opponent_last_action = history[-1]
        
        if opponent_last_action == 'C':
            # Opponent cooperated, so cooperate
            if 'C' in legal_actions:
                action_priors['C'] = 1.0
            elif legal_actions:
                action_priors[legal_actions[0]] = 1.0 # Fallback
        elif opponent_last_action == 'D':
            # Opponent defected, so defect
            if 'D' in legal_actions:
                action_priors['D'] = 1.0
            elif legal_actions:
                action_priors[legal_actions[0]] = 1.0 # Fallback
        else:
            # Unknown opponent action or unexpected value, default to Cooperate
            if 'C' in legal_actions:
                action_priors['C'] = 1.0
            elif legal_actions:
                action_priors[legal_actions[0]] = 1.0 # Fallback
    
    # Ensure at least one action has a prior if somehow none were set (e.g., empty legal_actions)
    if sum(action_priors.values()) == 0.0 and legal_actions:
        action_priors[legal_actions[0]] = 1.0

    # Value estimate is typically 0.0 for policy-based approaches in symmetric games
    return (0.0, action_priors)
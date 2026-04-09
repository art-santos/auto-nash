def evaluate_state(state):
    legal_actions = state["legal_actions"]
    history = state.get("history", [])
    action_priors = {a: 0.0 for a in legal_actions}
    
    default_action = 'C'
    if 'C' not in legal_actions and legal_actions:
        default_action = legal_actions[0]

    if not history:
        if 'C' in legal_actions:
            action_priors['C'] = 1.0
        else:
            action_priors[default_action] = 1.0
    else:
        opponent_last_action = history[-1][1]
        if opponent_last_action in legal_actions:
            action_priors[opponent_last_action] = 1.0
        else:
            action_priors[default_action] = 1.0
    
    if sum(action_priors.values()) == 0.0 and legal_actions:
        action_priors[legal_actions[0]] = 1.0

    return (0.0, action_priors)
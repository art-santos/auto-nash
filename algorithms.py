def evaluate_state(state):
    legal_actions = state["legal_actions"]
    history = state.get("history", [])
    action_priors = {a: 0.0 for a in legal_actions}
    
    default_action = 'C'
    if 'C' not in legal_actions and legal_actions:
        default_action = legal_actions[0]

    opponent_ever_defected = False
    for round_data in history:
        if round_data[1] == 'D':
            opponent_ever_defected = True
            break
    
    if opponent_ever_defected:
        if 'D' in legal_actions:
            action_priors['D'] = 1.0
        else:
            action_priors[default_action] = 1.0
    else:
        if 'C' in legal_actions:
            action_priors['C'] = 1.0
        else:
            action_priors[default_action] = 1.0
    
    if sum(action_priors.values()) == 0.0 and legal_actions:
        action_priors[legal_actions[0]] = 1.0

    return (0.0, action_priors)
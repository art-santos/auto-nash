def evaluate_state(state):
    legal_actions = state["legal_actions"]
    history = state.get("history", [])

    action_priors = {a: 0.0 for a in legal_actions}
    
    default_action = 'C'
    if 'C' not in legal_actions and legal_actions:
        default_action = legal_actions[0]

    if not history:
        # Initial move: Cooperate
        if 'C' in legal_actions:
            action_priors['C'] = 1.0
        else:
            action_priors[default_action] = 1.0
    else:
        # Parameters for Generalized Tit-for-Tat
        N = 3 # Look back N rounds (changed from 4 based on experimental data)
        K = 2 # Defect if opponent defected K or more times in the last N rounds (changed from 3 based on experimental data)

        opponent_actions_in_window = [
            round_data[1] for round_data in history[-N:]
        ]
        
        defection_count = 0
        for action in opponent_actions_in_window:
            if action == 'D':
                defection_count += 1
        
        should_defect = False
        if defection_count >= K:
            should_defect = True
        
        if should_defect:
            if 'D' in legal_actions:
                action_priors['D'] = 1.0
            else:
                action_priors[default_action] = 1.0
        else:
            if 'C' in legal_actions:
                action_priors['C'] = 1.0
            else:
                action_priors[default_action] = 1.0
    
    # Ensure at least one action has a prior if for some reason none were set
    if sum(action_priors.values()) == 0.0 and legal_actions:
        action_priors[legal_actions[0]] = 1.0

    return (0.0, action_priors)
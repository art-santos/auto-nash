import argparse
import sys
import pyspiel
from engine.evaluator import evaluate_with_mcts, dry_run, create_interpreter

def main():
    parser = argparse.ArgumentParser(description="Evaluate algorithms.py against a game.")
    parser.add_argument("--game", type=str, default="iterated_pd", help="Game to evaluate.")
    args = parser.parse_args()

    game_name = args.game
    if game_name == "iterated_pd":
        actual_game_string = "turn_based_simultaneous_game(game=repeated_game(stage_game=matrix_pd(),num_repetitions=100))"
    else:
        actual_game_string = game_name

    try:
        game = pyspiel.load_game(actual_game_string)
        sample_state = game.new_initial_state()
    except Exception as e:
        print(f"CRASH: Failed to load game {game_name}: {e}")
        sys.exit(1)

    try:
        with open("algorithms.py", "r") as f:
            code_string = f.read()
    except FileNotFoundError:
        print("CRASH: algorithms.py not found.")
        sys.exit(1)

    # 1. Dry Run Validation
    success, result = dry_run(code_string, sample_state)
    if not success:
        print(f"CRASH: AST Dry Run Failed.\n{result}")
        sys.exit(1)

    # 2. Deep Evaluation
    try:
        score = evaluate_with_mcts(game, code_string)
        print(f"exploitability: {score}")
    except Exception as e:
        print(f"CRASH: Evaluation Runtime Error.\n{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

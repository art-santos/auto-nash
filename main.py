import argparse
import os
import sys
import time
from rich.console import Console
from dotenv import load_dotenv

load_dotenv()
import pyspiel

from engine.orchestrator import Orchestrator, get_context_dashboard, ALGORITHMS_FILE
from engine.llm import LLMClient
from engine.evaluator import get_game_schema

console = Console()


def main():
    parser = argparse.ArgumentParser(description="Open Nash Autoresearch Loop")
    parser.add_argument(
        "--game",
        type=str,
        default="kuhn_poker",
        help="The OpenSpiel game to run (e.g., kuhn_poker, matrix_pd, leduc_poker, tic_tac_toe)",
    )
    args = parser.parse_args()

    console.print(
        f"[bold magenta]Initializing Open Nash Autoresearch Loop for '{args.game}' (Ralph Wiggum Mode)...[/bold magenta]"
    )

    if not os.environ.get("GEMINI_API_KEY"):
        console.print(
            "[bold red]Error: GEMINI_API_KEY environment variable is not set.[/bold red]"
        )
        console.print(
            "Please set it before running: export GEMINI_API_KEY='your-api-key'"
        )
        sys.exit(1)

    # 6.1 Component Initialization
    game_name = args.game

    # Alias for the 100-round Iterated Prisoner's Dilemma (Phase 1 Benchmark - Approximate Eval)
    if game_name == "iterated_pd":
        actual_game_string = "turn_based_simultaneous_game(game=repeated_game(stage_game=matrix_pd(),num_repetitions=100))"
    else:
        actual_game_string = game_name

    try:
        game = pyspiel.load_game(actual_game_string)
        sample_state = game.new_initial_state()
    except Exception as e:
        console.print(f"[bold red]Failed to load game {game_name}: {e}[/bold red]")
        sys.exit(1)

    orchestrator = Orchestrator(game, sample_state)
    llm = LLMClient()
    schema = get_game_schema(game_name)

    iteration = 0

    # 6.2 & 6.4 The Autonomous Loop & Interruption Handling
    try:
        while True:
            iteration += 1
            console.print(f"\n[bold cyan]=== Iteration {iteration} ===[/bold cyan]")

            # Step 1: Fetch TSV Context Dashboard
            dashboard = get_context_dashboard()

            # Read current code
            try:
                with open(ALGORITHMS_FILE, "r") as f:
                    current_code = f.read()
            except FileNotFoundError:
                current_code = ""

            # Step 2: Generate LLM Config (Phase 5)
            console.print("[cyan]LLM generating heuristic...[/cyan]")
            try:
                config_batch = llm.generate_heuristic(
                    game_name, dashboard, schema, current_code
                )
            except Exception as e:
                console.print(f"[bold red]LLM Error: {e}[/bold red]")
                # If the API fails (e.g. rate limit), wait briefly before retrying
                time.sleep(5)
                continue

            console.print(
                f"[cyan]Generated a batch of {len(config_batch.experiments)} strategies![/cyan]"
            )

            for idx, config in enumerate(config_batch.experiments):
                console.print(
                    f"\n[bold yellow]--- Evaluating Strategy {idx + 1} / {len(config_batch.experiments)} ---[/bold yellow]"
                )
                console.print(f"[dim]Description: {config.description}[/dim]")

                # 6.4 Ralph Loop Termination
                if "<promise>NASH_FOUND</promise>" in config.description:
                    console.print(
                        "[bold green]🏆 LLM declared <promise>NASH_FOUND</promise>![/bold green]"
                    )
                    if orchestrator.best_score <= 0.001:
                        console.print(
                            f"[bold green]Verified! Exploitability {orchestrator.best_score} <= 0.001. Terminating loop.[/bold green]"
                        )
                        break
                    else:
                        console.print(
                            f"[bold yellow]Warning: LLM claimed NASH_FOUND, but best score is {orchestrator.best_score}. Continuing...[/bold yellow]"
                        )

                # Step 3, 4, 5, 6: Apply, Evaluate, Log, Reset (Phase 4 & 3)
                score, status = orchestrator.apply_and_evaluate(config)

                if status == "keep":
                    console.print(
                        f"[bold green]✅ Kept! New Best Exploitability = {score}[/bold green]"
                    )
                elif status == "discard":
                    console.print(
                        f"[bold yellow]♻️ Discarded & Reset. Exploitability = {score} (Did not beat {orchestrator.best_score})[/bold yellow]"
                    )
                elif status == "crash":
                    console.print(
                        f"[bold red]❌ Crashed & Reset. (See TSV for details)[/bold red]"
                    )

    except KeyboardInterrupt:
        console.print(
            "\n[bold magenta]Ralph Loop Interrupted by User (Ctrl+C).[/bold magenta]"
        )
        console.print(
            f"[bold white]Best Exploitability Found: {orchestrator.best_score}[/bold white]"
        )
        sys.exit(0)


if __name__ == "__main__":
    main()

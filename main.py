import argparse
import os
import sys
import time
import threading
import queue
from rich.console import Console
from dotenv import load_dotenv

load_dotenv()
import pyspiel

from engine.orchestrator import Orchestrator, get_context_dashboard, ALGORITHMS_FILE
from engine.llm import LLMClient

console = Console()

class DummyConfig:
    def __init__(self, description, code):
        self.description = description
        self.code = code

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

    # --- LATENCY HIDING: Async Producer-Consumer Queue ---
    batch_queue = queue.Queue(maxsize=3)
    
    def llm_worker():
        """Background thread pre-fetches LLM generations while main thread computes OpenSpiel"""
        while True:
            dashboard = get_context_dashboard()
            try:
                with open(ALGORITHMS_FILE, "r") as f:
                    current_code = f.read()
            except FileNotFoundError:
                current_code = ""

            console.print("\n[dim cyan]Background Thread: Pre-fetching next batch from LLM API...[/dim cyan]")
            try:
                experiments = llm.generate_heuristic(game_name, dashboard, current_code)
                batch_queue.put(experiments)
            except Exception as e:
                console.print(f"[dim red]Background LLM Error: {e}[/dim red]")
                time.sleep(5)

    # Start the LLM generation thread
    worker_thread = threading.Thread(target=llm_worker, daemon=True)
    worker_thread.start()

    iteration = 0

    try:
        while True:
            iteration += 1
            console.print(f"\n[bold cyan]=== Iteration {iteration} ===[/bold cyan]")
            
            # This line will only block if the background thread is still processing.
            # If the queue has items, it pops instantly, hiding the API latency!
            console.print("[dim cyan]Waiting for queued batch from LLM worker...[/dim cyan]")
            experiments = batch_queue.get()
            
            console.print(f"[cyan]Received a batch of {len(experiments)} strategies![/cyan]")

            for idx, exp_dict in enumerate(experiments):
                console.print(f"\n[bold yellow]--- Evaluating Strategy {idx + 1} / {len(experiments)} ---[/bold yellow]")
                
                config = DummyConfig(exp_dict["description"], exp_dict["code"])

                # 6.4 Ralph Loop Termination
                if "<promise>NASH_FOUND</promise>" in config.description:
                    console.print(
                        "[bold green]🏆 LLM declared <promise>NASH_FOUND</promise>![/bold green]"
                    )
                    if orchestrator.best_score <= 0.001:
                        console.print(
                            f"[bold green]Verified! Exploitability {orchestrator.best_score} <= 0.001. Terminating loop.[/bold green]"
                        )
                        sys.exit(0)
                    else:
                        console.print(
                            f"[bold yellow]Warning: LLM claimed NASH_FOUND, but best score is {orchestrator.best_score}. Continuing...[/bold yellow]"
                        )

                # Step 3, 4, 5, 6: Apply, Evaluate, Log, Reset
                score, status = orchestrator.apply_and_evaluate(config)

                if status == "keep":
                    console.print(
                        f"[bold green]✅ Kept! New Best Exploitability = {score}[/bold green]"
                    )
                elif status == "discard":
                    console.print(
                        f"[bold yellow]♻️ Discarded & Reset. Exploitability = {score} (Best is {orchestrator.best_score})[/bold yellow]"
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

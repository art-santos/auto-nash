import os
import csv
import subprocess

TSV_PATH = "results.tsv"


def init_tsv():
    if not os.path.exists(TSV_PATH):
        with open(TSV_PATH, "w", newline="") as f:
            writer = csv.writer(f, delimiter="\t")
            writer.writerow(["commit_hash", "exploitability", "status", "description"])


def get_context_dashboard() -> str:
    """Returns a Markdown string containing the Top 5 and Recent 10 runs."""
    init_tsv()
    with open(TSV_PATH, "r") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = list(reader)

    if not rows:
        return "No experiments have been run yet. You are at the baseline."

    valid_rows = []
    for r in rows:
        try:
            r["exploitability_val"] = float(r["exploitability"])
            valid_rows.append(r)
        except ValueError:
            pass

    keeps = [r for r in valid_rows if r["status"] == "keep"]
    keeps = sorted(keeps, key=lambda x: x["exploitability_val"])[:5]

    recent = rows[-10:]

    dashboard = "### Top 5 Best Configurations\n"
    dashboard += "| Hash | Exploitability | Description |\n|---|---|---|\n"
    for r in keeps:
        dashboard += (
            f"| {r['commit_hash']} | {r['exploitability']} | {r['description']} |\n"
        )

    dashboard += "\n### 10 Most Recent Experiments\n"
    dashboard += "| Hash | Exploitability | Status | Description |\n|---|---|---|---|\n"
    for r in recent:
        dashboard += f"| {r['commit_hash']} | {r['exploitability']} | {r['status']} | {r['description']} |\n"

    return dashboard


def git_commit(description: str) -> str:
    """Commits algorithms.py and returns the short hash."""
    subprocess.run(["git", "add", "algorithms.py"], check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", f"Experiment: {description}"],
        check=False,
        capture_output=True,
    )

    res = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    return res.stdout.strip()


def git_reset():
    """Resets the repository to the previous commit (HEAD~1)."""
    subprocess.run(
        ["git", "reset", "--hard", "HEAD~1"], check=True, capture_output=True
    )


def append_to_tsv(
    commit_hash: str, exploitability: float, status: str, description: str
):
    init_tsv()
    with open(TSV_PATH, "a", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow([commit_hash, f"{exploitability:.6f}", status, description])

import os
import json
from pydantic import BaseModel, Field
from google import genai


class ExperimentConfig(BaseModel):
    description: str = Field(
        ..., description="A short text description of what this experiment tried."
    )
    code: str = Field(
        ...,
        description="The Python code containing the evaluate_state(state_tensor) function.",
    )


def generate_experiment(dashboard_context: str, current_code: str) -> ExperimentConfig:
    """Uses Gemini to generate the next heuristic function to test."""

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an autonomous Game Theory Researcher.
Your goal is to find a Nash Equilibrium for the game by writing a heuristic pruning function `evaluate_state(state_tensor)` that returns a float score for a given state.

**The Infinite Clause:** NEVER STOP. Do not pause to ask the human. The human might be asleep. The loop runs until interrupted. Iterate infinitely.

### Context Dashboard (Recent & Best Runs)
{dashboard_context}

### Current Code in algorithms.py
```python
{current_code}
```

Analyze the dashboard and the current code. Output a JSON configuration defining the new heuristic math code to minimize Exploitability. Ensure the code is strictly valid Python and only uses basic math/numpy.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": ExperimentConfig,
            "temperature": 0.7,
        },
    )

    return ExperimentConfig.model_validate_json(response.text)

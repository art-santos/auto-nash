import os
import json
from google import genai
from google.genai import types
from pydantic import BaseModel


class LLMClient:
    def __init__(self):
        # Implicitly uses GEMINI_API_KEY from environment
        self.client = genai.Client()
        self.model_name = "gemini-2.5-flash"

    def generate_heuristic(
        self,
        game_name: str,
        context_dashboard: str,
        schema: BaseModel,
        current_code: str,
    ):
        """
        Executes the Ralph Wiggum master prompt and enforces the provided Pydantic schema.
        """
        system_instruction = (
            "You are an autonomous Game Theory Researcher operating in a Ralph Wiggum loop.\n"
            "Your singular goal is to discover a heuristic function that minimizes Exploitability "
            "for the given game, eventually reaching an epsilon-Nash Equilibrium (<= 0.001).\n"
            "You are completely stateless. Your only memory is the Context Dashboard provided below.\n"
            "You do NOT converse. You ONLY output the requested JSON configuration containing "
            "your code and a short description.\n"
            "The loop will continually invoke you until you mathematically verify exploitability <= 0.001. "
            "When that happens, and ONLY then, you must output exactly `<promise>NASH_FOUND</promise>` "
            "somewhere in your response (e.g., in the description field).\n\n"
            "CRITICAL CODING RULES:\n"
            "1. The `code` field MUST contain standard, multi-line Python using standard indentation (\\n and spaces). Do NOT attempt to write single-line code or use semicolons.\n"
            "2. The `state` parameter is a pure Python dictionary, NOT an object. You must access properties using dictionary keys (e.g., `state['history']`, `state['legal_actions']`), NOT object attributes.\n"
            "3. Do NOT use built-in functions like `getattr`, `hasattr`, `eval`, or `exec` as they are strictly forbidden in the sandbox."
        )

        prompt = f"""
### Game Target: {game_name}

{context_dashboard}

### Current algorithms.py Code
```python
{current_code}
```

### Instruction
Read the environment state. If a previous run crashed, fix the error. If a previous run was discarded, 
try a radically different mathematical approach. If a previous run was kept, refine it.
Output a JSON configuration defining the `evaluate_state(state)` math code to minimize Exploitability.
Make sure `evaluate_state` returns a tuple of `(value_estimate, action_priors)`.
"""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=schema,
                temperature=0.7,
            ),
        )

        # Parse the JSON response into the Pydantic schema
        try:
            result_dict = json.loads(response.text)
            validated_model = schema(**result_dict)
            return validated_model
        except Exception as e:
            raise RuntimeError(
                f"LLM output validation failed: {e}\nRaw output: {response.text}"
            )

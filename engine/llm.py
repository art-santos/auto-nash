import os
import re
from google import genai
from google.genai import types

class LLMClient:
    def __init__(self):
        # Implicitly uses GEMINI_API_KEY from environment
        self.client = genai.Client()
        self.model_name = "gemini-2.5-flash"

    def generate_heuristic(self, game_name: str, context_dashboard: str, current_code: str):
        """
        Executes the Ralph Wiggum prompt using RAW MARKDOWN (no JSON/tool-calling latency).
        """
        system_instruction = (
            "You are an autonomous Game Theory Researcher operating in a Ralph Wiggum loop.\n"
            "Your singular goal is to discover a heuristic function that minimizes Exploitability "
            "for the given game, eventually reaching an epsilon-Nash Equilibrium (<= 0.001).\n"
            "You are completely stateless. Your only memory is the Context Dashboard provided below.\n"
            "You do NOT converse. You ONLY output a raw markdown response containing a BATCH of diverse heuristic strategies.\n"
            "The loop will continually invoke you until you mathematically verify exploitability <= 0.001. "
            "When that happens, and ONLY then, you must output exactly `<promise>NASH_FOUND</promise>` "
            "somewhere in your response.\n\n"
            "CRITICAL CODING RULES:\n"
            "1. Output your strategies in markdown python blocks (```python ... ```).\n"
            "2. Each block MUST contain a full `def evaluate_state(state):` function.\n"
            "3. The `state` parameter is a pure Python dictionary. Use dictionary keys (e.g., `state['history']`), NOT object attributes.\n"
            "4. Do NOT use built-in functions like `getattr`, `hasattr`, `eval`, or `exec` as they are strictly forbidden in the sandbox."
        )

        prompt = f"""
### Game Target: {game_name}

{context_dashboard}

### Current algorithms.py Code
```python
{current_code}
```

### Instruction
Output a BATCH of 3 to 5 radically different heuristic strategies to minimize Exploitability.
Make sure each `evaluate_state` returns a tuple of `(value_estimate, action_priors)`.
Format each as:

### Strategy Description
```python
def evaluate_state(state):
    ...
```
"""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7,
            ),
        )

        # Fast Regex Parsing (bypasses JSON schema / tool calling latency entirely)
        raw_text = response.text
        code_blocks = re.findall(r"```python\n(.*?)\n```", raw_text, re.DOTALL)
        
        experiments = []
        for idx, code in enumerate(code_blocks):
            if "def evaluate_state" in code:
                # Basic description extraction
                desc = f"Batch strategy {idx+1}"
                if "<promise>NASH_FOUND</promise>" in raw_text:
                    desc += " <promise>NASH_FOUND</promise>"
                
                experiments.append({
                    "description": desc,
                    "code": code.strip()
                })
                
        if not experiments:
            raise RuntimeError(f"No valid python blocks found in LLM response:\\n{raw_text}")
            
        return experiments

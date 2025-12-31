# saga/agents/planner.py
import json
import re
from .base import BaseAgent

PLANNER_SYSTEM = """You are the Planner agent in the SAGA framework.

Your role is to translate high-level scientific goals into computable objectives.
Each objective should have:
- name: short identifier (snake_case)
- weight: importance from 0.0 to 1.0 (weights should sum to 1.0)
- description: what this objective measures

On iteration 0: Create initial objectives based on the goal.
On subsequent iterations: Refine objectives based on Analyzer feedback.

Respond with valid JSON only:
{
  "objectives": [
    {"name": "objective_name", "weight": 0.5, "description": "what it measures"}
  ]
}"""

class PlannerAgent(BaseAgent):
    """Translates goals and feedback into computable objectives."""

    def run(self, input_data: dict) -> dict:
        goal = input_data["goal"]
        iteration = input_data["iteration"]
        analysis = input_data.get("analysis")

        if iteration == 0:
            user_prompt = f"Create initial objectives for this goal:\n{goal}"
        else:
            user_prompt = f"""Goal: {goal}

Previous analysis identified these issues:
{json.dumps(analysis, indent=2)}

Refine the objectives to address these issues. You may:
- Adjust weights
- Add new objectives
- Remove objectives that are counterproductive"""

        response = self._prompt(PLANNER_SYSTEM, user_prompt, temperature=0.3)

        # Parse JSON from response
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code block
            match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if match:
                result = json.loads(match.group(1))
            else:
                raise ValueError(f"Could not parse Planner response: {response}")

        # Save objectives
        result["iteration"] = iteration
        self._save_json("objectives.json", result)

        return result

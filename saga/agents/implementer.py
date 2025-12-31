# saga/agents/implementer.py
import importlib.util
from pathlib import Path
from .base import BaseAgent

IMPLEMENTER_SYSTEM = """You are the Implementer agent in the SAGA framework.

Your role is to write Python scoring functions for objectives.
Each scorer function must:
- Be named score_{objective_name}
- Take parameters: solution (str), test_cases (list of dicts with 'input' and 'expected')
- Return a float between 0.0 and 1.0

Write clean, working Python code. Include necessary imports at the top.

Respond with ONLY the Python code, no markdown formatting."""

class ImplementerAgent(BaseAgent):
    """Creates executable scoring functions for objectives."""

    def run(self, input_data: dict) -> dict:
        objectives = input_data["objectives"]
        scorers_dir = self.run_dir / "scorers"
        scorers_dir.mkdir(parents=True, exist_ok=True)

        scorers = {}

        for obj in objectives:
            name = obj["name"]
            description = obj["description"]

            user_prompt = f"""Write a scoring function for this objective:

Name: {name}
Description: {description}

The function should be named score_{name} and return a float 0.0-1.0."""

            code = self._prompt(IMPLEMENTER_SYSTEM, user_prompt, temperature=0.2)

            # Clean up code (remove markdown if present)
            code = code.strip()
            if code.startswith("```"):
                lines = code.split("\n")
                code = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

            # Save scorer
            scorer_path = scorers_dir / f"{name}.py"
            scorer_path.write_text(code)

            # Validate scorer
            valid = self._validate_scorer(scorer_path, name)

            scorers[name] = {
                "path": str(scorer_path),
                "valid": valid,
                "weight": obj["weight"]
            }

        result = {"scorers": scorers}
        self._save_json("scorers.json", result)
        return result

    def _validate_scorer(self, path: Path, name: str) -> bool:
        """Check if scorer is importable and callable."""
        try:
            spec = importlib.util.spec_from_file_location(f"scorer_{name}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            func = getattr(module, f"score_{name}", None)
            return callable(func)
        except Exception:
            return False

# saga/agents/optimizer.py
import importlib.util
from pathlib import Path
from .base import BaseAgent

OPTIMIZER_SYSTEM = """You are the Optimizer agent in the SAGA framework.

Your role is to generate variations of a solution (prompt/code).
Given the current solution, create an improved variation.

Strategies:
- Rephrase for clarity
- Add structure (numbered steps, examples)
- Remove ambiguity
- Make more specific
- Adjust tone/format

Respond with ONLY the new solution, no explanation."""

class OptimizerAgent(BaseAgent):
    """Generates and evolves candidate solutions (inner loop)."""

    def run(self, input_data: dict) -> dict:
        initial = input_data["initial_solution"]
        pop_size = input_data.get("population_size", 10)
        scorers = input_data.get("scorers", {})
        test_cases = input_data.get("test_cases", [])

        population = []

        # Generate variations
        for i in range(pop_size):
            if i == 0:
                # Keep original
                solution = initial
            else:
                user_prompt = f"Improve this solution:\n\n{initial}"
                solution = self._prompt(OPTIMIZER_SYSTEM, user_prompt, temperature=0.8)
                solution = solution.strip()

            # Score the solution
            scores = self._score_solution(solution, scorers, test_cases)
            weighted_score = sum(
                scores.get(name, 0) * info["weight"]
                for name, info in scorers.items()
            )

            population.append({
                "solution": solution,
                "scores": scores,
                "weighted_score": weighted_score
            })

        # Sort by weighted score
        population.sort(key=lambda x: x["weighted_score"], reverse=True)

        result = {
            "population": population,
            "best": population[0] if population else None
        }
        self._save_json("solutions.json", result)
        return result

    def _score_solution(self, solution: str, scorers: dict, test_cases: list) -> dict:
        """Run all scorers on a solution."""
        scores = {}

        for name, info in scorers.items():
            if not info.get("valid", False):
                scores[name] = 0.0
                continue

            try:
                path = Path(info["path"])
                spec = importlib.util.spec_from_file_location(f"scorer_{name}", path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                func = getattr(module, f"score_{name}")
                scores[name] = func(solution, test_cases)
            except Exception as e:
                scores[name] = 0.0

        return scores

# saga/agents/analyzer.py
import json
import re
from .base import BaseAgent

ANALYZER_SYSTEM = """You are the Analyzer agent in the SAGA framework.

Your role is to critically evaluate optimization results and identify:
1. Issues: Problems with current solutions or objectives
2. Reward hacking: When high scores don't reflect real quality
3. Recommendations: How to improve objectives for next iteration

Signs of reward hacking:
- Solutions that score well but look wrong/useless
- Exploiting loopholes in scoring functions
- Gaming metrics without achieving the real goal

Respond with valid JSON:
{
  "issues": ["list of identified problems"],
  "recommendations": ["suggestions for Planner"],
  "reward_hacking_detected": true/false,
  "analysis_summary": "brief paragraph summarizing findings"
}"""

class AnalyzerAgent(BaseAgent):
    """Evaluates results and identifies failure modes."""

    def run(self, input_data: dict) -> dict:
        population = input_data["population"]
        objectives = input_data["objectives"]

        # Prepare analysis input
        top_solutions = population[:5]  # Analyze top 5

        stats = self._compute_stats(population)

        user_prompt = f"""Analyze these optimization results:

OBJECTIVES:
{json.dumps(objectives, indent=2)}

TOP SOLUTIONS:
{json.dumps(top_solutions, indent=2)}

POPULATION STATISTICS:
{json.dumps(stats, indent=2)}

Identify any issues, signs of reward hacking, and recommendations."""

        response = self._prompt(ANALYZER_SYSTEM, user_prompt, temperature=0.3)

        # Parse JSON
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if match:
                result = json.loads(match.group(1))
            else:
                result = {
                    "issues": ["Could not parse analyzer response"],
                    "recommendations": [],
                    "reward_hacking_detected": False,
                    "analysis_summary": response
                }

        # Save analysis
        self._save_json("analysis.json", result)

        # Also save human-readable report
        self._save_report(result)

        return result

    def _compute_stats(self, population: list) -> dict:
        """Compute population statistics."""
        if not population:
            return {}

        scores = [p["weighted_score"] for p in population]
        return {
            "population_size": len(population),
            "best_score": max(scores),
            "worst_score": min(scores),
            "avg_score": sum(scores) / len(scores),
            "score_spread": max(scores) - min(scores)
        }

    def _save_report(self, result: dict):
        """Save markdown report."""
        report = f"""# Analysis Report

## Summary
{result.get('analysis_summary', 'No summary available.')}

## Issues Identified
{chr(10).join(f'- {issue}' for issue in result.get('issues', []))}

## Recommendations
{chr(10).join(f'- {rec}' for rec in result.get('recommendations', []))}

## Reward Hacking
{'WARNING: DETECTED' if result.get('reward_hacking_detected') else 'Not detected'}
"""
        (self.run_dir / "analysis.md").write_text(report)

# saga/orchestrator.py
from pathlib import Path
from typing import Callable
from saga.config import SAGAConfig
from saga.llm import create_provider
from saga.agents.planner import PlannerAgent
from saga.agents.implementer import ImplementerAgent
from saga.agents.optimizer import OptimizerAgent
from saga.agents.analyzer import AnalyzerAgent

class SAGAOrchestrator:
    """Main orchestrator for the SAGA bi-level loop."""

    def __init__(
        self,
        config: SAGAConfig,
        goal: str,
        initial_solution: str,
        test_cases: list,
        run_dir: str | Path,
        human_callback: Callable[[str, dict], dict] | None = None
    ):
        self.config = config
        self.mode = config.mode
        self.max_iterations = config.max_iterations
        self.goal = goal
        self.initial_solution = initial_solution
        self.test_cases = test_cases
        self.run_dir = Path(run_dir)
        self.human_callback = human_callback or self._default_human_callback

        # Create run directory
        self.run_dir.mkdir(parents=True, exist_ok=True)

        # Initialize agents with their LLMs
        self.planner = PlannerAgent(
            llm=self._get_llm("planner"),
            run_dir=self.run_dir
        )
        self.implementer = ImplementerAgent(
            llm=self._get_llm("implementer"),
            run_dir=self.run_dir
        )
        self.optimizer = OptimizerAgent(
            llm=self._get_llm("optimizer"),
            run_dir=self.run_dir
        )
        self.analyzer = AnalyzerAgent(
            llm=self._get_llm("analyzer"),
            run_dir=self.run_dir
        )

    def _get_llm(self, agent: str):
        """Get LLM provider for agent."""
        llm_config = self.config.get_llm_config(agent)
        return create_provider(llm_config.provider, llm_config.model)

    def _default_human_callback(self, stage: str, data: dict) -> dict:
        """Default callback that just returns data unchanged."""
        return data

    def _request_human_review(self, stage: str, data: dict) -> dict:
        """Request human review based on mode."""
        reviewed = self.human_callback(stage, data)

        # Save human feedback
        feedback_dir = self.run_dir / "human_feedback"
        feedback_dir.mkdir(exist_ok=True)

        import json
        with open(feedback_dir / f"{stage}.json", "w") as f:
            json.dump({"original": data, "reviewed": reviewed}, f, indent=2)

        return reviewed

    def run(self) -> dict:
        """Execute the SAGA loop."""
        analysis = None
        best_solution = None

        for iteration in range(self.max_iterations):
            print(f"\n=== Iteration {iteration + 1}/{self.max_iterations} ===")

            # OUTER LOOP: Objective Evolution

            # 1. Planner: Define/refine objectives
            print("Running Planner...")
            objectives_result = self.planner.run({
                "goal": self.goal,
                "iteration": iteration,
                "analysis": analysis
            })

            if self.mode == "co-pilot":
                objectives_result = self._request_human_review("planner", objectives_result)

            # 2. Implementer: Create scorers
            print("Running Implementer...")
            scorers_result = self.implementer.run({
                "objectives": objectives_result["objectives"]
            })

            # INNER LOOP: Solution Optimization

            # 3. Optimizer: Generate and score solutions
            print("Running Optimizer...")
            current_solution = best_solution or self.initial_solution
            optimizer_result = self.optimizer.run({
                "initial_solution": current_solution,
                "population_size": self.config.population_size,
                "scorers": scorers_result["scorers"],
                "test_cases": self.test_cases
            })

            best_solution = optimizer_result["best"]["solution"]

            # 4. Analyzer: Evaluate results
            print("Running Analyzer...")
            analysis = self.analyzer.run({
                "population": optimizer_result["population"],
                "objectives": objectives_result["objectives"]
            })

            if self.mode in ["semi-pilot", "co-pilot"]:
                analysis = self._request_human_review("analyzer", analysis)

            # Check for convergence or issues
            if analysis.get("reward_hacking_detected"):
                print("WARNING: Reward hacking detected - objectives will be refined")

            print(f"Best score: {optimizer_result['best']['weighted_score']:.3f}")

        return {
            "best_solution": best_solution,
            "best_score": optimizer_result["best"]["weighted_score"],
            "final_objectives": objectives_result["objectives"],
            "iterations_completed": self.max_iterations
        }

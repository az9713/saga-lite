# tests/test_orchestrator.py
import pytest
import json
from unittest.mock import Mock, patch
from saga.orchestrator import SAGAOrchestrator
from saga.config import SAGAConfig

def test_orchestrator_initialization(tmp_path):
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=3,
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )

    with patch("saga.orchestrator.create_provider") as mock_create:
        mock_create.return_value = Mock()
        orch = SAGAOrchestrator(
            config=config,
            goal="Test goal",
            initial_solution="Test solution",
            test_cases=[],
            run_dir=tmp_path
        )
        assert orch.mode == "autopilot"

def test_orchestrator_single_iteration(tmp_path):
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=1,
        population_size=1,  # Only 1 solution to minimize mock responses needed
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )

    with patch("saga.orchestrator.create_provider") as mock_create:
        mock_llm = Mock()
        mock_llm.complete.side_effect = [
            # Planner response
            json.dumps({"objectives": [{"name": "test", "weight": 1.0, "description": "test"}]}),
            # Implementer response
            "def score_test(solution, test_cases): return 0.5",
            # Analyzer response (optimizer doesn't call LLM for population_size=1 since index 0 keeps original)
            json.dumps({"issues": [], "recommendations": [], "reward_hacking_detected": False})
        ]
        mock_create.return_value = mock_llm

        orch = SAGAOrchestrator(
            config=config,
            goal="Test",
            initial_solution="initial",
            test_cases=[],
            run_dir=tmp_path
        )
        result = orch.run()

        assert "best_solution" in result

# tests/test_integration.py
import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch
from saga.config import SAGAConfig
from saga.orchestrator import SAGAOrchestrator

@pytest.fixture
def mock_llm_responses():
    """Mock responses for a complete SAGA run."""
    return [
        # Iteration 1 - Planner
        json.dumps({
            "objectives": [
                {"name": "accuracy", "weight": 0.7, "description": "Correct classification"},
                {"name": "format", "weight": 0.3, "description": "Single word output"}
            ]
        }),
        # Iteration 1 - Implementer (accuracy)
        """
def score_accuracy(solution: str, test_cases: list) -> float:
    return 0.6
""",
        # Iteration 1 - Implementer (format)
        """
def score_format(solution: str, test_cases: list) -> float:
    return 0.8
""",
        # Iteration 1 - Optimizer variations (4 more since population_size=5, first keeps original)
        "Classify sentiment as positive or negative: {text}",
        "Analyze: {text}. Reply: positive/negative",
        "Is this positive or negative? {text}",
        "Rate sentiment (positive/negative): {text}",
        # Iteration 1 - Analyzer
        json.dumps({
            "issues": ["Accuracy could be improved"],
            "recommendations": ["Add clarity objective"],
            "reward_hacking_detected": False,
            "analysis_summary": "Good start, room for improvement"
        }),
    ]

def test_full_saga_run(tmp_path, mock_llm_responses):
    """Test a complete SAGA optimization run."""
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=1,
        population_size=5,
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )

    with patch("saga.orchestrator.create_provider") as mock_create:
        mock_llm = Mock()
        mock_llm.complete.side_effect = mock_llm_responses
        mock_create.return_value = mock_llm

        orch = SAGAOrchestrator(
            config=config,
            goal="Optimize sentiment classification prompt",
            initial_solution="Classify: {text}",
            test_cases=[{"input": "Great!", "expected": "positive"}],
            run_dir=tmp_path
        )

        result = orch.run()

        # Verify outputs
        assert "best_solution" in result
        assert result["iterations_completed"] == 1
        assert (tmp_path / "objectives.json").exists()
        assert (tmp_path / "scorers").is_dir()
        assert (tmp_path / "solutions.json").exists()
        assert (tmp_path / "analysis.json").exists()


def test_agents_importable():
    """Test that all agents can be imported from the package."""
    from saga.agents import (
        BaseAgent,
        PlannerAgent,
        ImplementerAgent,
        OptimizerAgent,
        AnalyzerAgent,
    )

    assert BaseAgent is not None
    assert PlannerAgent is not None
    assert ImplementerAgent is not None
    assert OptimizerAgent is not None
    assert AnalyzerAgent is not None


def test_llm_providers_importable():
    """Test that all LLM components can be imported."""
    from saga.llm import LLMProvider, Message, create_provider

    assert LLMProvider is not None
    assert Message is not None
    assert create_provider is not None


def test_config_importable():
    """Test that config components can be imported."""
    from saga.config import SAGAConfig, LLMConfig, load_config

    assert SAGAConfig is not None
    assert LLMConfig is not None
    assert load_config is not None

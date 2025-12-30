# tests/test_optimizer.py
import pytest
from unittest.mock import Mock
from saga.agents.optimizer import OptimizerAgent
from saga.llm.base import LLMProvider

def test_optimizer_generates_variations(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.side_effect = [
        "Classify this text as positive or negative. Reply with one word: {text}",
        "Analyze sentiment. Answer 'positive' or 'negative' only: {text}",
        "Is this positive or negative? One word answer: {text}",
    ]

    optimizer = OptimizerAgent(llm=mock_llm, run_dir=tmp_path)
    result = optimizer.run({
        "initial_solution": "Classify: {text}",
        "population_size": 3,
        "scorers": {},
        "test_cases": []
    })

    assert len(result["population"]) == 3

def test_optimizer_scores_solutions(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = "Classify as positive or negative: {text}"

    # Create a simple scorer
    scorers_dir = tmp_path / "scorers"
    scorers_dir.mkdir()
    (scorers_dir / "length.py").write_text("""
def score_length(solution: str, test_cases: list) -> float:
    return min(1.0, 50 / max(len(solution), 1))
""")

    optimizer = OptimizerAgent(llm=mock_llm, run_dir=tmp_path)
    result = optimizer.run({
        "initial_solution": "Classify: {text}",
        "population_size": 1,
        "scorers": {"length": {"path": str(scorers_dir / "length.py"), "weight": 1.0, "valid": True}},
        "test_cases": []
    })

    assert "scores" in result["population"][0]

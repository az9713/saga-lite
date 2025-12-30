# tests/test_implementer.py
import pytest
from unittest.mock import Mock
from saga.agents.implementer import ImplementerAgent
from saga.llm.base import LLMProvider

MOCK_SCORER_CODE = '''
def score_accuracy(solution: str, test_cases: list) -> float:
    """Score based on accuracy on test cases."""
    correct = 0
    for tc in test_cases:
        # Simplified scoring logic
        if tc["expected"] in solution.lower():
            correct += 1
    return correct / len(test_cases) if test_cases else 0.0
'''

def test_implementer_creates_scorers(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = MOCK_SCORER_CODE

    implementer = ImplementerAgent(llm=mock_llm, run_dir=tmp_path)
    result = implementer.run({
        "objectives": [
            {"name": "accuracy", "weight": 0.6, "description": "Correct outputs"}
        ]
    })

    assert "accuracy" in result["scorers"]
    assert (tmp_path / "scorers" / "accuracy.py").exists()

def test_implementer_validates_scorer(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = MOCK_SCORER_CODE

    implementer = ImplementerAgent(llm=mock_llm, run_dir=tmp_path)
    result = implementer.run({
        "objectives": [
            {"name": "accuracy", "weight": 0.6, "description": "Correct outputs"}
        ]
    })

    # Scorer should be importable
    assert result["scorers"]["accuracy"]["valid"] == True

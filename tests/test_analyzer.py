# tests/test_analyzer.py
import pytest
import json
from unittest.mock import Mock
from saga.agents.analyzer import AnalyzerAgent
from saga.llm.base import LLMProvider

def test_analyzer_identifies_issues(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "issues": ["High accuracy but poor edge case handling"],
        "recommendations": ["Add objective for edge case robustness"],
        "reward_hacking_detected": False
    })

    analyzer = AnalyzerAgent(llm=mock_llm, run_dir=tmp_path)
    result = analyzer.run({
        "population": [
            {"solution": "test", "scores": {"accuracy": 0.9, "edge_cases": 0.2}, "weighted_score": 0.7}
        ],
        "objectives": [
            {"name": "accuracy", "weight": 0.8},
            {"name": "edge_cases", "weight": 0.2}
        ]
    })

    assert len(result["issues"]) > 0
    assert "recommendations" in result

def test_analyzer_detects_reward_hacking(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "issues": ["Solutions score high but are not practically useful"],
        "recommendations": ["Add quality constraints"],
        "reward_hacking_detected": True
    })

    analyzer = AnalyzerAgent(llm=mock_llm, run_dir=tmp_path)
    result = analyzer.run({
        "population": [
            {"solution": "x" * 1000, "scores": {"length": 1.0}, "weighted_score": 1.0}
        ],
        "objectives": [{"name": "length", "weight": 1.0}]
    })

    assert result["reward_hacking_detected"] == True

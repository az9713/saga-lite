# tests/test_planner.py
import pytest
import json
from unittest.mock import Mock
from saga.agents.planner import PlannerAgent
from saga.llm.base import LLMProvider

def test_planner_initial_objectives(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "objectives": [
            {"name": "accuracy", "weight": 0.6, "description": "Correct outputs"},
            {"name": "brevity", "weight": 0.4, "description": "Shorter responses"}
        ]
    })

    planner = PlannerAgent(llm=mock_llm, run_dir=tmp_path)
    result = planner.run({
        "goal": "Optimize a classification prompt",
        "iteration": 0,
        "analysis": None
    })

    assert len(result["objectives"]) == 2
    assert result["objectives"][0]["name"] == "accuracy"

def test_planner_refines_objectives(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "objectives": [
            {"name": "accuracy", "weight": 0.5, "description": "Correct outputs"},
            {"name": "edge_cases", "weight": 0.3, "description": "Handle edge cases"},
            {"name": "brevity", "weight": 0.2, "description": "Shorter responses"}
        ]
    })

    planner = PlannerAgent(llm=mock_llm, run_dir=tmp_path)
    result = planner.run({
        "goal": "Optimize a classification prompt",
        "iteration": 1,
        "analysis": {"issues": ["Poor performance on edge cases"]}
    })

    assert len(result["objectives"]) == 3
    assert any(o["name"] == "edge_cases" for o in result["objectives"])

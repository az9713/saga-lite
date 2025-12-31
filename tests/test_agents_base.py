# tests/test_agents_base.py
import pytest
from unittest.mock import Mock
from saga.agents.base import BaseAgent
from saga.llm.base import LLMProvider

def test_base_agent_is_abstract():
    mock_llm = Mock(spec=LLMProvider)
    with pytest.raises(TypeError):
        BaseAgent(llm=mock_llm, run_dir="/tmp/test")

def test_base_agent_subclass():
    class TestAgent(BaseAgent):
        def run(self, input_data: dict) -> dict:
            return {"result": "ok"}

    mock_llm = Mock(spec=LLMProvider)
    agent = TestAgent(llm=mock_llm, run_dir="/tmp/test")
    assert agent.run({}) == {"result": "ok"}

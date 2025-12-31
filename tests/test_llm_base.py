# tests/test_llm_base.py
import pytest
from saga.llm.base import LLMProvider, Message

def test_message_model():
    msg = Message(role="user", content="Hello")
    assert msg.role == "user"
    assert msg.content == "Hello"

def test_provider_is_abstract():
    with pytest.raises(TypeError):
        LLMProvider()

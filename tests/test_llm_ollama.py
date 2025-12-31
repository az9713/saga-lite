# tests/test_llm_ollama.py
import pytest
from unittest.mock import Mock, patch
from saga.llm.ollama import OllamaProvider
from saga.llm.base import Message

def test_ollama_provider_init():
    provider = OllamaProvider(model="llama3")
    assert provider.model == "llama3"

def test_ollama_complete():
    provider = OllamaProvider(model="llama3")

    mock_response = {"message": {"content": "Hello back!"}}

    with patch("ollama.chat", return_value=mock_response):
        messages = [Message(role="user", content="Hello")]
        result = provider.complete(messages)
        assert result == "Hello back!"

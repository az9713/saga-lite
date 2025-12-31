# tests/test_llm_openai.py
import pytest
from unittest.mock import Mock, patch
from saga.llm.openai import OpenAIProvider
from saga.llm.base import Message

def test_openai_provider_init():
    with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
        provider = OpenAIProvider(model="gpt-4o")
        assert provider.model == "gpt-4o"

def test_openai_complete():
    with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
        provider = OpenAIProvider(model="gpt-4o")

        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content="Hello back!"))]

        with patch.object(provider.client.chat.completions, "create", return_value=mock_response):
            messages = [Message(role="user", content="Hello")]
            result = provider.complete(messages)
            assert result == "Hello back!"

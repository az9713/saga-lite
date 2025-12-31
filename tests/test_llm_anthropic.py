# tests/test_llm_anthropic.py
import pytest
from unittest.mock import Mock, patch
from saga.llm.anthropic import AnthropicProvider
from saga.llm.base import Message

def test_anthropic_provider_init():
    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
        provider = AnthropicProvider(model="claude-sonnet-4-20250514")
        assert provider.model == "claude-sonnet-4-20250514"

def test_anthropic_complete():
    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
        provider = AnthropicProvider(model="claude-sonnet-4-20250514")

        mock_response = Mock()
        mock_response.content = [Mock(text="Hello back!")]

        with patch.object(provider.client.messages, "create", return_value=mock_response):
            messages = [Message(role="user", content="Hello")]
            result = provider.complete(messages)
            assert result == "Hello back!"

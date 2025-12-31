# tests/test_llm_factory.py
import pytest
from unittest.mock import patch
from saga.llm import create_provider
from saga.llm.anthropic import AnthropicProvider
from saga.llm.openai import OpenAIProvider

def test_create_anthropic_provider():
    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
        provider = create_provider("anthropic", "claude-sonnet-4-20250514")
        assert isinstance(provider, AnthropicProvider)

def test_create_openai_provider():
    with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
        provider = create_provider("openai", "gpt-4o")
        assert isinstance(provider, OpenAIProvider)

def test_unknown_provider_raises():
    with pytest.raises(ValueError, match="Unknown provider"):
        create_provider("unknown", "model")

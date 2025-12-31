# tests/test_llm_google.py
import pytest
from unittest.mock import Mock, patch
from saga.llm.google import GoogleProvider
from saga.llm.base import Message

def test_google_provider_init():
    with patch.dict("os.environ", {"GOOGLE_API_KEY": "test-key"}):
        with patch("google.generativeai.configure"):
            with patch("google.generativeai.GenerativeModel"):
                provider = GoogleProvider(model="gemini-2.0-flash")
                assert provider.model_name == "gemini-2.0-flash"

def test_google_complete():
    with patch.dict("os.environ", {"GOOGLE_API_KEY": "test-key"}):
        with patch("google.generativeai.configure"):
            mock_model = Mock()
            mock_response = Mock()
            mock_response.text = "Hello back!"
            mock_model.generate_content.return_value = mock_response

            with patch("google.generativeai.GenerativeModel", return_value=mock_model):
                provider = GoogleProvider(model="gemini-2.0-flash")
                messages = [Message(role="user", content="Hello")]
                result = provider.complete(messages)
                assert result == "Hello back!"

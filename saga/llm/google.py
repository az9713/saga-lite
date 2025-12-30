# saga/llm/google.py
import os
import google.generativeai as genai
from .base import LLMProvider, Message

class GoogleProvider(LLMProvider):
    """Google Gemini provider."""

    def __init__(self, model: str = "gemini-2.0-flash"):
        self.model_name = model
        genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
        self.model = genai.GenerativeModel(model)

    def _convert_messages(self, messages: list[Message]) -> list[dict]:
        """Convert to Gemini format."""
        result = []
        for m in messages:
            role = "user" if m.role == "user" else "model"
            result.append({"role": role, "parts": [m.content]})
        return result

    def complete(self, messages: list[Message], temperature: float = 0.7) -> str:
        config = genai.GenerationConfig(temperature=temperature)
        response = self.model.generate_content(
            self._convert_messages(messages),
            generation_config=config
        )
        return response.text

    def complete_with_tools(
        self,
        messages: list[Message],
        tools: list[dict],
        temperature: float = 0.7
    ) -> dict:
        # Gemini tool calling format
        config = genai.GenerationConfig(temperature=temperature)
        response = self.model.generate_content(
            self._convert_messages(messages),
            generation_config=config,
            tools=tools
        )
        return {
            "content": response.text if hasattr(response, "text") else "",
            "tool_calls": []  # Simplified for now
        }

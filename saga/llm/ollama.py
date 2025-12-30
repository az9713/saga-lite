# saga/llm/ollama.py
import os
import ollama
from .base import LLMProvider, Message

class OllamaProvider(LLMProvider):
    """Ollama local model provider."""

    def __init__(self, model: str = "llama3"):
        self.model = model
        self.host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

    def complete(self, messages: list[Message], temperature: float = 0.7) -> str:
        response = ollama.chat(
            model=self.model,
            messages=[{"role": m.role, "content": m.content} for m in messages],
            options={"temperature": temperature}
        )
        return response["message"]["content"]

    def complete_with_tools(
        self,
        messages: list[Message],
        tools: list[dict],
        temperature: float = 0.7
    ) -> dict:
        # Ollama tool calling (limited support)
        response = ollama.chat(
            model=self.model,
            messages=[{"role": m.role, "content": m.content} for m in messages],
            options={"temperature": temperature}
        )
        return {
            "content": response["message"]["content"],
            "tool_calls": []
        }

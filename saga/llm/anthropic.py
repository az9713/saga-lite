# saga/llm/anthropic.py
import os
import anthropic
from .base import LLMProvider, Message

class AnthropicProvider(LLMProvider):
    """Anthropic Claude provider."""

    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        self.model = model
        self.client = anthropic.Anthropic(
            api_key=os.environ.get("ANTHROPIC_API_KEY")
        )

    def complete(self, messages: list[Message], temperature: float = 0.7) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            temperature=temperature,
            messages=[{"role": m.role, "content": m.content} for m in messages]
        )
        return response.content[0].text

    def complete_with_tools(
        self,
        messages: list[Message],
        tools: list[dict],
        temperature: float = 0.7
    ) -> dict:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            temperature=temperature,
            messages=[{"role": m.role, "content": m.content} for m in messages],
            tools=tools
        )
        return {
            "content": response.content[0].text if response.content else "",
            "tool_calls": [
                {"name": block.name, "input": block.input}
                for block in response.content
                if hasattr(block, "name")
            ]
        }

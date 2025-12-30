# saga/llm/openai.py
import os
import openai
from .base import LLMProvider, Message

class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider."""

    def __init__(self, model: str = "gpt-4o"):
        self.model = model
        self.client = openai.OpenAI(
            api_key=os.environ.get("OPENAI_API_KEY")
        )

    def complete(self, messages: list[Message], temperature: float = 0.7) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[{"role": m.role, "content": m.content} for m in messages]
        )
        return response.choices[0].message.content

    def complete_with_tools(
        self,
        messages: list[Message],
        tools: list[dict],
        temperature: float = 0.7
    ) -> dict:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[{"role": m.role, "content": m.content} for m in messages],
            tools=[{"type": "function", "function": t} for t in tools]
        )
        msg = response.choices[0].message
        return {
            "content": msg.content or "",
            "tool_calls": [
                {"name": tc.function.name, "input": tc.function.arguments}
                for tc in (msg.tool_calls or [])
            ]
        }

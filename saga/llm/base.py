# saga/llm/base.py
from abc import ABC, abstractmethod
from pydantic import BaseModel

class Message(BaseModel):
    role: str  # "system", "user", "assistant"
    content: str

class LLMProvider(ABC):
    """Base class for LLM providers."""

    @abstractmethod
    def complete(self, messages: list[Message], temperature: float = 0.7) -> str:
        """Generate completion from messages."""
        pass

    @abstractmethod
    def complete_with_tools(
        self,
        messages: list[Message],
        tools: list[dict],
        temperature: float = 0.7
    ) -> dict:
        """Generate completion with tool calls."""
        pass

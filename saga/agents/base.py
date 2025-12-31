# saga/agents/base.py
from abc import ABC, abstractmethod
from pathlib import Path
from saga.llm.base import LLMProvider, Message

class BaseAgent(ABC):
    """Base class for all SAGA agents."""

    def __init__(self, llm: LLMProvider, run_dir: str | Path):
        self.llm = llm
        self.run_dir = Path(run_dir)

    @abstractmethod
    def run(self, input_data: dict) -> dict:
        """Execute the agent's task."""
        pass

    def _prompt(self, system: str, user: str, temperature: float = 0.7) -> str:
        """Helper to call LLM with system and user messages."""
        messages = [
            Message(role="system", content=system),
            Message(role="user", content=user)
        ]
        return self.llm.complete(messages, temperature=temperature)

    def _save_json(self, filename: str, data: dict):
        """Save JSON to run directory."""
        import json
        path = self.run_dir / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def _load_json(self, filename: str) -> dict:
        """Load JSON from run directory."""
        import json
        with open(self.run_dir / filename) as f:
            return json.load(f)

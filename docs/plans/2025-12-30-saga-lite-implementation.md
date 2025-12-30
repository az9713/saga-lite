# SAGA-Lite Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a multi-agent goal-evolving framework for code/prompt optimization with four agents (Planner, Implementer, Optimizer, Analyzer), configurable LLMs, and three autonomy modes.

**Architecture:** Bi-level loop where outer loop (Analyzer→Planner→Implementer) evolves objectives, inner loop (Optimizer) generates solutions. File-based state persistence in `runs/` directory.

**Tech Stack:** Python 3.11+, anthropic, openai, google-generativeai, ollama, pydantic, pyyaml, pytest

---

## Task 1: Project Setup

**Files:**
- Create: `saga_lite/pyproject.toml`
- Create: `saga_lite/.env.example`
- Create: `saga_lite/README.md`

**Step 1: Create project directory structure**

```bash
mkdir -p saga_lite/saga/{agents,llm,domains,utils}
mkdir -p saga_lite/{tests,examples/prompt_optimization,runs}
```

**Step 2: Write pyproject.toml**

```toml
[project]
name = "saga-lite"
version = "0.1.0"
description = "Multi-agent goal-evolving framework for code/prompt optimization"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "anthropic>=0.40.0",
    "openai>=1.50.0",
    "google-generativeai>=0.8.0",
    "ollama>=0.3.0",
    "pyyaml>=6.0",
    "pydantic>=2.0",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.23.0",
]

[project.scripts]
saga = "saga.cli:main"

[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"
```

**Step 3: Write .env.example**

```bash
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...
OLLAMA_HOST=http://localhost:11434
```

**Step 4: Write minimal README.md**

```markdown
# SAGA-Lite

Multi-agent goal-evolving framework for code/prompt optimization.

## Setup

```bash
pip install -e ".[dev]"
cp .env.example .env
# Edit .env with your API keys
```

## Usage

```bash
saga run examples/prompt_optimization/config.yaml
```
```

**Step 5: Create __init__.py files**

```bash
touch saga_lite/saga/__init__.py
touch saga_lite/saga/agents/__init__.py
touch saga_lite/saga/llm/__init__.py
touch saga_lite/saga/domains/__init__.py
touch saga_lite/saga/utils/__init__.py
touch saga_lite/tests/__init__.py
```

**Step 6: Commit**

```bash
cd saga_lite && git init && git add -A
git commit -m "chore: initial project setup"
```

---

## Task 2: LLM Provider Base Class

**Files:**
- Create: `saga_lite/saga/llm/base.py`
- Test: `saga_lite/tests/test_llm_base.py`

**Step 1: Write the failing test**

```python
# tests/test_llm_base.py
import pytest
from saga.llm.base import LLMProvider, Message

def test_message_model():
    msg = Message(role="user", content="Hello")
    assert msg.role == "user"
    assert msg.content == "Hello"

def test_provider_is_abstract():
    with pytest.raises(TypeError):
        LLMProvider()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_llm_base.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_llm_base.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/llm/base.py tests/test_llm_base.py
git commit -m "feat: add LLM provider base class"
```

---

## Task 3: Anthropic Provider

**Files:**
- Create: `saga_lite/saga/llm/anthropic.py`
- Test: `saga_lite/tests/test_llm_anthropic.py`

**Step 1: Write the failing test**

```python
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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_llm_anthropic.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_llm_anthropic.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/llm/anthropic.py tests/test_llm_anthropic.py
git commit -m "feat: add Anthropic provider"
```

---

## Task 4: OpenAI Provider

**Files:**
- Create: `saga_lite/saga/llm/openai.py`
- Test: `saga_lite/tests/test_llm_openai.py`

**Step 1: Write the failing test**

```python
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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_llm_openai.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_llm_openai.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/llm/openai.py tests/test_llm_openai.py
git commit -m "feat: add OpenAI provider"
```

---

## Task 5: Google Gemini Provider

**Files:**
- Create: `saga_lite/saga/llm/google.py`
- Test: `saga_lite/tests/test_llm_google.py`

**Step 1: Write the failing test**

```python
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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_llm_google.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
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
        history = self._convert_messages(messages[:-1]) if len(messages) > 1 else []
        chat = self.model.start_chat(history=history)
        response = chat.send_message(messages[-1].content, generation_config=config)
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_llm_google.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/llm/google.py tests/test_llm_google.py
git commit -m "feat: add Google Gemini provider"
```

---

## Task 6: Ollama Provider

**Files:**
- Create: `saga_lite/saga/llm/ollama.py`
- Test: `saga_lite/tests/test_llm_ollama.py`

**Step 1: Write the failing test**

```python
# tests/test_llm_ollama.py
import pytest
from unittest.mock import Mock, patch
from saga.llm.ollama import OllamaProvider
from saga.llm.base import Message

def test_ollama_provider_init():
    provider = OllamaProvider(model="llama3")
    assert provider.model == "llama3"

def test_ollama_complete():
    provider = OllamaProvider(model="llama3")

    mock_response = {"message": {"content": "Hello back!"}}

    with patch("ollama.chat", return_value=mock_response):
        messages = [Message(role="user", content="Hello")]
        result = provider.complete(messages)
        assert result == "Hello back!"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_llm_ollama.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_llm_ollama.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/llm/ollama.py tests/test_llm_ollama.py
git commit -m "feat: add Ollama provider"
```

---

## Task 7: LLM Provider Factory

**Files:**
- Create: `saga_lite/saga/llm/factory.py`
- Modify: `saga_lite/saga/llm/__init__.py`
- Test: `saga_lite/tests/test_llm_factory.py`

**Step 1: Write the failing test**

```python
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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_llm_factory.py -v`
Expected: FAIL with "ImportError"

**Step 3: Write minimal implementation**

```python
# saga/llm/factory.py
from .base import LLMProvider
from .anthropic import AnthropicProvider
from .openai import OpenAIProvider
from .google import GoogleProvider
from .ollama import OllamaProvider

def create_provider(provider: str, model: str) -> LLMProvider:
    """Factory function to create LLM providers."""
    providers = {
        "anthropic": AnthropicProvider,
        "openai": OpenAIProvider,
        "google": GoogleProvider,
        "ollama": OllamaProvider,
    }

    if provider not in providers:
        raise ValueError(f"Unknown provider: {provider}. Available: {list(providers.keys())}")

    return providers[provider](model=model)
```

```python
# saga/llm/__init__.py
from .base import LLMProvider, Message
from .factory import create_provider

__all__ = ["LLMProvider", "Message", "create_provider"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_llm_factory.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/llm/factory.py saga/llm/__init__.py tests/test_llm_factory.py
git commit -m "feat: add LLM provider factory"
```

---

## Task 8: Configuration System

**Files:**
- Create: `saga_lite/saga/config.py`
- Test: `saga_lite/tests/test_config.py`

**Step 1: Write the failing test**

```python
# tests/test_config.py
import pytest
from pathlib import Path
from saga.config import SAGAConfig, load_config

def test_config_model():
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=10,
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )
    assert config.mode == "autopilot"
    assert config.max_iterations == 10

def test_config_mode_validation():
    with pytest.raises(ValueError):
        SAGAConfig(
            mode="invalid",
            llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
        )

def test_load_config_from_yaml(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text("""
mode: semi-pilot
max_iterations: 5
llm:
  default:
    provider: anthropic
    model: claude-sonnet-4-20250514
""")
    config = load_config(config_file)
    assert config.mode == "semi-pilot"
    assert config.max_iterations == 5
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_config.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# saga/config.py
from pathlib import Path
from typing import Literal
import yaml
from pydantic import BaseModel, field_validator

class LLMConfig(BaseModel):
    provider: str
    model: str

class SAGAConfig(BaseModel):
    mode: Literal["autopilot", "semi-pilot", "co-pilot"] = "autopilot"
    max_iterations: int = 10
    population_size: int = 10
    llm: dict[str, LLMConfig | dict]

    @field_validator("llm", mode="before")
    @classmethod
    def parse_llm_config(cls, v):
        result = {}
        for key, val in v.items():
            if isinstance(val, dict):
                result[key] = LLMConfig(**val)
            else:
                result[key] = val
        return result

    def get_llm_config(self, agent: str) -> LLMConfig:
        """Get LLM config for agent, falling back to default."""
        agents = self.llm.get("agents", {})
        if agent in agents:
            return agents[agent]
        return self.llm["default"]

def load_config(path: Path) -> SAGAConfig:
    """Load configuration from YAML file."""
    with open(path) as f:
        data = yaml.safe_load(f)
    return SAGAConfig(**data)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_config.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/config.py tests/test_config.py
git commit -m "feat: add configuration system"
```

---

## Task 9: Base Agent Class

**Files:**
- Create: `saga_lite/saga/agents/base.py`
- Test: `saga_lite/tests/test_agents_base.py`

**Step 1: Write the failing test**

```python
# tests/test_agents_base.py
import pytest
from unittest.mock import Mock
from saga.agents.base import BaseAgent
from saga.llm.base import LLMProvider

def test_base_agent_is_abstract():
    mock_llm = Mock(spec=LLMProvider)
    with pytest.raises(TypeError):
        BaseAgent(llm=mock_llm, run_dir="/tmp/test")

def test_base_agent_subclass():
    class TestAgent(BaseAgent):
        def run(self, input_data: dict) -> dict:
            return {"result": "ok"}

    mock_llm = Mock(spec=LLMProvider)
    agent = TestAgent(llm=mock_llm, run_dir="/tmp/test")
    assert agent.run({}) == {"result": "ok"}
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_agents_base.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_agents_base.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/agents/base.py tests/test_agents_base.py
git commit -m "feat: add base agent class"
```

---

## Task 10: Planner Agent

**Files:**
- Create: `saga_lite/saga/agents/planner.py`
- Test: `saga_lite/tests/test_planner.py`

**Step 1: Write the failing test**

```python
# tests/test_planner.py
import pytest
import json
from unittest.mock import Mock
from saga.agents.planner import PlannerAgent
from saga.llm.base import LLMProvider

def test_planner_initial_objectives(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "objectives": [
            {"name": "accuracy", "weight": 0.6, "description": "Correct outputs"},
            {"name": "brevity", "weight": 0.4, "description": "Shorter responses"}
        ]
    })

    planner = PlannerAgent(llm=mock_llm, run_dir=tmp_path)
    result = planner.run({
        "goal": "Optimize a classification prompt",
        "iteration": 0,
        "analysis": None
    })

    assert len(result["objectives"]) == 2
    assert result["objectives"][0]["name"] == "accuracy"

def test_planner_refines_objectives(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "objectives": [
            {"name": "accuracy", "weight": 0.5, "description": "Correct outputs"},
            {"name": "edge_cases", "weight": 0.3, "description": "Handle edge cases"},
            {"name": "brevity", "weight": 0.2, "description": "Shorter responses"}
        ]
    })

    planner = PlannerAgent(llm=mock_llm, run_dir=tmp_path)
    result = planner.run({
        "goal": "Optimize a classification prompt",
        "iteration": 1,
        "analysis": {"issues": ["Poor performance on edge cases"]}
    })

    assert len(result["objectives"]) == 3
    assert any(o["name"] == "edge_cases" for o in result["objectives"])
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_planner.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# saga/agents/planner.py
import json
from .base import BaseAgent

PLANNER_SYSTEM = """You are the Planner agent in the SAGA framework.

Your role is to translate high-level scientific goals into computable objectives.
Each objective should have:
- name: short identifier (snake_case)
- weight: importance from 0.0 to 1.0 (weights should sum to 1.0)
- description: what this objective measures

On iteration 0: Create initial objectives based on the goal.
On subsequent iterations: Refine objectives based on Analyzer feedback.

Respond with valid JSON only:
{
  "objectives": [
    {"name": "objective_name", "weight": 0.5, "description": "what it measures"}
  ]
}"""

class PlannerAgent(BaseAgent):
    """Translates goals and feedback into computable objectives."""

    def run(self, input_data: dict) -> dict:
        goal = input_data["goal"]
        iteration = input_data["iteration"]
        analysis = input_data.get("analysis")

        if iteration == 0:
            user_prompt = f"Create initial objectives for this goal:\n{goal}"
        else:
            user_prompt = f"""Goal: {goal}

Previous analysis identified these issues:
{json.dumps(analysis, indent=2)}

Refine the objectives to address these issues. You may:
- Adjust weights
- Add new objectives
- Remove objectives that are counterproductive"""

        response = self._prompt(PLANNER_SYSTEM, user_prompt, temperature=0.3)

        # Parse JSON from response
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code block
            import re
            match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if match:
                result = json.loads(match.group(1))
            else:
                raise ValueError(f"Could not parse Planner response: {response}")

        # Save objectives
        result["iteration"] = iteration
        self._save_json("objectives.json", result)

        return result
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_planner.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/agents/planner.py tests/test_planner.py
git commit -m "feat: add Planner agent"
```

---

## Task 11: Implementer Agent

**Files:**
- Create: `saga_lite/saga/agents/implementer.py`
- Test: `saga_lite/tests/test_implementer.py`

**Step 1: Write the failing test**

```python
# tests/test_implementer.py
import pytest
from unittest.mock import Mock
from saga.agents.implementer import ImplementerAgent
from saga.llm.base import LLMProvider

MOCK_SCORER_CODE = '''
def score_accuracy(solution: str, test_cases: list) -> float:
    """Score based on accuracy on test cases."""
    correct = 0
    for tc in test_cases:
        # Simplified scoring logic
        if tc["expected"] in solution.lower():
            correct += 1
    return correct / len(test_cases) if test_cases else 0.0
'''

def test_implementer_creates_scorers(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = MOCK_SCORER_CODE

    implementer = ImplementerAgent(llm=mock_llm, run_dir=tmp_path)
    result = implementer.run({
        "objectives": [
            {"name": "accuracy", "weight": 0.6, "description": "Correct outputs"}
        ]
    })

    assert "accuracy" in result["scorers"]
    assert (tmp_path / "scorers" / "accuracy.py").exists()

def test_implementer_validates_scorer(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = MOCK_SCORER_CODE

    implementer = ImplementerAgent(llm=mock_llm, run_dir=tmp_path)
    result = implementer.run({
        "objectives": [
            {"name": "accuracy", "weight": 0.6, "description": "Correct outputs"}
        ]
    })

    # Scorer should be importable
    assert result["scorers"]["accuracy"]["valid"] == True
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_implementer.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# saga/agents/implementer.py
import importlib.util
from pathlib import Path
from .base import BaseAgent

IMPLEMENTER_SYSTEM = """You are the Implementer agent in the SAGA framework.

Your role is to write Python scoring functions for objectives.
Each scorer function must:
- Be named score_{objective_name}
- Take parameters: solution (str), test_cases (list of dicts with 'input' and 'expected')
- Return a float between 0.0 and 1.0

Write clean, working Python code. Include necessary imports at the top.

Respond with ONLY the Python code, no markdown formatting."""

class ImplementerAgent(BaseAgent):
    """Creates executable scoring functions for objectives."""

    def run(self, input_data: dict) -> dict:
        objectives = input_data["objectives"]
        scorers_dir = self.run_dir / "scorers"
        scorers_dir.mkdir(parents=True, exist_ok=True)

        scorers = {}

        for obj in objectives:
            name = obj["name"]
            description = obj["description"]

            user_prompt = f"""Write a scoring function for this objective:

Name: {name}
Description: {description}

The function should be named score_{name} and return a float 0.0-1.0."""

            code = self._prompt(IMPLEMENTER_SYSTEM, user_prompt, temperature=0.2)

            # Clean up code (remove markdown if present)
            code = code.strip()
            if code.startswith("```"):
                lines = code.split("\n")
                code = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

            # Save scorer
            scorer_path = scorers_dir / f"{name}.py"
            scorer_path.write_text(code)

            # Validate scorer
            valid = self._validate_scorer(scorer_path, name)

            scorers[name] = {
                "path": str(scorer_path),
                "valid": valid,
                "weight": obj["weight"]
            }

        result = {"scorers": scorers}
        self._save_json("scorers.json", result)
        return result

    def _validate_scorer(self, path: Path, name: str) -> bool:
        """Check if scorer is importable and callable."""
        try:
            spec = importlib.util.spec_from_file_location(f"scorer_{name}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            func = getattr(module, f"score_{name}", None)
            return callable(func)
        except Exception:
            return False
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_implementer.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/agents/implementer.py tests/test_implementer.py
git commit -m "feat: add Implementer agent"
```

---

## Task 12: Optimizer Agent

**Files:**
- Create: `saga_lite/saga/agents/optimizer.py`
- Test: `saga_lite/tests/test_optimizer.py`

**Step 1: Write the failing test**

```python
# tests/test_optimizer.py
import pytest
from unittest.mock import Mock
from saga.agents.optimizer import OptimizerAgent
from saga.llm.base import LLMProvider

def test_optimizer_generates_variations(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.side_effect = [
        "Classify this text as positive or negative. Reply with one word: {text}",
        "Analyze sentiment. Answer 'positive' or 'negative' only: {text}",
        "Is this positive or negative? One word answer: {text}",
    ]

    optimizer = OptimizerAgent(llm=mock_llm, run_dir=tmp_path)
    result = optimizer.run({
        "initial_solution": "Classify: {text}",
        "population_size": 3,
        "scorers": {},
        "test_cases": []
    })

    assert len(result["population"]) == 3

def test_optimizer_scores_solutions(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = "Classify as positive or negative: {text}"

    # Create a simple scorer
    scorers_dir = tmp_path / "scorers"
    scorers_dir.mkdir()
    (scorers_dir / "length.py").write_text("""
def score_length(solution: str, test_cases: list) -> float:
    return min(1.0, 50 / max(len(solution), 1))
""")

    optimizer = OptimizerAgent(llm=mock_llm, run_dir=tmp_path)
    result = optimizer.run({
        "initial_solution": "Classify: {text}",
        "population_size": 1,
        "scorers": {"length": {"path": str(scorers_dir / "length.py"), "weight": 1.0, "valid": True}},
        "test_cases": []
    })

    assert "scores" in result["population"][0]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_optimizer.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# saga/agents/optimizer.py
import importlib.util
from pathlib import Path
from .base import BaseAgent

OPTIMIZER_SYSTEM = """You are the Optimizer agent in the SAGA framework.

Your role is to generate variations of a solution (prompt/code).
Given the current solution, create an improved variation.

Strategies:
- Rephrase for clarity
- Add structure (numbered steps, examples)
- Remove ambiguity
- Make more specific
- Adjust tone/format

Respond with ONLY the new solution, no explanation."""

class OptimizerAgent(BaseAgent):
    """Generates and evolves candidate solutions (inner loop)."""

    def run(self, input_data: dict) -> dict:
        initial = input_data["initial_solution"]
        pop_size = input_data.get("population_size", 10)
        scorers = input_data.get("scorers", {})
        test_cases = input_data.get("test_cases", [])

        population = []

        # Generate variations
        for i in range(pop_size):
            if i == 0:
                # Keep original
                solution = initial
            else:
                user_prompt = f"Improve this solution:\n\n{initial}"
                solution = self._prompt(OPTIMIZER_SYSTEM, user_prompt, temperature=0.8)
                solution = solution.strip()

            # Score the solution
            scores = self._score_solution(solution, scorers, test_cases)
            weighted_score = sum(
                scores.get(name, 0) * info["weight"]
                for name, info in scorers.items()
            )

            population.append({
                "solution": solution,
                "scores": scores,
                "weighted_score": weighted_score
            })

        # Sort by weighted score
        population.sort(key=lambda x: x["weighted_score"], reverse=True)

        result = {
            "population": population,
            "best": population[0] if population else None
        }
        self._save_json("solutions.json", result)
        return result

    def _score_solution(self, solution: str, scorers: dict, test_cases: list) -> dict:
        """Run all scorers on a solution."""
        scores = {}

        for name, info in scorers.items():
            if not info.get("valid", False):
                scores[name] = 0.0
                continue

            try:
                path = Path(info["path"])
                spec = importlib.util.spec_from_file_location(f"scorer_{name}", path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                func = getattr(module, f"score_{name}")
                scores[name] = func(solution, test_cases)
            except Exception as e:
                scores[name] = 0.0

        return scores
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_optimizer.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/agents/optimizer.py tests/test_optimizer.py
git commit -m "feat: add Optimizer agent"
```

---

## Task 13: Analyzer Agent

**Files:**
- Create: `saga_lite/saga/agents/analyzer.py`
- Test: `saga_lite/tests/test_analyzer.py`

**Step 1: Write the failing test**

```python
# tests/test_analyzer.py
import pytest
import json
from unittest.mock import Mock
from saga.agents.analyzer import AnalyzerAgent
from saga.llm.base import LLMProvider

def test_analyzer_identifies_issues(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "issues": ["High accuracy but poor edge case handling"],
        "recommendations": ["Add objective for edge case robustness"],
        "reward_hacking_detected": False
    })

    analyzer = AnalyzerAgent(llm=mock_llm, run_dir=tmp_path)
    result = analyzer.run({
        "population": [
            {"solution": "test", "scores": {"accuracy": 0.9, "edge_cases": 0.2}, "weighted_score": 0.7}
        ],
        "objectives": [
            {"name": "accuracy", "weight": 0.8},
            {"name": "edge_cases", "weight": 0.2}
        ]
    })

    assert len(result["issues"]) > 0
    assert "recommendations" in result

def test_analyzer_detects_reward_hacking(tmp_path):
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.complete.return_value = json.dumps({
        "issues": ["Solutions score high but are not practically useful"],
        "recommendations": ["Add quality constraints"],
        "reward_hacking_detected": True
    })

    analyzer = AnalyzerAgent(llm=mock_llm, run_dir=tmp_path)
    result = analyzer.run({
        "population": [
            {"solution": "x" * 1000, "scores": {"length": 1.0}, "weighted_score": 1.0}
        ],
        "objectives": [{"name": "length", "weight": 1.0}]
    })

    assert result["reward_hacking_detected"] == True
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_analyzer.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# saga/agents/analyzer.py
import json
from .base import BaseAgent

ANALYZER_SYSTEM = """You are the Analyzer agent in the SAGA framework.

Your role is to critically evaluate optimization results and identify:
1. Issues: Problems with current solutions or objectives
2. Reward hacking: When high scores don't reflect real quality
3. Recommendations: How to improve objectives for next iteration

Signs of reward hacking:
- Solutions that score well but look wrong/useless
- Exploiting loopholes in scoring functions
- Gaming metrics without achieving the real goal

Respond with valid JSON:
{
  "issues": ["list of identified problems"],
  "recommendations": ["suggestions for Planner"],
  "reward_hacking_detected": true/false,
  "analysis_summary": "brief paragraph summarizing findings"
}"""

class AnalyzerAgent(BaseAgent):
    """Evaluates results and identifies failure modes."""

    def run(self, input_data: dict) -> dict:
        population = input_data["population"]
        objectives = input_data["objectives"]

        # Prepare analysis input
        top_solutions = population[:5]  # Analyze top 5

        stats = self._compute_stats(population)

        user_prompt = f"""Analyze these optimization results:

OBJECTIVES:
{json.dumps(objectives, indent=2)}

TOP SOLUTIONS:
{json.dumps(top_solutions, indent=2)}

POPULATION STATISTICS:
{json.dumps(stats, indent=2)}

Identify any issues, signs of reward hacking, and recommendations."""

        response = self._prompt(ANALYZER_SYSTEM, user_prompt, temperature=0.3)

        # Parse JSON
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            import re
            match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if match:
                result = json.loads(match.group(1))
            else:
                result = {
                    "issues": ["Could not parse analyzer response"],
                    "recommendations": [],
                    "reward_hacking_detected": False,
                    "analysis_summary": response
                }

        # Save analysis
        self._save_json("analysis.json", result)

        # Also save human-readable report
        self._save_report(result)

        return result

    def _compute_stats(self, population: list) -> dict:
        """Compute population statistics."""
        if not population:
            return {}

        scores = [p["weighted_score"] for p in population]
        return {
            "population_size": len(population),
            "best_score": max(scores),
            "worst_score": min(scores),
            "avg_score": sum(scores) / len(scores),
            "score_spread": max(scores) - min(scores)
        }

    def _save_report(self, result: dict):
        """Save markdown report."""
        report = f"""# Analysis Report

## Summary
{result.get('analysis_summary', 'No summary available.')}

## Issues Identified
{chr(10).join(f'- {issue}' for issue in result.get('issues', []))}

## Recommendations
{chr(10).join(f'- {rec}' for rec in result.get('recommendations', []))}

## Reward Hacking
{'⚠️ DETECTED' if result.get('reward_hacking_detected') else '✓ Not detected'}
"""
        (self.run_dir / "analysis.md").write_text(report)
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_analyzer.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/agents/analyzer.py tests/test_analyzer.py
git commit -m "feat: add Analyzer agent"
```

---

## Task 14: Orchestrator

**Files:**
- Create: `saga_lite/saga/orchestrator.py`
- Test: `saga_lite/tests/test_orchestrator.py`

**Step 1: Write the failing test**

```python
# tests/test_orchestrator.py
import pytest
import json
from unittest.mock import Mock, patch
from saga.orchestrator import SAGAOrchestrator
from saga.config import SAGAConfig

def test_orchestrator_initialization(tmp_path):
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=3,
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )

    with patch("saga.orchestrator.create_provider") as mock_create:
        mock_create.return_value = Mock()
        orch = SAGAOrchestrator(
            config=config,
            goal="Test goal",
            initial_solution="Test solution",
            test_cases=[],
            run_dir=tmp_path
        )
        assert orch.mode == "autopilot"

def test_orchestrator_single_iteration(tmp_path):
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=1,
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )

    with patch("saga.orchestrator.create_provider") as mock_create:
        mock_llm = Mock()
        mock_llm.complete.side_effect = [
            # Planner response
            json.dumps({"objectives": [{"name": "test", "weight": 1.0, "description": "test"}]}),
            # Implementer response
            "def score_test(solution, test_cases): return 0.5",
            # Optimizer responses
            "improved solution",
            # Analyzer response
            json.dumps({"issues": [], "recommendations": [], "reward_hacking_detected": False})
        ]
        mock_create.return_value = mock_llm

        orch = SAGAOrchestrator(
            config=config,
            goal="Test",
            initial_solution="initial",
            test_cases=[],
            run_dir=tmp_path
        )
        result = orch.run()

        assert "best_solution" in result
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_orchestrator.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# saga/orchestrator.py
from pathlib import Path
from typing import Callable
from saga.config import SAGAConfig
from saga.llm import create_provider
from saga.agents.planner import PlannerAgent
from saga.agents.implementer import ImplementerAgent
from saga.agents.optimizer import OptimizerAgent
from saga.agents.analyzer import AnalyzerAgent

class SAGAOrchestrator:
    """Main orchestrator for the SAGA bi-level loop."""

    def __init__(
        self,
        config: SAGAConfig,
        goal: str,
        initial_solution: str,
        test_cases: list,
        run_dir: str | Path,
        human_callback: Callable[[str, dict], dict] | None = None
    ):
        self.config = config
        self.mode = config.mode
        self.max_iterations = config.max_iterations
        self.goal = goal
        self.initial_solution = initial_solution
        self.test_cases = test_cases
        self.run_dir = Path(run_dir)
        self.human_callback = human_callback or self._default_human_callback

        # Create run directory
        self.run_dir.mkdir(parents=True, exist_ok=True)

        # Initialize agents with their LLMs
        self.planner = PlannerAgent(
            llm=self._get_llm("planner"),
            run_dir=self.run_dir
        )
        self.implementer = ImplementerAgent(
            llm=self._get_llm("implementer"),
            run_dir=self.run_dir
        )
        self.optimizer = OptimizerAgent(
            llm=self._get_llm("optimizer"),
            run_dir=self.run_dir
        )
        self.analyzer = AnalyzerAgent(
            llm=self._get_llm("analyzer"),
            run_dir=self.run_dir
        )

    def _get_llm(self, agent: str):
        """Get LLM provider for agent."""
        llm_config = self.config.get_llm_config(agent)
        return create_provider(llm_config.provider, llm_config.model)

    def _default_human_callback(self, stage: str, data: dict) -> dict:
        """Default callback that just returns data unchanged."""
        return data

    def _request_human_review(self, stage: str, data: dict) -> dict:
        """Request human review based on mode."""
        reviewed = self.human_callback(stage, data)

        # Save human feedback
        feedback_dir = self.run_dir / "human_feedback"
        feedback_dir.mkdir(exist_ok=True)

        import json
        with open(feedback_dir / f"{stage}.json", "w") as f:
            json.dump({"original": data, "reviewed": reviewed}, f, indent=2)

        return reviewed

    def run(self) -> dict:
        """Execute the SAGA loop."""
        analysis = None
        best_solution = None

        for iteration in range(self.max_iterations):
            print(f"\n=== Iteration {iteration + 1}/{self.max_iterations} ===")

            # OUTER LOOP: Objective Evolution

            # 1. Planner: Define/refine objectives
            print("Running Planner...")
            objectives_result = self.planner.run({
                "goal": self.goal,
                "iteration": iteration,
                "analysis": analysis
            })

            if self.mode == "co-pilot":
                objectives_result = self._request_human_review("planner", objectives_result)

            # 2. Implementer: Create scorers
            print("Running Implementer...")
            scorers_result = self.implementer.run({
                "objectives": objectives_result["objectives"]
            })

            # INNER LOOP: Solution Optimization

            # 3. Optimizer: Generate and score solutions
            print("Running Optimizer...")
            current_solution = best_solution or self.initial_solution
            optimizer_result = self.optimizer.run({
                "initial_solution": current_solution,
                "population_size": self.config.population_size,
                "scorers": scorers_result["scorers"],
                "test_cases": self.test_cases
            })

            best_solution = optimizer_result["best"]["solution"]

            # 4. Analyzer: Evaluate results
            print("Running Analyzer...")
            analysis = self.analyzer.run({
                "population": optimizer_result["population"],
                "objectives": objectives_result["objectives"]
            })

            if self.mode in ["semi-pilot", "co-pilot"]:
                analysis = self._request_human_review("analyzer", analysis)

            # Check for convergence or issues
            if analysis.get("reward_hacking_detected"):
                print("⚠️  Reward hacking detected - objectives will be refined")

            print(f"Best score: {optimizer_result['best']['weighted_score']:.3f}")

        return {
            "best_solution": best_solution,
            "best_score": optimizer_result["best"]["weighted_score"],
            "final_objectives": objectives_result["objectives"],
            "iterations_completed": self.max_iterations
        }
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_orchestrator.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add saga/orchestrator.py tests/test_orchestrator.py
git commit -m "feat: add SAGA orchestrator"
```

---

## Task 15: CLI Entry Point

**Files:**
- Create: `saga_lite/saga/cli.py`
- Create: `saga_lite/examples/prompt_optimization/config.yaml`
- Create: `saga_lite/examples/prompt_optimization/task.yaml`

**Step 1: Write CLI**

```python
# saga/cli.py
import argparse
from pathlib import Path
from datetime import datetime
import yaml
from dotenv import load_dotenv

from saga.config import load_config
from saga.orchestrator import SAGAOrchestrator

def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="SAGA-Lite: Goal-evolving optimization")
    parser.add_argument("command", choices=["run"], help="Command to execute")
    parser.add_argument("config", type=Path, help="Path to config.yaml")
    parser.add_argument("--task", type=Path, help="Path to task.yaml")
    parser.add_argument("--run-dir", type=Path, help="Output directory for this run")

    args = parser.parse_args()

    if args.command == "run":
        run_saga(args)

def run_saga(args):
    # Load config
    config = load_config(args.config)

    # Load task
    task_path = args.task or args.config.parent / "task.yaml"
    with open(task_path) as f:
        task = yaml.safe_load(f)

    # Create run directory
    run_dir = args.run_dir or Path(f"runs/run_{datetime.now().strftime('%Y%m%d_%H%M%S')}")

    # Human callback for interactive modes
    def human_callback(stage: str, data: dict) -> dict:
        if config.mode == "autopilot":
            return data

        print(f"\n{'='*50}")
        print(f"HUMAN REVIEW REQUIRED: {stage.upper()}")
        print(f"{'='*50}")

        import json
        print(json.dumps(data, indent=2))

        response = input("\nApprove? (y/n/edit): ").strip().lower()
        if response == "y":
            return data
        elif response == "edit":
            print("Edit the JSON (paste and press Ctrl+D):")
            import sys
            edited = sys.stdin.read()
            return json.loads(edited)
        else:
            print("Rejected - using original")
            return data

    # Run SAGA
    orchestrator = SAGAOrchestrator(
        config=config,
        goal=task["goal"],
        initial_solution=task["initial_solution"],
        test_cases=task.get("test_cases", []),
        run_dir=run_dir,
        human_callback=human_callback
    )

    result = orchestrator.run()

    print(f"\n{'='*50}")
    print("SAGA COMPLETE")
    print(f"{'='*50}")
    print(f"Best solution:\n{result['best_solution']}")
    print(f"\nScore: {result['best_score']:.3f}")
    print(f"Run directory: {run_dir}")

if __name__ == "__main__":
    main()
```

**Step 2: Write example config**

```yaml
# examples/prompt_optimization/config.yaml
mode: autopilot
max_iterations: 3
population_size: 5

llm:
  default:
    provider: anthropic
    model: claude-sonnet-4-20250514
```

**Step 3: Write example task**

```yaml
# examples/prompt_optimization/task.yaml
goal: |
  Optimize a prompt for classifying customer feedback as positive or negative.
  The prompt should be clear, handle edge cases, and produce consistent single-word outputs.

initial_solution: "Classify this text as positive or negative: {text}"

test_cases:
  - input: "Great product, love it!"
    expected: "positive"
  - input: "Terrible, waste of money"
    expected: "negative"
  - input: "It's okay I guess"
    expected: "negative"
  - input: "Not bad, not great either"
    expected: "negative"
  - input: "Exceeded my expectations!"
    expected: "positive"
```

**Step 4: Commit**

```bash
git add saga/cli.py examples/
git commit -m "feat: add CLI and example task"
```

---

## Task 16: Final Integration Test

**Files:**
- Modify: `saga_lite/saga/agents/__init__.py`
- Test: `saga_lite/tests/test_integration.py`

**Step 1: Update agents __init__.py**

```python
# saga/agents/__init__.py
from .base import BaseAgent
from .planner import PlannerAgent
from .implementer import ImplementerAgent
from .optimizer import OptimizerAgent
from .analyzer import AnalyzerAgent

__all__ = [
    "BaseAgent",
    "PlannerAgent",
    "ImplementerAgent",
    "OptimizerAgent",
    "AnalyzerAgent",
]
```

**Step 2: Write integration test**

```python
# tests/test_integration.py
import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch
from saga.config import SAGAConfig
from saga.orchestrator import SAGAOrchestrator

@pytest.fixture
def mock_llm_responses():
    """Mock responses for a complete SAGA run."""
    return [
        # Iteration 1 - Planner
        json.dumps({
            "objectives": [
                {"name": "accuracy", "weight": 0.7, "description": "Correct classification"},
                {"name": "format", "weight": 0.3, "description": "Single word output"}
            ]
        }),
        # Iteration 1 - Implementer (accuracy)
        """
def score_accuracy(solution: str, test_cases: list) -> float:
    return 0.6
""",
        # Iteration 1 - Implementer (format)
        """
def score_format(solution: str, test_cases: list) -> float:
    return 0.8
""",
        # Iteration 1 - Optimizer variations
        "Classify sentiment as positive or negative: {text}",
        "Analyze: {text}. Reply: positive/negative",
        "Is this positive or negative? {text}",
        "Rate sentiment (positive/negative): {text}",
        "Sentiment: {text} -> ",
        # Iteration 1 - Analyzer
        json.dumps({
            "issues": ["Accuracy could be improved"],
            "recommendations": ["Add clarity objective"],
            "reward_hacking_detected": False,
            "analysis_summary": "Good start, room for improvement"
        }),
    ]

def test_full_saga_run(tmp_path, mock_llm_responses):
    """Test a complete SAGA optimization run."""
    config = SAGAConfig(
        mode="autopilot",
        max_iterations=1,
        population_size=5,
        llm={"default": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}}
    )

    with patch("saga.orchestrator.create_provider") as mock_create:
        mock_llm = Mock()
        mock_llm.complete.side_effect = mock_llm_responses
        mock_create.return_value = mock_llm

        orch = SAGAOrchestrator(
            config=config,
            goal="Optimize sentiment classification prompt",
            initial_solution="Classify: {text}",
            test_cases=[{"input": "Great!", "expected": "positive"}],
            run_dir=tmp_path
        )

        result = orch.run()

        # Verify outputs
        assert "best_solution" in result
        assert result["iterations_completed"] == 1
        assert (tmp_path / "objectives.json").exists()
        assert (tmp_path / "scorers").is_dir()
        assert (tmp_path / "solutions.json").exists()
        assert (tmp_path / "analysis.json").exists()
```

**Step 3: Run all tests**

Run: `pytest tests/ -v`
Expected: All tests PASS

**Step 4: Final commit**

```bash
git add -A
git commit -m "feat: complete SAGA-Lite implementation"
```

---

## Summary

**Total Tasks:** 16
**Estimated Files:** ~25 Python files
**Key Components:**
- LLM Providers (4): Anthropic, OpenAI, Google, Ollama
- Agents (4): Planner, Implementer, Optimizer, Analyzer
- Core: Config, Orchestrator, CLI
- Tests for each component

**Run with:**
```bash
cd saga_lite
pip install -e ".[dev]"
saga run examples/prompt_optimization/config.yaml
```

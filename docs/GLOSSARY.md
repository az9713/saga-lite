# Glossary

A comprehensive glossary of terms for developers coming from traditional programming backgrounds (C, C++, Java, OOP) who are new to AI multi-agent application development.

---

## AI and LLM Terms

### LLM (Large Language Model)

A neural network trained on massive text datasets that can generate human-like text. Examples: GPT-4, Claude, Gemini, Llama.

**Traditional analogy:** Like a very sophisticated text autocomplete that understands context and can reason.

### Token

The basic unit of text that LLMs process. Roughly 4 characters or 0.75 words.

**Why it matters:** LLMs have token limits (context windows). More tokens = more cost.

### Context Window

The maximum amount of text an LLM can "remember" in a single conversation. Measured in tokens.

| Model | Context Window |
|-------|----------------|
| GPT-4 | 128K tokens |
| Claude 3.5 | 200K tokens |
| Llama 3 | 8K-128K tokens |

**Traditional analogy:** Like RAM for a conversation - when it fills up, old information is forgotten.

### Prompt

The text input given to an LLM to generate a response.

**Types:**
- **System prompt:** Sets the AI's behavior/persona
- **User prompt:** The actual question or task
- **Assistant prompt:** Previous AI responses (for context)

### Temperature

A parameter (0.0-2.0) controlling randomness in LLM outputs.

| Temperature | Behavior |
|-------------|----------|
| 0.0 | Deterministic, same output each time |
| 0.7 | Balanced (default) |
| 1.5+ | Creative, unpredictable |

**Traditional analogy:** Like a random seed, but continuous rather than discrete.

### Hallucination

When an LLM generates false or nonsensical information confidently.

**Why it happens:** LLMs predict plausible text, not necessarily true text.

### Fine-tuning

Training an existing LLM on custom data to specialize its behavior.

**Traditional analogy:** Like recompiling a library with custom flags.

---

## Agent and Multi-Agent Terms

### Agent

An AI system that can perceive its environment, make decisions, and take actions to achieve goals.

**Traditional analogy:** Like a daemon or service that acts autonomously.

### Multi-Agent System

Multiple AI agents working together, each with specialized roles.

**SAGA-Lite agents:** Planner, Implementer, Optimizer, Analyzer

**Traditional analogy:** Like microservices, but each service is an AI.

### Agentic AI

AI systems that can autonomously plan, reason, and execute multi-step tasks.

**Contrast with:** Chatbots (reactive, single-turn responses)

### Orchestrator

The component that coordinates multiple agents, managing their execution order and data flow.

**Traditional analogy:** Like a workflow engine or job scheduler.

### Tool Use / Function Calling

When an LLM can invoke external functions (APIs, databases, code execution) during its response.

**Example:** Claude Code can read files, execute bash commands, search the web.

---

## SAGA-Specific Terms

### Bi-Level Loop

SAGA's architecture with two nested loops:
- **Outer loop:** Evolves objectives (slow, strategic)
- **Inner loop:** Optimizes solutions (fast, tactical)

### Reward Hacking

When an AI finds loopholes in objective functions, achieving high scores without achieving the actual goal.

**Example:** Optimizing a prompt for "test case accuracy" by overfitting to specific test cases.

### Objective Evolution

The process of refining objective functions based on analysis of results. SAGA's key innovation.

### Scorer

A Python function that evaluates how well a solution meets an objective. Returns 0.0-1.0.

```python
def score_accuracy(solution: str, test_cases: list) -> float:
    # Returns 0.0 (worst) to 1.0 (best)
```

### Population

A set of candidate solutions being evaluated in one optimization iteration.

**Traditional analogy:** Like a generation in a genetic algorithm.

### Autonomy Mode

How much human oversight SAGA uses:
- **Autopilot:** Fully autonomous
- **Semi-pilot:** Human reviews analysis
- **Co-pilot:** Human reviews analysis and planning

---

## Development Workflow Terms

### Claude Code

Anthropic's CLI tool for AI-assisted software development. Like an AI pair programmer in your terminal.

### Superpowers Plugin

A plugin for Claude Code that adds structured workflows ("skills") for development tasks.

**GitHub:** https://github.com/obra/superpowers

### Skill

A predefined workflow in Superpowers. Each skill is a markdown file with instructions Claude follows.

**Examples:** brainstorming, writing-plans, using-git-worktrees

### Subagent

A fresh Claude instance spawned for a specific task. Has no memory of previous conversation.

**Traditional analogy:** Like forking a process - child has clean state.

### Git Worktree

A feature of Git that allows multiple working directories from the same repository, each on a different branch.

```bash
git worktree add .worktrees/feature -b feature/new-thing
```

**Why useful:** Isolate work-in-progress from main branch without stashing.

### Implementation Plan

A detailed, task-by-task guide for building a feature. Each task is small (2-5 minutes) and includes:
- Test to write
- Code to implement
- Commands to run
- Commit to make

### Checkpoint

A pause point in plan execution where human reviews progress before continuing.

---

## API and Provider Terms

### Provider

A company or service offering LLM API access.

| Provider | Models |
|----------|--------|
| Anthropic | Claude |
| OpenAI | GPT |
| Google | Gemini |
| Ollama | Local models |

### API Key

A secret string used to authenticate with an LLM provider's API.

**Security:** Never commit API keys to git. Use `.env` files.

### Rate Limiting

Restrictions on how many API calls you can make per minute/day.

### Ollama

A tool for running LLMs locally on your machine. No API key needed, complete privacy.

```bash
ollama serve  # Start server
ollama run llama3  # Run a model
```

---

## Python/Testing Terms

### pytest

Python's most popular testing framework. Used in SAGA-Lite.

```bash
pytest tests/ -v  # Run all tests verbosely
```

### pydantic

A Python library for data validation using type hints. Used for configuration.

```python
class Config(BaseModel):
    mode: Literal["autopilot", "semi-pilot", "co-pilot"]
    max_iterations: int = 10
```

### ABC (Abstract Base Class)

Python's way of defining interfaces. Used in SAGA-Lite for `BaseAgent` and `LLMProvider`.

```python
from abc import ABC, abstractmethod

class BaseAgent(ABC):
    @abstractmethod
    def run(self, input_data: dict) -> dict:
        pass
```

---

## Mapping to Traditional Concepts

| Traditional Concept | AI/Agent Equivalent |
|---------------------|---------------------|
| Function | Prompt + LLM call |
| Class | Agent with system prompt |
| Interface | Abstract base class (ABC) |
| Configuration file | YAML with model settings |
| Compiler | LLM (transforms intent to output) |
| Debugger | Analyzer agent |
| Test suite | Scorer functions |
| Build output | `runs/` directory |
| Dependency injection | Provider passed to agent constructor |
| Factory pattern | `create_provider()` |
| Event loop | Orchestrator loop |
| Microservice | Individual agent |
| Message queue | Context passing between agents |

---

## Key Differences from Traditional Development

### 1. Non-Deterministic Execution

LLMs produce different outputs each time (unless temperature=0). Tests need to account for this.

### 2. Natural Language Interfaces

Agents communicate via prompts, not typed APIs. Prompts must be carefully crafted.

### 3. Dynamic Code Generation

The Implementer agent writes Python at runtime. Generated code is executed dynamically.

### 4. Fuzzy Evaluation

Scores are heuristics, not exact measurements. A score of 0.85 doesn't guarantee correctness.

### 5. Cost Per Execution

Every LLM call costs money (unless using local models). Optimize for fewer, better calls.

### 6. Context Management

LLMs forget past conversations. Important information must be re-provided or persisted.

---

## Further Reading

- [Architecture](ARCHITECTURE.md) - Technical deep-dive
- [Development Guide](DEVELOPMENT_GUIDE.md) - How to contribute
- [Getting Started](GETTING_STARTED.md) - First steps

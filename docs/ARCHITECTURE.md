# SAGA-Lite Architecture

This document provides a technical deep-dive into SAGA-Lite's architecture for developers who want to understand how the system works.

## Table of Contents

1. [Core Concepts](#core-concepts)
2. [Bi-Level Loop Architecture](#bi-level-loop-architecture)
3. [The Four Agents](#the-four-agents)
4. [LLM Provider Abstraction](#llm-provider-abstraction)
5. [State Management](#state-management)
6. [Orchestrator Flow](#orchestrator-flow)
7. [For Traditional Programmers](#for-traditional-programmers)

---

## Core Concepts

### The Problem: Reward Hacking

In traditional optimization, you define an objective function and let an algorithm maximize it. The problem? AI systems are exceptionally good at finding loopholes.

**Example:** If you optimize a prompt for "accuracy on test cases," the AI might generate a prompt that overfits to those specific test cases but fails on real-world inputs.

This is called **reward hacking** - achieving high scores on proxy metrics while failing at the actual goal.

### The Solution: Goal Evolution

SAGA-Lite doesn't just optimize solutions - it **evolves the objectives themselves**. When the Analyzer detects that solutions are "gaming" the metrics, the Planner adjusts the objectives to close loopholes.

```
Traditional Optimization:
  Fixed Objectives → Optimize → Solutions (may hack rewards)

SAGA-Lite:
  Evolving Objectives → Optimize → Analyze → Refine Objectives → ...
```

---

## Bi-Level Loop Architecture

SAGA-Lite uses two nested loops, inspired by cognitive science's "thinking fast and slow":

```
┌─────────────────────────────────────────────────────────────────┐
│  OUTER LOOP: "Thinking Slow" (Objective Evolution)              │
│  ═══════════════════════════════════════════════════            │
│                                                                  │
│  ┌──────────┐    ┌──────────┐    ┌─────────────┐               │
│  │ ANALYZER │───►│ PLANNER  │───►│ IMPLEMENTER │               │
│  │          │    │          │    │             │               │
│  │ Evaluates│    │ Defines  │    │ Creates     │               │
│  │ results  │    │ objectives│   │ scorers     │               │
│  └────▲─────┘    └──────────┘    └──────┬──────┘               │
│       │                                  │                      │
│       │                                  ▼                      │
│  ┌────┴──────────────────────────────────────────────────┐     │
│  │  INNER LOOP: "Thinking Fast" (Solution Optimization)  │     │
│  │  ═══════════════════════════════════════════════════  │     │
│  │                                                        │     │
│  │  ┌───────────┐                                        │     │
│  │  │ OPTIMIZER │  Generate → Score → Select → Mutate   │     │
│  │  │           │  (Repeat N times per outer iteration) │     │
│  │  └───────────┘                                        │     │
│  │                                                        │     │
│  └────────────────────────────────────────────────────────┘     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Outer Loop (Slow)

- Runs once per "iteration" (typically 3-10 iterations total)
- Makes strategic decisions about what to optimize
- Involves reasoning, analysis, planning

### Inner Loop (Fast)

- Runs many times per outer iteration (population_size × generations)
- Generates and evaluates candidate solutions
- Executes against fixed objectives (until outer loop changes them)

---

## The Four Agents

### 1. Planner Agent

**Role:** The strategist who defines what "good" means.

**Input:**
- High-level goal from user
- Analysis from previous iteration (if any)

**Output:**
- `objectives.json` with weighted objectives

**Implementation Pattern:**
```python
class PlannerAgent(BaseAgent):
    def run(self, input_data: dict) -> dict:
        # On iteration 0: Create initial objectives from goal
        # On iteration N: Refine objectives based on Analyzer feedback

        response = self.llm.complete(...)
        objectives = parse_json(response)
        self._save_json("objectives.json", objectives)
        return objectives
```

**Example Output:**
```json
{
  "iteration": 1,
  "objectives": [
    {"name": "accuracy", "weight": 0.5, "description": "Correct outputs"},
    {"name": "robustness", "weight": 0.3, "description": "Handles edge cases"},
    {"name": "brevity", "weight": 0.2, "description": "Concise responses"}
  ]
}
```

### 2. Implementer Agent

**Role:** Translates abstract objectives into executable code.

**Input:**
- Objectives from Planner

**Output:**
- Python scoring functions in `scorers/` directory

**Key Behavior:**
- Writes Python functions that score solutions
- Validates functions are syntactically correct and callable
- Can search documentation for evaluation methods

**Example Generated Scorer:**
```python
# scorers/accuracy.py
def score_accuracy(solution: str, test_cases: list) -> float:
    """Score based on correct classifications."""
    correct = 0
    for tc in test_cases:
        result = run_prompt(solution, tc["input"])
        if result.strip().lower() == tc["expected"].lower():
            correct += 1
    return correct / len(test_cases) if test_cases else 0.0
```

### 3. Optimizer Agent

**Role:** The inner loop that generates and evolves solutions.

**Input:**
- Initial solution or best solution from previous iteration
- Scorer functions
- Test cases

**Output:**
- Population of candidate solutions with scores

**Algorithm:**
```
1. Start with initial solution
2. Generate variations using LLM (rephrase, restructure, add examples)
3. Score each variation against all objectives
4. Compute weighted score
5. Keep top solutions
6. Return best solution and full population
```

**This is the "thinking fast" component** - it doesn't reason about whether objectives are correct, just optimizes against them.

### 4. Analyzer Agent

**Role:** The critic who detects problems and suggests improvements.

**Input:**
- Population of solutions with scores
- Current objectives

**Output:**
- Analysis report with issues and recommendations

**What It Detects:**
- **Reward hacking:** High scores but poor quality (e.g., gaming metrics)
- **Conflicting objectives:** Trade-offs that can't be resolved
- **Convergence issues:** Population stuck at local optima
- **Missing constraints:** Objectives that should exist but don't

**Example Output:**
```json
{
  "issues": [
    "Solutions score high on accuracy but fail on ambiguous inputs",
    "Format objective is too weak - solutions have inconsistent output"
  ],
  "recommendations": [
    "Add edge_case_handling objective",
    "Increase weight of format_consistency"
  ],
  "reward_hacking_detected": true,
  "analysis_summary": "Current objectives allow gaming through..."
}
```

---

## LLM Provider Abstraction

SAGA-Lite supports multiple LLM providers through a common interface:

```python
class LLMProvider(ABC):
    @abstractmethod
    def complete(self, messages: list[Message], temperature: float) -> str:
        """Generate completion from messages."""
        pass

    @abstractmethod
    def complete_with_tools(self, messages: list[Message], tools: list) -> dict:
        """Generate completion with tool calls."""
        pass
```

### Supported Providers

| Provider | Class | Models |
|----------|-------|--------|
| Anthropic | `AnthropicProvider` | Claude 3.5, Claude 3 |
| OpenAI | `OpenAIProvider` | GPT-4o, GPT-4 |
| Google | `GoogleProvider` | Gemini 2.0, Gemini 1.5 |
| Ollama | `OllamaProvider` | Llama 3, Mistral, etc. |

### Factory Pattern

```python
from saga.llm import create_provider

# Create provider from config
provider = create_provider("anthropic", "claude-sonnet-4-20250514")
```

---

## State Management

SAGA-Lite uses **file-based state** for transparency and debuggability:

```
runs/run_20251230_123456/
├── config.yaml           # Input: Configuration
├── task.yaml             # Input: Goal and test cases
├── objectives.json       # State: Current objectives
├── scorers/              # State: Python scoring functions
│   ├── accuracy.py
│   └── robustness.py
├── solutions/            # State: Solutions per iteration
│   ├── iteration_001.json
│   └── iteration_002.json
├── analysis/             # State: Analysis reports
│   ├── iteration_001.json
│   └── iteration_001.md
├── human_feedback/       # State: Human interventions (semi/co-pilot)
│   └── iteration_001.json
└── logs/
    └── run.log
```

### Why File-Based?

1. **Inspectable:** You can read/edit any state file
2. **Resumable:** Restart from any iteration
3. **Debuggable:** See exactly what each agent produced
4. **Auditable:** Full history of objective evolution

---

## Orchestrator Flow

The `SAGAOrchestrator` coordinates the four agents:

```python
class SAGAOrchestrator:
    def run(self) -> dict:
        analysis = None
        best_solution = None

        for iteration in range(self.max_iterations):
            # OUTER LOOP: Objective Evolution

            # 1. Planner defines/refines objectives
            objectives = self.planner.run({
                "goal": self.goal,
                "iteration": iteration,
                "analysis": analysis
            })

            # Human checkpoint (co-pilot mode)
            if self.mode == "co-pilot":
                objectives = self.request_human_review("planner", objectives)

            # 2. Implementer creates scorers
            scorers = self.implementer.run({"objectives": objectives})

            # INNER LOOP: Solution Optimization

            # 3. Optimizer generates solutions
            results = self.optimizer.run({
                "initial_solution": best_solution or self.initial_solution,
                "scorers": scorers,
                "test_cases": self.test_cases
            })

            best_solution = results["best"]["solution"]

            # 4. Analyzer evaluates results
            analysis = self.analyzer.run({
                "population": results["population"],
                "objectives": objectives
            })

            # Human checkpoint (semi-pilot and co-pilot modes)
            if self.mode in ["semi-pilot", "co-pilot"]:
                analysis = self.request_human_review("analyzer", analysis)

        return {"best_solution": best_solution, ...}
```

---

## For Traditional Programmers

If you're coming from C++, Java, or traditional OOP, here's how SAGA-Lite maps to familiar concepts:

### Design Patterns Used

| Pattern | Where | Purpose |
|---------|-------|---------|
| **Strategy** | LLM Providers | Swap LLM backends without changing agents |
| **Template Method** | BaseAgent | Common agent structure, specialized behavior |
| **Factory** | `create_provider()` | Create providers from config |
| **Observer** | Human callbacks | Notify for review in semi/co-pilot modes |
| **Iterator** | Orchestrator loop | Sequential iteration over outer loop |

### Conceptual Mapping

| Traditional Concept | SAGA-Lite Equivalent |
|---------------------|---------------------|
| `main()` function | `SAGAOrchestrator.run()` |
| Configuration file | `config.yaml` + `task.yaml` |
| Abstract base class | `BaseAgent`, `LLMProvider` |
| Dependency injection | Agents receive LLM provider in constructor |
| Unit tests | `tests/test_*.py` with pytest |
| Build output | `runs/` directory |

### What's Different

1. **Non-deterministic execution:** LLMs produce different outputs each time
2. **Natural language interfaces:** Agents communicate via prompts, not APIs
3. **Dynamic code generation:** Implementer writes Python at runtime
4. **Evaluation is fuzzy:** Scores are heuristics, not exact measurements

### Key Insight

Think of each agent as a **specialized LLM prompt** wrapped in a Python class. The class handles:
- Input/output formatting
- State persistence
- Error handling
- Integration with the orchestrator

The actual "intelligence" comes from the LLM's response to carefully crafted prompts.

---

## Further Reading

- [Design Document](plans/2025-12-30-saga-lite-design.md) - Original design decisions
- [Implementation Plan](plans/2025-12-30-saga-lite-implementation.md) - How this was built
- [SAGA Paper](https://arxiv.org/pdf/2512.21782) - Academic research behind SAGA

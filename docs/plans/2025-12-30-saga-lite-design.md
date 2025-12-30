# SAGA-Lite Design Document

**Date:** 2025-12-30
**Goal:** Implement a SAGA-like multi-agent goal-evolving framework for code/prompt optimization

## Design Decisions

| Decision | Choice |
|----------|--------|
| Language | Python |
| LLM Backend | Configurable (Anthropic, OpenAI, Google Gemini, Ollama) |
| Target Domain | Code/prompt optimization |
| Autonomy Modes | All three (Autopilot, Semi-pilot, Co-pilot) |
| State Persistence | File-based (JSON/YAML) |

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        OUTER LOOP                                │
│                   (Objective Evolution)                          │
│  ┌──────────┐    ┌─────────────┐    ┌───────────┐               │
│  │ ANALYZER │───►│   PLANNER   │───►│IMPLEMENTER│               │
│  └────▲─────┘    └─────────────┘    └─────┬─────┘               │
│       │                                    │                     │
│       │         objectives.json            ▼                     │
│       │        ┌───────────────┐    ┌───────────┐               │
│       │        │  Objectives   │◄───│  Scorers  │               │
│       │        │  & Weights    │    │  (Python) │               │
│       │        └───────┬───────┘    └───────────┘               │
│       │                │                                         │
│  ┌────┴────────────────▼────────────────────────┐               │
│  │              INNER LOOP                       │               │
│  │           (Solution Optimization)             │               │
│  │  ┌───────────┐                               │               │
│  │  │ OPTIMIZER │  Generates & evolves          │               │
│  │  │           │  candidate solutions          │               │
│  │  └───────────┘                               │               │
│  └──────────────────────────────────────────────┘               │
└─────────────────────────────────────────────────────────────────┘
```

**Core idea:** The Optimizer runs fast iterations to find solutions. The outer loop (Analyzer → Planner → Implementer) runs slower, examining results and evolving the objectives themselves to avoid reward hacking.

---

## 2. The Four Agent Modules

### 2.1 Planner Agent
- **Input:** Scientific goal, Analyzer feedback from previous iteration
- **Output:** List of objectives with weights in `objectives.json`
- **Behavior:** Translates high-level goals into computable objectives. On iteration 0, creates initial objectives. On subsequent iterations, adjusts based on Analyzer insights.

```json
{
  "iteration": 2,
  "objectives": [
    {"name": "accuracy", "weight": 0.5, "description": "Correct outputs on test cases"},
    {"name": "conciseness", "weight": 0.3, "description": "Shorter is better"},
    {"name": "robustness", "weight": 0.2, "description": "Handles edge cases"}
  ]
}
```

### 2.2 Implementer Agent
- **Input:** Objectives from Planner
- **Output:** Python scorer functions in `scorers/`
- **Behavior:** Writes executable code that scores candidate solutions. Can search web/docs for evaluation methods. Validates scorers before deployment.

### 2.3 Optimizer Agent
- **Input:** Scorer functions, current solution population
- **Output:** Ranked candidate solutions
- **Behavior:** The "inner loop" - generates variations, scores them, selects best. Uses LLM to propose mutations/improvements.

### 2.4 Analyzer Agent
- **Input:** Solutions from Optimizer, scores, population statistics
- **Output:** Analysis report with recommendations
- **Behavior:** Detects reward hacking (high score but poor quality), identifies conflicting objectives, suggests new constraints.

---

## 3. Autonomy Modes

```
AUTOPILOT MODE:
  Analyzer ──► Planner ──► Implementer ──► Optimizer ──► (loop)
  (Fully autonomous - no human intervention)

SEMI-PILOT MODE:
  Analyzer ──► [HUMAN REVIEW] ──► Planner ──► Implementer ──► Optimizer
  (Human reviews Analyzer reports before Planner acts)

CO-PILOT MODE:
  Analyzer ──► [HUMAN] ──► Planner ──► [HUMAN] ──► Implementer ──► Optimizer
  (Human reviews both Analyzer output AND Planner proposals)
```

**Implementation:**
```python
class SAGAOrchestrator:
    def run_iteration(self):
        analysis = self.analyzer.analyze(results)

        if self.mode in ["semi-pilot", "co-pilot"]:
            analysis = self.request_human_review("analyzer", analysis)

        objectives = self.planner.plan(analysis)

        if self.mode == "co-pilot":
            objectives = self.request_human_review("planner", objectives)

        scorers = self.implementer.implement(objectives)
        results = self.optimizer.optimize(scorers)
        return results
```

---

## 4. Code/Prompt Optimization Domain

**Problem Setup:**
```yaml
goal: "Optimize a prompt for classifying customer feedback as positive/negative"
initial_solution: "Classify this text as positive or negative: {text}"
test_cases:
  - input: "Great product, love it!"
    expected: "positive"
  - input: "Terrible, waste of money"
    expected: "negative"
  - input: "It's okay I guess"
    expected: "negative"
```

| Agent | Domain-Specific Behavior |
|-------|--------------------------|
| **Planner** | Proposes objectives: accuracy, ambiguity handling, format consistency, token efficiency |
| **Implementer** | Writes scorers that run prompts against test cases, parse outputs, compute metrics |
| **Optimizer** | Generates prompt variations, evaluates with scorers, evolves population |
| **Analyzer** | Detects patterns like "high accuracy but fails edge cases" |

---

## 5. Configurable LLM Backend

```yaml
llm:
  default:
    provider: "anthropic"
    model: "claude-sonnet-4-20250514"

  agents:
    planner:
      provider: "anthropic"
      model: "claude-sonnet-4-20250514"
    implementer:
      provider: "google"
      model: "gemini-2.0-flash"
    optimizer:
      provider: "ollama"
      model: "llama3"
    analyzer:
      provider: "openai"
      model: "gpt-4o"
```

**Supported providers:**
- Anthropic (Claude)
- OpenAI (GPT-4)
- Google (Gemini)
- Ollama (local models)

---

## 6. Project Structure

```
saga_lite/
├── pyproject.toml
├── README.md
├── .env.example
│
├── saga/
│   ├── __init__.py
│   ├── orchestrator.py
│   ├── config.py
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── planner.py
│   │   ├── implementer.py
│   │   ├── optimizer.py
│   │   └── analyzer.py
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── anthropic.py
│   │   ├── openai.py
│   │   ├── google.py
│   │   └── ollama.py
│   │
│   ├── domains/
│   │   ├── __init__.py
│   │   └── prompt_optimization.py
│   │
│   └── utils/
│       ├── __init__.py
│       ├── files.py
│       └── logging.py
│
├── runs/
│   └── run_001/
│       ├── config.yaml
│       ├── objectives.json
│       ├── scorers/
│       ├── solutions/
│       ├── analysis/
│       └── human_feedback/
│
├── examples/
│   └── prompt_optimization/
│       ├── config.yaml
│       └── task.yaml
│
└── tests/
    ├── test_agents.py
    ├── test_llm_providers.py
    └── test_orchestrator.py
```

---

## 7. Dependencies

```toml
[project]
dependencies = [
    "anthropic>=0.40.0",
    "openai>=1.50.0",
    "google-generativeai>=0.8.0",
    "ollama>=0.3.0",
    "pyyaml>=6.0",
    "pydantic>=2.0",
]
```

---

## 8. Run File Structure

```
runs/run_001/
├── config.yaml           # LLM settings, mode, domain
├── task.yaml             # Goal, initial solution, test cases
├── objectives.json       # Current objectives & weights
├── scorers/              # Python scoring functions
│   ├── accuracy.py
│   └── conciseness.py
├── solutions/            # Candidate solutions per iteration
│   ├── iteration_001.json
│   └── iteration_002.json
├── analysis/             # Analyzer reports
│   ├── iteration_001.md
│   └── iteration_002.md
├── human_feedback/       # Human review inputs (co-pilot/semi-pilot)
│   └── iteration_001.json
└── logs/                 # Execution logs
    └── run.log
```

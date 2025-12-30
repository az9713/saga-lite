# Getting Started with SAGA-Lite

This guide will help you install SAGA-Lite and run your first optimization task.

## Prerequisites

- **Python 3.11+**
- **At least one LLM API key** (Anthropic, OpenAI, Google, or local Ollama)
- Basic familiarity with command line

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/saga-lite.git
cd saga-lite
```

### 2. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install SAGA-Lite
pip install -e ".[dev]"
```

### 3. Configure API Keys

```bash
# Copy the example environment file
cp .env.example .env

# Edit with your API keys
# At minimum, set ONE of these:
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...
OLLAMA_HOST=http://localhost:11434
```

## Your First Optimization Task

### 1. Copy the Example

```bash
cp -r examples/prompt_optimization my_first_task/
cd my_first_task/
```

### 2. Understand the Configuration Files

**config.yaml** - Controls SAGA-Lite behavior:

```yaml
# Autonomy mode: autopilot, semi-pilot, or co-pilot
mode: autopilot

# How many outer loop iterations
max_iterations: 3

# Population size for solution candidates
population_size: 5

# LLM configuration
llm:
  default:
    provider: anthropic
    model: claude-sonnet-4-20250514
```

**task.yaml** - Defines your optimization goal:

```yaml
# What you want to optimize
goal: |
  Optimize a prompt for classifying customer feedback as positive or negative.
  The prompt should be clear, handle edge cases, and produce consistent outputs.

# Starting point
initial_solution: "Classify this text as positive or negative: {text}"

# Test cases to evaluate against
test_cases:
  - input: "Great product, love it!"
    expected: "positive"
  - input: "Terrible, waste of money"
    expected: "negative"
  - input: "It's okay I guess"
    expected: "negative"
```

### 3. Run SAGA-Lite

```bash
saga run config.yaml
```

### 4. Watch the Magic

You'll see output like:

```
=== Iteration 1/3 ===
Running Planner...
  Created objectives: accuracy (0.6), format_consistency (0.2), edge_case_handling (0.2)

Running Implementer...
  Created scorer: accuracy.py
  Created scorer: format_consistency.py
  Created scorer: edge_case_handling.py

Running Optimizer...
  Generated 5 candidate solutions
  Best score: 0.72

Running Analyzer...
  Issues found: Poor edge case handling
  Recommendation: Increase edge_case_handling weight

=== Iteration 2/3 ===
Running Planner...
  Adjusted weights: accuracy (0.5), format_consistency (0.2), edge_case_handling (0.3)
...
```

### 5. Review Results

After completion, check the `runs/` directory:

```
runs/run_20251230_123456/
├── config.yaml           # Copy of your config
├── objectives.json       # Final objectives
├── scorers/              # Generated scoring functions
├── solutions.json        # All candidate solutions
├── analysis.json         # Analyzer reports
└── analysis.md           # Human-readable analysis
```

## Understanding the Output

### objectives.json

Shows how SAGA-Lite evolved the objectives:

```json
{
  "iteration": 2,
  "objectives": [
    {"name": "accuracy", "weight": 0.5, "description": "Correct classification"},
    {"name": "edge_cases", "weight": 0.3, "description": "Handle ambiguous inputs"},
    {"name": "format", "weight": 0.2, "description": "Consistent output format"}
  ]
}
```

### solutions.json

Contains all generated candidates with scores:

```json
{
  "population": [
    {
      "solution": "Analyze the sentiment...",
      "scores": {"accuracy": 0.9, "edge_cases": 0.7, "format": 0.95},
      "weighted_score": 0.85
    }
  ],
  "best": {...}
}
```

### analysis.md

Human-readable summary of what happened:

```markdown
# Analysis Report

## Summary
The optimization improved accuracy from 60% to 85% over 3 iterations.

## Issues Identified
- Initial prompt lacked handling for ambiguous cases
- Format inconsistency in early iterations

## Recommendations
- Consider adding few-shot examples for edge cases
```

## Autonomy Modes Explained

### Autopilot (Default)

SAGA-Lite runs fully autonomously. Best for:
- Well-defined problems
- High-throughput screening
- When you trust the process

```yaml
mode: autopilot
```

### Semi-pilot

SAGA-Lite pauses after each Analyzer report for your review:

```yaml
mode: semi-pilot
```

You'll see:
```
══════════════════════════════════════════════════════════
HUMAN REVIEW REQUIRED: ANALYZER
══════════════════════════════════════════════════════════
{analysis results}

Approve? (y/n/edit):
```

### Co-pilot

Maximum control - review both Analyzer AND Planner outputs:

```yaml
mode: co-pilot
```

## Configuring Different LLMs

### Per-Agent Configuration

Use different models for different agents:

```yaml
llm:
  default:
    provider: anthropic
    model: claude-sonnet-4-20250514

  agents:
    # Use powerful model for strategic planning
    planner:
      provider: anthropic
      model: claude-sonnet-4-20250514

    # Use fast model for code generation
    implementer:
      provider: google
      model: gemini-2.0-flash

    # Use local model for many iterations (cost savings)
    optimizer:
      provider: ollama
      model: llama3

    # Use different perspective for analysis
    analyzer:
      provider: openai
      model: gpt-4o
```

### Using Local Models Only

For complete privacy:

```yaml
llm:
  default:
    provider: ollama
    model: llama3
```

Ensure Ollama is running: `ollama serve`

## Next Steps

- Read [Architecture](ARCHITECTURE.md) to understand how SAGA-Lite works
- Check [Glossary](GLOSSARY.md) for terminology
- See [Development Guide](DEVELOPMENT_GUIDE.md) to contribute

## Troubleshooting

### "API key not found"

Ensure your `.env` file exists and contains valid keys:
```bash
cat .env  # Verify file exists
echo $ANTHROPIC_API_KEY  # Verify env var is set
```

### "Ollama connection refused"

Start the Ollama server:
```bash
ollama serve
```

### "Test failed during scorer validation"

The Implementer generated invalid Python. Check `runs/*/scorers/*.py` for syntax errors. This can happen with less capable models - try using a stronger model for the Implementer.

### "Reward hacking detected"

This is actually SAGA-Lite working correctly! It detected that solutions were gaming the metrics. The next iteration will refine objectives to close the loophole.

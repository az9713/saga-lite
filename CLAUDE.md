# CLAUDE.md - Project Context for Claude Code

This file provides context for Claude Code sessions working on this project.

## Project Overview

**SAGA-Lite** is a multi-agent goal-evolving framework for code and prompt optimization, inspired by the [SAGA research paper](https://arxiv.org/pdf/2512.21782).

### Core Concept

SAGA-Lite uses four AI agents in a bi-level loop:
- **Planner**: Defines objectives from goals
- **Implementer**: Creates Python scoring functions
- **Optimizer**: Generates/evolves candidate solutions (inner loop)
- **Analyzer**: Detects reward hacking, suggests refinements

The key innovation: objectives evolve based on analysis, preventing reward hacking.

## Project Status: COMPLETE

All implementation is complete and merged to main. The project is ready for use.

### What's Implemented

- [x] 4 LLM Providers (Anthropic, OpenAI, Google Gemini, Ollama)
- [x] LLM provider factory with configuration
- [x] 4 Agents (Planner, Implementer, Optimizer, Analyzer)
- [x] Configuration system (YAML-based)
- [x] SAGA Orchestrator (bi-level loop)
- [x] CLI (saga run config.yaml)
- [x] 32 passing tests
- [x] Example task (prompt optimization)
- [x] Comprehensive documentation

## Project Structure

\`\`\`
SAGA_discover_ai/
├── CLAUDE.md                    # This file
├── README.md                    # Project overview
├── pyproject.toml               # Python package config
├── .env.example                 # Environment template
├── .gitignore
│
├── saga/                        # Main package
│   ├── __init__.py
│   ├── cli.py                   # Command-line interface
│   ├── config.py                # Configuration loading
│   ├── orchestrator.py          # Bi-level loop coordinator
│   ├── agents/                  # The four SAGA agents
│   │   ├── base.py              # Abstract base agent
│   │   ├── planner.py           # Defines objectives
│   │   ├── implementer.py       # Creates scorers
│   │   ├── optimizer.py         # Generates solutions
│   │   └── analyzer.py          # Detects reward hacking
│   ├── llm/                     # LLM provider abstraction
│   │   ├── base.py              # Abstract provider
│   │   ├── factory.py           # Provider factory
│   │   ├── anthropic.py         # Claude
│   │   ├── openai.py            # GPT
│   │   ├── google.py            # Gemini
│   │   └── ollama.py            # Local models
│   ├── domains/                 # Domain-specific helpers
│   └── utils/
│
├── tests/                       # Test suite (32 tests)
│   ├── test_llm_*.py            # Provider tests
│   ├── test_*.py                # Agent tests
│   └── test_integration.py      # End-to-end tests
│
├── examples/
│   └── prompt_optimization/     # Example task
│       ├── config.yaml
│       └── task.yaml
│
├── docs/
│   ├── GETTING_STARTED.md       # User guide
│   ├── ARCHITECTURE.md          # Technical deep-dive
│   ├── DEVELOPMENT_GUIDE.md     # Development workflow
│   ├── GLOSSARY.md              # Terms for traditional programmers
│   ├── plans/                   # Design and implementation plans
│   ├── README.txt               # Research links
│   ├── nblm_summary.txt         # SAGA paper summary
│   └── transcript.txt           # Related video transcript
│
└── runs/                        # Output from optimization runs
\`\`\`

## Quick Start

\`\`\`bash
# Install
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run example
saga run examples/prompt_optimization/config.yaml
\`\`\`

## LLM Configuration

The project supports multiple LLM providers. Set API keys in \`.env\`:

\`\`\`
ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...
GOOGLE_API_KEY=...
OLLAMA_HOST=http://localhost:11434
\`\`\`

## For New Claude Code Sessions

### If Working on Bug Fixes or Features

1. Read the relevant documentation in \`docs/\`
2. Check existing tests in \`tests/\`
3. Follow TDD: write test first, then implementation
4. Run \`pytest tests/ -v\` to verify changes

### If Adding a New LLM Provider

1. Create \`saga/llm/newprovider.py\` implementing \`LLMProvider\`
2. Add to \`saga/llm/factory.py\`
3. Add tests in \`tests/test_llm_newprovider.py\`
4. Update documentation

### If Modifying an Agent

1. Understand the current flow in \`saga/agents/\`
2. Write tests for new behavior
3. Implement changes
4. Update documentation if behavior changes

### Key Commands

\`\`\`bash
# Check project status
git status
git log --oneline -5

# Run tests
pytest tests/ -v

# Run specific test
pytest tests/test_orchestrator.py -v

# Install in development mode
pip install -e ".[dev]"

# Run SAGA-Lite
saga run examples/prompt_optimization/config.yaml
\`\`\`

## Development History

This project was developed using **Claude Code** with the **Superpowers plugin** (https://github.com/obra/superpowers).

### Superpowers Skills Used

| Skill | Purpose |
|-------|---------|
| \`superpowers:brainstorming\` | Explored requirements and design |
| \`superpowers:writing-plans\` | Created 16-task implementation plan |
| \`superpowers:using-git-worktrees\` | Created isolated workspace for implementation |
| \`superpowers:executing-plans\` | Executed plan with checkpoint reviews |
| \`superpowers:finishing-a-development-branch\` | Merged feature branch to main |

### Development Workflow Used

The implementation was done in a git worktree (\`.worktrees/saga-lite/\`) on branch \`feature/saga-lite\` to isolate work-in-progress from the main branch. After all 16 tasks were complete and tests passed, the feature branch was merged to main.

See [Development Guide](docs/DEVELOPMENT_GUIDE.md) for details on this workflow if you want to use it for future features.

## Important Notes

1. **Read before modifying** - Check existing docs and tests first
2. **Follow TDD** - Write tests before implementation
3. **Keep docs updated** - Maintain zero documentation debt
4. **Use skills** - Follow Superpowers skills for structured workflow

## Related Resources

- SAGA Paper: https://arxiv.org/pdf/2512.21782
- Superpowers Plugin: https://github.com/obra/superpowers
- Claude Code: https://claude.com/claude-code

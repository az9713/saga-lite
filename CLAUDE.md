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

## Development Workflow

This project uses **Claude Code** with the **Superpowers plugin** (https://github.com/obra/superpowers).

### Workflow Separation

| Activity | Location | Session |
|----------|----------|---------|
| Planning, design, documentation | `SAGA_discover_ai/` | Main session |
| Implementation (code, tests) | `.worktrees/saga-lite/` | Worktree session |

### Superpowers Skills Used

- `superpowers:brainstorming` - Before creative work
- `superpowers:writing-plans` - Create implementation plans
- `superpowers:using-git-worktrees` - Create isolated workspaces
- `superpowers:executing-plans` - Run plans in worktree
- `superpowers:subagent-driven-development` - Alternative execution approach
- `superpowers:finishing-a-development-branch` - Upon completion (merge, PR, or cleanup)

### Worktree Location

Implementation happens in: `.worktrees/saga-lite/`

This directory is git-ignored and contains a separate branch (`feature/saga-lite`).

## Project Structure

```
SAGA_discover_ai/
├── CLAUDE.md                    # This file
├── README.md                    # Project overview
├── .gitignore
├── docs/
│   ├── GETTING_STARTED.md       # User guide
│   ├── ARCHITECTURE.md          # Technical deep-dive
│   ├── DEVELOPMENT_GUIDE.md     # Development workflow
│   ├── GLOSSARY.md              # Terms for traditional programmers
│   ├── plans/
│   │   ├── 2025-12-30-saga-lite-design.md
│   │   ├── 2025-12-30-saga-lite-implementation.md
│   │   └── execution-approaches-explained.md
│   ├── README.txt               # Research links
│   ├── nblm_summary.txt         # SAGA paper summary
│   ├── transcript.txt           # Related video transcript
│   └── [PDF research papers]
└── .worktrees/
    └── saga-lite/               # Implementation worktree
```

## Current State

### Completed
- [x] Project design and architecture
- [x] 16-task implementation plan
- [x] Comprehensive documentation (zero doc debt)
- [x] Git repository initialized
- [x] Worktree created for implementation

### In Progress
- [ ] Implementation in `.worktrees/saga-lite/`

### Implementation Plan Location
`docs/plans/2025-12-30-saga-lite-implementation.md`

Contains 16 tasks:
1. Project setup
2-7. LLM providers (base, Anthropic, OpenAI, Google, Ollama, factory)
8. Configuration system
9-13. Agents (base, Planner, Implementer, Optimizer, Analyzer)
14. Orchestrator
15. CLI
16. Integration tests

## For New Claude Code Sessions

### If Working on Documentation (Main Repo)
You're in the right place. Read the docs in `docs/` to understand the project.

### If Working on Implementation (Worktree)
Navigate to `.worktrees/saga-lite/` and execute the implementation plan:
```
Execute the plan at docs/plans/2025-12-30-saga-lite-implementation.md
```

### Key Commands

```bash
# Check project status
git status
git log --oneline -5

# List worktrees
git worktree list

# Navigate to implementation worktree
cd .worktrees/saga-lite

# After implementation, merge back
git merge feature/saga-lite
```

## LLM Configuration (for SAGA-Lite)

The project supports multiple LLM providers:
- Anthropic (Claude)
- OpenAI (GPT)
- Google (Gemini)
- Ollama (local models)

Environment variables needed:
```
ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...
GOOGLE_API_KEY=...
OLLAMA_HOST=http://localhost:11434
```

## Testing

After implementation:
```bash
cd saga_lite
pip install -e ".[dev]"
pytest tests/ -v
```

## Important Notes

1. **Don't commit to main from worktree** - The worktree is on `feature/saga-lite` branch
2. **Documentation stays in main** - Only code goes in worktree
3. **Use skills** - Follow Superpowers skills for structured workflow
4. **Check existing docs** - Read before making changes

## Related Resources

- SAGA Paper: https://arxiv.org/pdf/2512.21782
- Superpowers Plugin: https://github.com/obra/superpowers
- Claude Code: https://claude.com/claude-code

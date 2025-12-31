# Development Guide

This guide explains how SAGA-Lite was developed and how you can contribute or extend it.

## Table of Contents

1. [Development Philosophy](#development-philosophy)
2. [Tools Used](#tools-used)
3. [The Development Workflow](#the-development-workflow)
4. [Understanding the Workflow Separation](#understanding-the-workflow-separation)
5. [Step-by-Step: Adding a New Feature](#step-by-step-adding-a-new-feature)
6. [Superpowers Skills Reference](#superpowers-skills-reference)
7. [Common Development Tasks](#common-development-tasks)

---

## Development Philosophy

SAGA-Lite was built using **AI-assisted development** with Claude Code. This isn't just "using ChatGPT to write code" - it's a structured workflow that:

1. **Plans before coding** - Design is validated before implementation
2. **Uses isolated workspaces** - Git worktrees prevent work-in-progress from affecting main
3. **Follows TDD** - Tests are written before implementation
4. **Documents as it goes** - No doc debt accumulates

---

## Tools Used

### Claude Code

[Claude Code](https://claude.com/claude-code) is Anthropic's CLI tool for AI-assisted software development. It provides:

- Conversational coding assistance
- File read/write capabilities
- Shell command execution
- Web search and fetching
- Multi-agent task delegation (subagents)

### Superpowers Plugin

[Superpowers](https://github.com/obra/superpowers) is a plugin for Claude Code that adds structured workflows ("skills") for common development tasks.

**Skills used in this project:**

| Skill | Purpose |
|-------|---------|
| `superpowers:brainstorming` | Explore requirements and design before coding |
| `superpowers:writing-plans` | Create detailed, bite-sized implementation plans |
| `superpowers:executing-plans` | Execute plans with checkpoint reviews |
| `superpowers:using-git-worktrees` | Create isolated development environments |
| `superpowers:subagent-driven-development` | Dispatch tasks to fresh Claude instances |
| `superpowers:finishing-a-development-branch` | Guide completion (merge, PR, or cleanup) |

### Git Worktrees

Git worktrees allow multiple working directories from the same repository:

```
SAGA_discover_ai/                    # Main worktree (documentation, planning)
SAGA_discover_ai/.worktrees/
└── saga-lite/                       # Feature worktree (implementation)
```

This separation keeps incomplete code isolated from the main branch.

---

## The Development Workflow

SAGA-Lite was developed in two parallel tracks:

```
┌─────────────────────────────────────────────────────────────────┐
│                    DEVELOPMENT WORKFLOW                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  SESSION 1: Planning & Documentation (Main Worktree)            │
│  ════════════════════════════════════════════════════           │
│  Location: SAGA_discover_ai/                                    │
│                                                                  │
│  Activities:                                                    │
│  • Brainstorming (superpowers:brainstorming)                   │
│  • Design documents                                             │
│  • Implementation plans (superpowers:writing-plans)            │
│  • Documentation (README, guides, glossary)                    │
│  • Git worktree setup (superpowers:using-git-worktrees)        │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  SESSION 2: Implementation (Feature Worktree)                   │
│  ════════════════════════════════════════════════════           │
│  Location: SAGA_discover_ai/.worktrees/saga-lite/              │
│                                                                  │
│  Activities:                                                    │
│  • Execute implementation plan (superpowers:executing-plans)   │
│  • Write tests (TDD)                                           │
│  • Write code                                                  │
│  • Commit after each task                                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Why Two Sessions?

1. **Context isolation:** Each Claude session has limited context. Separating planning from implementation gives each task maximum context.

2. **Git isolation:** The worktree is on a separate branch. If implementation goes wrong, delete the worktree and start fresh.

3. **Parallel capability:** You can work on documentation while implementation runs.

4. **Clean history:** Each task gets its own commit. Easy to review and revert.

---

## Understanding the Workflow Separation

### What Happens Where

| Activity | Location | Session |
|----------|----------|---------|
| Brainstorming | `SAGA_discover_ai/` | Session 1 |
| Design documents | `docs/plans/` | Session 1 |
| Implementation plans | `docs/plans/` | Session 1 |
| README and guides | `docs/`, `README.md` | Session 1 |
| Worktree creation | Main repo | Session 1 |
| Actual code | `.worktrees/saga-lite/` | Session 2 |
| Tests | `.worktrees/saga-lite/tests/` | Session 2 |
| Commits during dev | Feature branch | Session 2 |
| Final merge | Main branch | Session 1 |

### The Complete Flow

```
1. BRAINSTORM (Session 1)
   └── Use superpowers:brainstorming
   └── Ask questions, explore options
   └── Output: Design decisions

2. WRITE DESIGN (Session 1)
   └── Create docs/plans/YYYY-MM-DD-feature-design.md
   └── Document architecture, components, trade-offs

3. WRITE PLAN (Session 1)
   └── Use superpowers:writing-plans
   └── Create docs/plans/YYYY-MM-DD-feature-implementation.md
   └── Bite-sized tasks with tests, code, commits

4. CREATE WORKTREE (Session 1)
   └── Use superpowers:using-git-worktrees
   └── Creates .worktrees/feature-name/
   └── New branch: feature/feature-name

5. EXECUTE PLAN (Session 2 - NEW TERMINAL)
   └── cd .worktrees/feature-name/
   └── claude
   └── "Execute plan at docs/plans/..."
   └── Use superpowers:executing-plans
   └── Tasks run in batches with checkpoints

6. MERGE (Session 1)
   └── git merge feature/feature-name
   └── Delete worktree if desired
```

---

## Step-by-Step: Adding a New Feature

Let's walk through adding a hypothetical "export to PDF" feature.

### Step 1: Start Brainstorming (Session 1)

```
You: I want to add PDF export for optimization results

Claude: I'll use the superpowers:brainstorming skill to explore this.

[Asks questions about requirements, format, libraries]
[Proposes 2-3 approaches with trade-offs]
[Recommends an approach]
```

### Step 2: Write Design Document

Claude creates `docs/plans/2025-12-30-pdf-export-design.md`:

```markdown
# PDF Export Design

## Goal
Export optimization run results to PDF format.

## Approach
Use weasyprint library to convert HTML template to PDF.

## Components
1. HTML template for reports
2. PDF generator service
3. CLI flag: --export-pdf
...
```

### Step 3: Write Implementation Plan

Claude creates `docs/plans/2025-12-30-pdf-export-implementation.md`:

```markdown
# PDF Export Implementation Plan

## Task 1: Add weasyprint dependency
- Modify pyproject.toml
- Commit

## Task 2: Create HTML template
- Write test for template rendering
- Create templates/report.html
- Commit

## Task 3: Create PDF generator
- Write test for PDF generation
- Implement pdf_generator.py
- Commit
...
```

### Step 4: Create Worktree

```
Claude: I'm using superpowers:using-git-worktrees to create an isolated workspace.

[Creates .worktrees/pdf-export/]
[Branch: feature/pdf-export]
```

### Step 5: Execute Plan (NEW TERMINAL)

Open new terminal:

```bash
cd SAGA_discover_ai/.worktrees/pdf-export/
claude
```

Tell Claude:
```
Execute the implementation plan at docs/plans/2025-12-30-pdf-export-implementation.md
```

Claude runs tasks, you approve at checkpoints.

### Step 6: Merge (Back to Session 1)

```bash
cd SAGA_discover_ai/
git merge feature/pdf-export
git worktree remove .worktrees/pdf-export  # Optional cleanup
```

---

## Superpowers Skills Reference

### superpowers:brainstorming

**When to use:** Before any creative work - new features, components, modifications.

**What it does:**
- Checks project context (files, recent commits)
- Asks questions one at a time
- Proposes 2-3 approaches with recommendations
- Presents design in small sections for validation

**Trigger:** "I want to add X" or "How should I implement Y"

### superpowers:writing-plans

**When to use:** After design is approved, before implementation.

**What it does:**
- Creates bite-sized tasks (2-5 minutes each)
- Each task: test → run → implement → run → commit
- Exact file paths, complete code snippets
- Saves to `docs/plans/YYYY-MM-DD-feature.md`

**Trigger:** "Create an implementation plan for X"

### superpowers:using-git-worktrees

**When to use:** Before executing implementation plans.

**What it does:**
- Checks for existing worktree directories
- Verifies .gitignore includes worktree folder
- Creates worktree with new branch
- Runs project setup (npm install, pip install, etc.)
- Verifies tests pass before starting

**Trigger:** "Create a worktree for implementing X"

### superpowers:executing-plans

**When to use:** In the worktree session to run implementation plans.

**What it does:**
- Reads the plan from markdown file
- Executes tasks in batches (3-4 at a time)
- Pauses at checkpoints for review
- Commits after each task

**Trigger:** "Execute the plan at docs/plans/..."

### superpowers:subagent-driven-development

**When to use:** Alternative to worktree approach for smaller tasks.

**What it does:**
- Spawns fresh Claude instance per task
- Parent reviews code after each task
- Stays in current session (no new terminal needed)

**Trigger:** "Implement this using subagent-driven development"

### superpowers:finishing-a-development-branch

**When to use:** After implementation is complete, all tests pass, and you need to decide how to integrate the work.

**What it does:**
- Presents structured options: merge, create PR, or cleanup
- Guides safe completion of development work
- Ensures proper branch management

**Trigger:** "I'm done with the implementation" or invoke when ready to integrate

---

## Common Development Tasks

### Running Tests

```bash
cd saga_lite
pytest tests/ -v
```

### Adding a New LLM Provider

1. Create `saga/llm/newprovider.py` implementing `LLMProvider`
2. Add to `saga/llm/factory.py`
3. Add tests in `tests/test_llm_newprovider.py`
4. Update documentation

### Adding a New Agent

1. Create `saga/agents/newagent.py` extending `BaseAgent`
2. Implement `run()` method with appropriate prompt
3. Add to `saga/agents/__init__.py`
4. Integrate with orchestrator
5. Add tests

### Modifying the Orchestrator

The orchestrator is the heart of SAGA-Lite. Changes here affect all runs:

1. Understand the current flow in `saga/orchestrator.py`
2. Write tests for new behavior
3. Implement changes
4. Update documentation

---

## For Contributors

### Code Style

- Use type hints
- Follow PEP 8
- Docstrings for public methods
- Tests for all new functionality

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Submit PR with description
5. Address review feedback

### Getting Help

- Check existing issues on GitHub
- Read the documentation
- Ask in discussions

---

## Summary

The key insight is that **development happens in two places**:

| Main Repo | Worktree |
|-----------|----------|
| Planning | Implementation |
| Documentation | Code |
| Design decisions | Tests |
| Stable state | Work in progress |

This separation, powered by Claude Code and Superpowers, enables:
- Structured, planful development
- Clean git history
- Easy rollback if things go wrong
- Documentation that stays current

The result is a codebase with **no documentation debt** - everything is documented as it's built.

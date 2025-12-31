# Execution Approaches Explained

This document explains two approaches for executing implementation plans in Claude Code.

---

## Prerequisites: Claude Code and Superpowers Plugin

These execution approaches require:

### Claude Code

[Claude Code](https://claude.com/claude-code) is Anthropic's official CLI tool for AI-assisted software development.

```bash
# Install Claude Code (if not already installed)
npm install -g @anthropic-ai/claude-code

# Start a session
claude
```

### Superpowers Plugin

[Superpowers](https://github.com/obra/superpowers) is a plugin that adds structured development workflows ("skills") to Claude Code.

**Installation:**
```bash
# In Claude Code, install the plugin
/install-plugin superpowers
```

**Skills used in these approaches:**

| Skill | Purpose | Used In |
|-------|---------|---------|
| `superpowers:brainstorming` | Explore requirements before coding | Both approaches |
| `superpowers:writing-plans` | Create bite-sized implementation plans | Both approaches |
| `superpowers:using-git-worktrees` | Create isolated development workspaces | Worktree approach |
| `superpowers:executing-plans` | Execute plans with checkpoint reviews | Worktree approach |
| `superpowers:subagent-driven-development` | Dispatch tasks to fresh Claude instances | Subagent approach |
| `superpowers:finishing-a-development-branch` | Guide completion (merge, PR, or cleanup) | Both approaches |

**How skills work:**
- Skills are markdown files with instructions
- When invoked, Claude follows the skill's workflow
- Skills ensure consistent, structured development practices

---

## Important: Development vs Usage Context

**These execution approaches are for BUILDING software, not for USING it.**

The two approaches described in this document (Subagent-Driven and Git Worktree) are methods for developers to execute implementation plans with Claude Code. They are NOT part of the end-user experience of any software built using these methods.

```
┌─────────────────────────────────────────────────────────────────┐
│                        TWO DIFFERENT CONTEXTS                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  DEVELOPMENT PHASE (This Document)                               │
│  ═════════════════════════════════                               │
│  Goal: Build software from an implementation plan               │
│  Who: Developer + Claude Code                                   │
│  Options: Subagent-Driven OR Git Worktree                       │
│  Output: A working codebase/package                             │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  USAGE PHASE (After Development)                                 │
│  ═══════════════════════════════                                 │
│  Goal: Use the software that was built                          │
│  Who: End users (including the original developer)              │
│  Method: Normal CLI/API usage                                   │
│  No worktrees, no subagents - just run the tool                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Example: SAGA-Lite

**During Development (what this document covers):**
```bash
# Developer uses Git Worktree approach to build SAGA-Lite
git worktree add ../saga-lite-dev -b feature/saga-lite
cd ../saga-lite-dev
claude  # Start Claude Code, execute implementation plan
```

**After Development (end user experience):**
```bash
# End user simply installs and runs SAGA-Lite
pip install saga-lite

# Configure their task
cp examples/prompt_optimization/config.yaml my_task/
# Edit config.yaml with LLM keys and settings

# Run SAGA-Lite
saga run my_task/config.yaml

# Watch SAGA iterate on their prompt/code - no worktrees involved
```

---

## Approach 1: Subagent-Driven (This Session)

**How it works:**

```
┌─────────────────────────────────────────────────────────────────┐
│                    CURRENT CONVERSATION                          │
│                                                                  │
│  You ◄──► Me (Claude) ◄──► Subagent 1 (Task 1)                 │
│                        ◄──► Subagent 2 (Task 2)                 │
│                        ◄──► Subagent 3 (Task 3)                 │
│                        ...                                       │
│                                                                  │
│  [Review after each task]                                        │
└─────────────────────────────────────────────────────────────────┘
```

Claude stays in the current conversation and spawns a **fresh subagent** (a separate Claude instance) for each task. After each task completes:
1. Subagent returns results to Claude
2. Claude reviews the code for quality
3. Claude shows you the result
4. You proceed to the next task

### What is a Subagent?

A subagent is a separate Claude instance that:
- Has access to the same tools (file read/write, bash, etc.)
- Starts with a fresh context (no prior conversation history)
- Receives a specific task description from the parent Claude
- Returns results back to the parent Claude when complete
- Is automatically terminated after completing its task

### Workflow Details

```
┌─────────────────────────────────────────────────────────────────┐
│  SUBAGENT-DRIVEN WORKFLOW                                        │
│                                                                  │
│  1. Parent Claude reads Task N from plan                        │
│  2. Parent spawns Subagent with task description                │
│  3. Subagent executes:                                          │
│     - Writes failing test                                       │
│     - Runs test (verifies failure)                              │
│     - Writes implementation                                     │
│     - Runs test (verifies pass)                                 │
│     - Commits changes                                           │
│  4. Subagent returns results to Parent                          │
│  5. Parent reviews code quality                                 │
│  6. Parent shows you the result                                 │
│  7. You approve → repeat for Task N+1                           │
└─────────────────────────────────────────────────────────────────┘
```

### Pros

| Benefit | Why It Matters |
|---------|----------------|
| **Interactive** | You can intervene, ask questions, or redirect at any point |
| **Fresh context per task** | Each subagent starts clean - no accumulated confusion from previous tasks |
| **Built-in code review** | Claude reviews each task's output before proceeding |
| **Visible progress** | You see each task complete in real-time |
| **Easy to pause/resume** | Stop anytime, pick up where we left off |
| **Error isolation** | If a task fails, it doesn't pollute subsequent tasks |
| **Learning opportunity** | You understand each piece as it's built |

### Cons

| Drawback | Impact |
|----------|--------|
| **Slower overall** | Sequential execution with review pauses |
| **Uses your session context** | This conversation grows longer with each task |
| **Requires your attention** | You need to be present to approve progress |
| **More back-and-forth** | Each task requires confirmation to proceed |

### Best For

- First-time implementations where you want oversight
- Complex tasks where things might go wrong
- When you want to learn how the code works
- When you might want to change direction mid-way
- Smaller plans (< 20 tasks)
- When code quality is critical

---

## Approach 2: Parallel Session (Separate Worktree)

**How it works:**

```
┌─────────────────────────────────────────────────────────────────┐
│  SESSION 1 (Current)         │  SESSION 2 (New Terminal)        │
│                              │                                   │
│  You ◄──► Claude             │  You ◄──► New Claude Instance    │
│  "Plan is ready,             │  "Execute plan at                │
│   open new session"          │   docs/plans/...md"              │
│                              │                                   │
│  [We stop here]              │  [Runs all 16 tasks in batches]  │
│                              │  [Checkpoint reviews every 3-4]  │
└─────────────────────────────────────────────────────────────────┘
```

You open a **new terminal/Claude Code session** in an isolated git worktree. That session:
1. Reads the implementation plan
2. Executes tasks in batches (e.g., 3-4 tasks at once)
3. Pauses at checkpoints for you to review
4. Continues until complete

### What is a Git Worktree?

A worktree is a separate working directory linked to the same git repository. It lets you have two branches checked out simultaneously in different folders:

```
SAGA_discover_ai/           <- main worktree (your current folder)
SAGA_discover_ai-saga-lite/ <- new worktree (isolated implementation)
```

**Key characteristics:**
- Both folders share the same `.git` history
- Changes in the new worktree don't affect your main folder
- You can switch between folders freely
- When complete, you merge the worktree branch back to main

**Creating a worktree:**
```bash
# From your main repo
git worktree add ../SAGA_discover_ai-saga-lite -b feature/saga-lite

# This creates:
# - New folder: ../SAGA_discover_ai-saga-lite
# - New branch: feature/saga-lite
# - Isolated workspace for implementation
```

### Workflow Details

```
┌─────────────────────────────────────────────────────────────────┐
│  PARALLEL SESSION WORKFLOW                                       │
│                                                                  │
│  1. Create git worktree (isolated folder + branch)              │
│  2. Open new terminal in worktree folder                        │
│  3. Start new Claude Code session: `claude`                     │
│  4. Tell Claude: "Execute plan at docs/plans/...md"             │
│  5. Claude executes tasks in batches:                           │
│     ┌─────────────────────────────────────────┐                 │
│     │ Batch 1: Tasks 1-4                      │                 │
│     │ [CHECKPOINT] - Review & approve         │                 │
│     │ Batch 2: Tasks 5-8                      │                 │
│     │ [CHECKPOINT] - Review & approve         │                 │
│     │ Batch 3: Tasks 9-12                     │                 │
│     │ [CHECKPOINT] - Review & approve         │                 │
│     │ Batch 4: Tasks 13-16                    │                 │
│     │ [COMPLETE]                              │                 │
│     └─────────────────────────────────────────┘                 │
│  6. Review final result                                         │
│  7. Merge worktree branch back to main                          │
└─────────────────────────────────────────────────────────────────┘
```

### Pros

| Benefit | Why It Matters |
|---------|----------------|
| **Faster execution** | Batches multiple tasks, less back-and-forth |
| **Isolated workspace** | Won't mess up your current folder |
| **Fresh session** | Full context window dedicated to implementation |
| **Can run unattended** | Start it, do other work, check back later |
| **Clean git history** | Each task = one commit, easy to review/revert |
| **Parallel work** | You can continue other work in original folder |
| **Easy rollback** | Delete worktree if implementation goes wrong |

### Cons

| Drawback | Impact |
|----------|--------|
| **Less interactive** | Harder to intervene mid-task |
| **Requires git knowledge** | Need to understand worktrees and merging |
| **Checkpoint-only review** | You see results in batches, not per-task |
| **Context separation** | New session doesn't know our conversation history |
| **Setup overhead** | Need to create worktree and new session |
| **Merge complexity** | Need to merge back when complete |

### Best For

- Well-defined plans where the path is clear
- When you trust the plan and want fast execution
- Larger implementations (20+ tasks)
- When you want workspace isolation
- When you're multitasking and don't want to watch every step
- Experienced developers comfortable with git

---

## Side-by-Side Comparison

| Aspect | Subagent-Driven | Parallel Session |
|--------|-----------------|------------------|
| **Speed** | Slower (sequential + review) | Faster (batched) |
| **Your involvement** | High (every task) | Medium (checkpoints only) |
| **Risk of errors** | Lower (caught early) | Medium (caught at checkpoints) |
| **Context usage** | Uses current session | Fresh session |
| **Git isolation** | Same branch | Separate worktree |
| **Learning value** | High (see each step) | Medium (see batches) |
| **Rollback ease** | Medium (revert commits) | Easy (delete worktree) |
| **Setup time** | None | 2-3 minutes |
| **Best for** | Learning, oversight | Throughput, isolation |

---

## Decision Guide

### Choose Subagent-Driven When:

- [ ] This is your first time implementing something similar
- [ ] The plan has fewer than 20 tasks
- [ ] You want to understand how each piece works
- [ ] You might want to change direction mid-implementation
- [ ] Code quality and review are top priorities
- [ ] You have time to be present during implementation

### Choose Parallel Session When:

- [ ] You've done similar implementations before
- [ ] The plan has 20+ tasks
- [ ] You trust the plan is well-defined
- [ ] You want workspace isolation
- [ ] You're comfortable with git worktrees
- [ ] You want to multitask while implementation runs

---

## Example Scenarios

### Scenario 1: Learning a New Framework
**Recommendation: Subagent-Driven**

You're implementing a new framework you've never used. You want to see how each component works, ask questions, and potentially adjust the approach based on what you learn.

### Scenario 2: Routine Feature Implementation
**Recommendation: Parallel Session**

You're adding a standard CRUD feature similar to ones you've built before. The plan is clear, you trust it, and you want it done quickly.

### Scenario 3: Critical Production Code
**Recommendation: Subagent-Driven**

You're implementing something that will run in production. Every line of code matters, and you want thorough review at each step.

### Scenario 4: Large Refactoring
**Recommendation: Parallel Session**

You're refactoring 50 files with a well-tested plan. The changes are mechanical, and you want isolation in case you need to abandon and restart.

---

## Post-Execution: Merging a Worktree

If you chose Parallel Session, here's how to merge when complete:

```bash
# 1. Return to main folder
cd SAGA_discover_ai

# 2. Verify worktree branch exists
git branch -a | grep saga-lite

# 3. Merge the worktree branch
git merge feature/saga-lite

# 4. Resolve any conflicts (unlikely if worktree was isolated)

# 5. Delete the worktree (optional, after verifying merge)
git worktree remove ../SAGA_discover_ai-saga-lite

# 6. Delete the branch (optional)
git branch -d feature/saga-lite
```

---

## Your Involvement with Git Worktree Approach (Detailed Walkthrough)

This section provides a detailed, step-by-step breakdown of exactly what you do when choosing the Parallel Session (Git Worktree) approach.

### Step-by-Step: What You Actually Do

**1. Initial Setup (2-3 minutes, one-time)**

You run these commands:

```
┌─────────────────────────────────────────────────────────────────┐
│ # Create worktree                                                │
│ git worktree add ../SAGA_discover_ai-saga-lite -b saga-lite     │
│                                                                  │
│ # Open new terminal in that folder                              │
│ cd ../SAGA_discover_ai-saga-lite                                │
│                                                                  │
│ # Start Claude Code                                             │
│ claude                                                          │
│                                                                  │
│ # Tell Claude what to do                                        │
│ > Execute the plan at docs/plans/2025-12-30-saga-lite-          │
│   implementation.md                                             │
└─────────────────────────────────────────────────────────────────┘
```

**2. During Execution (mostly hands-off)**

Claude runs tasks in batches. You'll see output like:

```
=== Batch 1: Tasks 1-4 (Project Setup, LLM Base) ===

Running Task 1: Project Setup...
✓ Created pyproject.toml
✓ Created .env.example
✓ Committed: "chore: initial project setup"

Running Task 2: LLM Provider Base Class...
✓ Wrote test_llm_base.py
✓ Test failed (expected)
✓ Wrote llm/base.py
✓ Test passed
✓ Committed: "feat: add LLM provider base class"

[...Tasks 3-4...]

════════════════════════════════════════════════════════════════
CHECKPOINT: Batch 1 Complete
════════════════════════════════════════════════════════════════

Files created: 8
Tests passing: 4/4
Commits made: 4

Continue to Batch 2? (y/n): █
```

**3. At Each Checkpoint (4 checkpoints total)**

You review and type `y` to continue:

| Checkpoint | Tasks Completed | Your Action |
|------------|-----------------|-------------|
| 1 | Tasks 1-4 (Setup, LLM base) | Review, type `y` |
| 2 | Tasks 5-8 (LLM providers) | Review, type `y` |
| 3 | Tasks 9-13 (All 4 agents) | Review, type `y` |
| 4 | Tasks 14-16 (Orchestrator, CLI) | Review, type `y` |

**4. After Completion (2-3 minutes)**

```
════════════════════════════════════════════════════════════════
SAGA-LITE IMPLEMENTATION COMPLETE
════════════════════════════════════════════════════════════════

Total tasks: 16
Total commits: 16
All tests passing: ✓

Run the example:
  pip install -e ".[dev]"
  saga run examples/prompt_optimization/config.yaml
```

Then you merge back:
```bash
cd ../SAGA_discover_ai
git merge saga-lite
```

### Time Commitment Summary

| Phase | Your Time | What You Do |
|-------|-----------|-------------|
| Setup | 2-3 min | Run 4 commands |
| Checkpoint 1 | 1-2 min | Glance at output, type `y` |
| Checkpoint 2 | 1-2 min | Glance at output, type `y` |
| Checkpoint 3 | 1-2 min | Glance at output, type `y` |
| Checkpoint 4 | 1-2 min | Glance at output, type `y` |
| Merge | 2-3 min | Run merge command |
| **Total** | **~10-15 min** | Mostly waiting |

Between checkpoints, you can:
- Work on other things
- Browse the web
- Get coffee
- Work in the original folder

### What If Something Goes Wrong?

| Situation | What Happens | Your Action |
|-----------|--------------|-------------|
| Test fails | Claude stops at checkpoint, shows error | Review error, tell Claude how to fix |
| Bad code generated | Visible at checkpoint | Tell Claude to redo the task |
| Want to abort | Just close the terminal | Delete worktree: `git worktree remove ../SAGA_discover_ai-saga-lite` |
| Want to change approach | Pause at checkpoint | Discuss with Claude, adjust plan |

### Involvement Comparison: Subagent vs Worktree

| Approach | Active Time | Interactions | Attention Required |
|----------|-------------|--------------|-------------------|
| **Subagent-Driven** | 60-90 min | 16+ (every task) | Continuous |
| **Git Worktree** | 10-15 min | 5-6 (setup + checkpoints) | Periodic |

---

## Common Misconception: "Parallel" Does Not Mean Parallel Execution

**Important clarification:** The term "Parallel Session" in the worktree approach does NOT mean tasks run in parallel. It means YOU can work in parallel (doing other things) while Claude works in the worktree.

### What Actually Happens in Each Approach

**Approach 1: Subagent-Driven (One session spawning subagents)**

```
┌─────────────────────────────────────────────────────────────────┐
│  THIS SESSION (One Claude instance spawning subagents)          │
│                                                                  │
│  Parent Claude                                                  │
│    │                                                            │
│    ├──► Spawn Subagent 1 ──► Task 1 ──► Return ──► [Review]    │
│    ├──► Spawn Subagent 2 ──► Task 2 ──► Return ──► [Review]    │
│    ├──► Spawn Subagent 3 ──► Task 3 ──► Return ──► [Review]    │
│    └──► ... (16 subagents, one at a time)                      │
│                                                                  │
│  Each subagent: Fresh context, executes ONE task, returns      │
│  Tasks run: SEQUENTIALLY (one after another)                   │
│  You see: Every task result, review each one                   │
└─────────────────────────────────────────────────────────────────┘
```

**Approach 2: Worktree (New session, NO subagents)**

```
┌─────────────────────────────────────────────────────────────────┐
│  NEW SESSION (Single Claude instance, no subagents)            │
│                                                                  │
│  New Claude Instance                                            │
│    │                                                            │
│    ├──► Task 1 ──► Task 2 ──► Task 3 ──► Task 4 ──► [CHECKPOINT]│
│    ├──► Task 5 ──► Task 6 ──► Task 7 ──► Task 8 ──► [CHECKPOINT]│
│    ├──► Task 9 ──► ... ──► Task 13 ──► [CHECKPOINT]            │
│    └──► Task 14 ──► Task 15 ──► Task 16 ──► [COMPLETE]         │
│                                                                  │
│  NO subagents - one Claude does all tasks directly             │
│  Tasks run: SEQUENTIALLY (one after another)                   │
│  You see: Batch results at checkpoints                         │
└─────────────────────────────────────────────────────────────────┘
```

### Why Worktree is Faster (Not Because of Parallelism)

| Factor | Subagent-Driven | Worktree Session |
|--------|-----------------|------------------|
| **Subagent overhead** | Spawn/terminate 16 times | None |
| **Review pauses** | 16 pauses (every task) | 4 pauses (checkpoints) |
| **Context passing** | Re-explain task each time | Reads plan once, remembers |
| **Your interaction** | 16+ responses needed | 4 responses needed |

**Speed comes from fewer interruptions, not parallelism.**

### Where Is True Parallelism Possible?

True parallelism (multiple things running simultaneously) happens only when tasks are completely independent:

```
┌─────────────────────────────────────────────────────────────────┐
│  TRUE PARALLELISM (Multiple independent subagents)              │
│                                                                  │
│  Parent Claude                                                  │
│    │                                                            │
│    ├──► Subagent A ──► Task: "Build LLM providers" ────────┐   │
│    ├──► Subagent B ──► Task: "Build config system" ────────┤   │
│    └──► Subagent C ──► Task: "Build CLI skeleton"  ────────┤   │
│                                                      ▼          │
│                                            [All run at once]    │
│                                            [Return together]    │
│                                                                  │
│  Only works when tasks are INDEPENDENT (no dependencies)        │
└─────────────────────────────────────────────────────────────────┘
```

**Most implementation plans have dependencies:**
- Task 3 (Anthropic provider) depends on Task 2 (base class)
- Task 10 (Planner agent) depends on Task 9 (base agent)

So true parallelism isn't possible for most sequential implementation tasks.

### Terminology Summary

| Term | What It Actually Means |
|------|------------------------|
| **Worktree** | Isolated git folder + branch (for safe experimentation) |
| **"Parallel Session"** | YOU can do other things while Claude works (not parallel tasks) |
| **Subagent** | A fresh Claude instance spawned for a specific task |
| **True parallelism** | Multiple subagents running simultaneously (only for independent tasks) |

### Visual: The Two Terminals

```
┌─────────────────────────────────────────────────────────────────┐
│                    WHAT ACTUALLY HAPPENS                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  YOUR TERMINAL 1 (Original)    YOUR TERMINAL 2 (Worktree)       │
│  ═══════════════════════════   ═══════════════════════════════  │
│                                                                  │
│  This Claude session           A DIFFERENT Claude session       │
│  (the one you started with)    (new instance, fresh context)    │
│                                                                  │
│  Working in:                   Working in:                      │
│  /project/                     /project/.worktrees/feature/     │
│                                                                  │
│  [Idle - or you do other       [Executes tasks 1→2→3→...→16]   │
│   work here]                   [SEQUENTIALLY, not parallel]     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

The "parallel" is about YOUR freedom to multitask, not about Claude running tasks in parallel.

---

## References

### Tools

- **Claude Code:** https://claude.com/claude-code - Anthropic's CLI for AI-assisted development
- **Superpowers Plugin:** https://github.com/obra/superpowers - Structured workflow skills for Claude Code

### Superpowers Skills Used

| Skill | Description |
|-------|-------------|
| `superpowers:brainstorming` | Explore requirements and design before coding |
| `superpowers:writing-plans` | Create detailed, bite-sized implementation plans |
| `superpowers:using-git-worktrees` | Create isolated development workspaces |
| `superpowers:executing-plans` | Execute plans with checkpoint reviews |
| `superpowers:subagent-driven-development` | Dispatch tasks to fresh Claude instances |
| `superpowers:finishing-a-development-branch` | Guide completion: merge, PR, or cleanup |

### Related Documentation

- [Development Guide](../DEVELOPMENT_GUIDE.md) - Complete development workflow explanation
- [Glossary](../GLOSSARY.md) - Terms explained for traditional programmers
- [Architecture](../ARCHITECTURE.md) - Technical deep-dive into SAGA-Lite

---
name: subagent-driven-development
description: Use when executing implementation plans with independent tasks in the current session
---

# Subagent-Driven Development

Execute plan by dispatching fresh subagent per task. Spec and code quality reviews run once after all tasks complete.

**Core principle:** Fresh subagent per task + deferred reviews (spec + quality after all tasks) = high quality, fewer invocations

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

## When to Use

```dot
digraph when_to_use {
    "Have implementation plan?" [shape=diamond];
    "Tasks mostly independent?" [shape=diamond];
    "Stay in this session?" [shape=diamond];
    "subagent-driven-development" [shape=box];
    "executing-plans" [shape=box];
    "Manual execution or brainstorm first" [shape=box];

    "Have implementation plan?" -> "Tasks mostly independent?" [label="yes"];
    "Have implementation plan?" -> "Manual execution or brainstorm first" [label="no"];
    "Tasks mostly independent?" -> "Stay in this session?" [label="yes"];
    "Tasks mostly independent?" -> "Manual execution or brainstorm first" [label="no - tightly coupled"];
    "Stay in this session?" -> "subagent-driven-development" [label="yes"];
    "Stay in this session?" -> "executing-plans" [label="no - parallel session"];
}
```

**vs. Executing Plans (parallel session):**

- Same session (no context switch)
- Fresh subagent per task (no context pollution)
- Spec + code quality review once after all tasks complete
- Fewer subagent invocations (no per-task reviewers)

## Before Starting: Worktree (when on main/develop only)

1. Run `git branch --show-current`
2. If branch is `main` or `develop`: invoke `superpowers:using-git-worktrees` to create isolated workspace, then proceed
3. If branch is a feature branch: skip worktree, proceed in current workspace

## The Process

```dot
digraph process {
    rankdir=TB;

    "Read plan, extract all tasks, create TodoWrite" [shape=box];
    "More tasks remain?" [shape=diamond];
    "Dispatch implementer subagent" [shape=box];
    "Implementer implements (no test run)" [shape=box];
    "Mark task complete" [shape=box];
    "Run full quality gates once" [shape=box];
    "Dispatch spec reviewer (all tasks)" [shape=box];
    "Spec reviewer confirms?" [shape=diamond];
    "Fix spec gaps" [shape=box];
    "Dispatch code quality reviewer (all tasks)" [shape=box];
    "Code quality reviewer approves?" [shape=diamond];
    "Fix quality issues" [shape=box];
    "Dispatch final code reviewer" [shape=box];
    "finishing-a-development-branch" [shape=box style=filled fillcolor=lightgreen];

    "Read plan..." -> "Dispatch implementer subagent";
    "Dispatch implementer subagent" -> "Implementer implements (no test run)";
    "Implementer implements" -> "Mark task complete";
    "Mark task complete" -> "More tasks remain?";
    "More tasks remain?" -> "Dispatch implementer subagent" [label="yes"];
    "More tasks remain?" -> "Run full quality gates once" [label="no"];
    "Run full quality gates once" -> "Dispatch spec reviewer (all tasks)";
    "Dispatch spec reviewer" -> "Spec reviewer confirms?";
    "Spec reviewer confirms?" -> "Fix spec gaps" [label="no"];
    "Fix spec gaps" -> "Dispatch spec reviewer" [label="re-review"];
    "Spec reviewer confirms?" -> "Dispatch code quality reviewer (all tasks)" [label="yes"];
    "Dispatch code quality reviewer" -> "Code quality reviewer approves?";
    "Code quality reviewer approves?" -> "Fix quality issues" [label="no"];
    "Fix quality issues" -> "Dispatch code quality reviewer" [label="re-review"];
    "Code quality reviewer approves?" -> "Dispatch final code reviewer" [label="yes"];
    "Dispatch final code reviewer" -> "finishing-a-development-branch";
}
```

**Per task:** Implement → Mark complete → Next task. No per-task reviewers.

**After all tasks:** Append completed **Task Checklist** (all `[x]`) to plan file → Run full quality gates → Spec review (all tasks) → Code review (all tasks) → Fix if needed → Final code reviewer → finishing-a-development-branch.

## Prompt Templates

- `./implementer-prompt.md` — Dispatch implementer subagent
- `./spec-reviewer-prompt.md` — Dispatch spec compliance reviewer subagent
- `./code-quality-reviewer-prompt.md` — Dispatch code quality reviewer subagent

## Project Customization

**Before dispatching implementer:**

- If the plan has a `Spec:` line, read that spec and include relevant workflow steps in the task context passed to the implementer

**Quality gates (run only once — after all tasks complete):**

Run full gate **only once** — after all tasks complete — before dispatching spec reviewer, code quality reviewer, final code reviewer, and finishing-a-development-branch. Do **not** run gates after each task.

Use the commands from the plan's **Quality Gates** section. Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`. Examples:

- **Backend (Python):** Run from project root. bash: `cd backend && uv run ruff check . && ...` | PowerShell: `cd backend; uv run ruff check .; ...`
- **Frontend (Node):** Run from `frontend/`: `yarn lint && yarn build && yarn test`
- **Mixed:** Run both (backend gates from root, frontend gates from `frontend/`)
- **Other stacks:** Adapt to your project (cargo test, go test, etc.)

**If gates fail:** Fix (implementer or controller), then re-run full gate. Never re-run without applying fixes.

**Work directory (where implementer edits files):**

- Backend-only: backend directory or `src/`
- Frontend-only: frontend directory
- Mixed: project root

## Example Workflow

```
You: I'm using Subagent-Driven Development to execute this plan.

[Read plan file once: docs/plans/feature-plan.md]
[Extract all 5 tasks with full text and context]
[Create TodoWrite with all tasks]

Task 1: Hook installation script

[Get Task 1 text and context (already extracted)]
[Dispatch implementation subagent with full task text + context]

Implementer: "Before I begin - should the hook be installed at user or system level?"

You: "User level (~/.config/superpowers/hooks/)"

Implementer: "Got it. Implementing now..."
[Later] Implementer:
  - Implemented install-hook command
  - Tests written (no run per task)
  - Self-review: Found I missed --force flag, added it

[Mark Task 1 complete]

Task 2: Recovery modes

[Get Task 2 text and context (already extracted)]
[Dispatch implementation subagent with full task text + context]

...

[After all tasks complete]
[Run full quality gates once]
[Dispatch spec reviewer for all tasks]
Spec reviewer: ❌ Issues: Missing progress reporting
[Implementer fixes issues]
[Spec reviewer reviews again] Spec reviewer: ✅ Spec compliant now
[Dispatch code quality reviewer for all tasks]
Code reviewer: Issues: Magic number (100)
[Implementer fixes] Extracted PROGRESS_INTERVAL constant
[Code reviewer reviews again] Code reviewer: ✅ Approved
[Dispatch final code reviewer]
Final reviewer: All requirements met, ready to merge

Done!
```

## Advantages

**vs. Manual execution:**

- Subagents follow TDD naturally
- Fresh context per task (no confusion)
- Parallel-safe (subagents don't interfere)
- Subagent can ask questions (before AND during work)

**vs. Executing Plans:**

- Same session (no handoff)
- Continuous progress (no waiting)
- Review checkpoints automatic

**Efficiency gains:**

- No file reading overhead (controller provides full text)
- Controller curates exactly what context is needed
- Subagent gets complete information upfront
- Questions surfaced before work begins (not after)

**Quality gates:**

- Self-review catches issues before handoff
- Two-stage review: spec compliance, then code quality
- Review loops ensure fixes actually work
- Spec compliance prevents over/under-building
- Code quality ensures implementation is well-built

## Red Flags

**Never:**

- Start implementation on main/master branch without explicit user consent
- Skip reviews after all tasks complete
- Proceed to finishing-a-development-branch while either review has open issues
- Dispatch multiple implementation subagents in parallel (conflicts)
- Make subagent read plan file (provide full text instead)
- Skip scene-setting context (subagent needs to understand where task fits)
- Ignore subagent questions (answer before letting them proceed)
- Accept "close enough" on spec compliance (spec reviewer found issues = not done)
- Skip review loops (reviewer found issues = implementer fixes = review again)
- Let implementer self-review replace actual review (both are needed)
- **Start code quality review before spec compliance is ✅** (wrong order)

**If subagent asks questions:**

- Answer clearly and completely
- Provide additional context if needed
- Don't rush them into implementation

**If reviewer finds issues:**

- Implementer (same subagent) fixes them
- Reviewer reviews again
- Repeat until approved
- Don't skip the re-review

**If subagent fails task:**

- Dispatch fix subagent with specific instructions
- Don't try to fix manually (context pollution)

## Integration

**Required workflow skills:**

- **superpowers:using-git-worktrees** — REQUIRED when on main/develop: set up isolated workspace before starting. When on a feature branch, skip worktree and proceed in current workspace.
- **superpowers:writing-plans** — Creates the plan this skill executes
- **superpowers:requesting-code-review** — Code review template for reviewer subagents
- **superpowers:finishing-a-development-branch** — Complete development after all tasks

**Subagents should use:**

- **superpowers:test-driven-development** — Subagents follow TDD for each task

**Alternative workflow:**

- **superpowers:executing-plans** — Use for parallel session instead of same-session execution

---
name: executing-plans
description: Use when you have a written implementation plan to execute in a separate session with review checkpoints
---

# Executing Plans

## Overview

Load plan, review critically, use MCP tools to orient in the codebase, execute tasks one at a time with quality gates, report for human review between batches.

**Core principle:** Human-in-the-loop at every batch boundary. Deterministic quality gates agents may not bypass. Stop and ask rather than guess.

**Announce at start:** "I'm using the executing-plans skill to implement this plan."

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

---

## MCP Tool Roles

Use these tools throughout execution — not just during planning:

| Tool | When to use during execution |
|------|------------------------------|
| `tilth_search` | Before editing — locate symbol, class, or function. Use `context` for file being edited; `kind: "callers"` for call sites |
| `tilth_read` | Read files before modifying. Use `section` for large files; `paths` for multiple files. Output has hashlines for tilth_edit |
| `tilth_files` | Find files by glob — only when no symbol to search |
| `tilth_edit` | Apply edits using hashline anchors from tilth_read. Fallback to host Edit if Tilth unavailable |
| `tilth_deps` | Before renaming/removing exports or changing signatures — blast-radius check |
| `repomix` | When a task spans a large surface area and you need the full architectural picture |
| `mcp__context7__query_docs` | Before implementing against any external library — pull current docs to avoid stale API hallucinations |
| `mcp__ref__ref_search_documentation` | When you hit an unfamiliar pattern or error in a library |
| `mcp__exa__web_search_exa` | Last resort for unblocking — unknown error, no doc coverage, runtime-specific issue |

> **Rule:** Never edit a file you haven't read. Use tilth_search, tilth_read to locate and read before you write. Do not re-read files already shown in tilth_search results.

---

## The Process

### Step 0: Worktree (when on main/develop only)

1. Run `git branch --show-current`
2. If branch is `main` or `develop`: invoke `superpowers:using-git-worktrees` to create isolated workspace, then proceed
3. If branch is a feature branch: skip worktree, proceed in current workspace

### Step 1: Load and Review Plan

1. Read the plan file in full
2. If the plan has a **Spec:** line, read that spec — implementation must follow the workflow defined there
3. Use `repomix` or `tilth_search` to get a structural overview of the repository
4. Review the plan critically — identify:
   - Missing dependencies between tasks
   - Ambiguous instructions
   - Assumptions that may not hold
   - Tasks that touch files you haven't seen yet
5. If concerns exist: raise them with your human partner before starting
6. If no concerns: create a TodoWrite list of all tasks and proceed

### Step 2: Execute Batch

**Batch size:** Default 3 tasks. Reduce to 1 for high-risk changes (schema migrations, auth, external integrations). If the plan specifies a batch size (e.g. spec-driven plans), follow it.

For each task:

1. Mark task as `in_progress`
2. **Orient before touching code:**
   - Use `tilth_search` to locate relevant symbols (pass `context` when editing a specific file)
   - Use `tilth_read` to read files you'll modify (hashlines enable tilth_edit)
   - If renaming/removing exports or changing signatures: run `tilth_deps` on the file first
   - If the task uses an external library: use `mcp__context7__query_docs` to pull current docs first
3. Follow each plan step exactly — no shortcuts, no skipped verifications
4. **TDD discipline — write first, run once:**
   - Write the failing test, then write minimal implementation. Do **not** run tests per task.
   - Tests run only in the final quality gate (after all tasks complete). Per `docs/lessons.md` if present.
   - ⚠️ **Never delete or modify a failing test to make it pass.** Fix the implementation.
5. Mark task as `completed` (no quality gate or test run per task — gates and tests run once after all tasks; see [Quality Gates](#quality-gates))

### Step 3: Report

When a batch completes, report what was built. Do **not** run quality gates per batch — gates run once after all tasks complete.

```
## Batch Complete: Tasks [N–M]

### Implemented
- [Task N]: [what was built — one sentence]
- [Task N+1]: [what was built]

### Observations
[anything surprising, any debt incurred, any deviations from plan]

Ready for feedback.
```

### Step 4: Continue

Based on feedback:

- Apply changes if requested
- Update the plan doc if the approach changes (plan = source of truth)
- Execute next batch
- Repeat until all tasks complete

### Step 5: Complete Development

After all tasks complete:

1. **Append Task Checklist to plan file** — extract all task headings and append a `## Task Checklist` section to the plan file with all tasks marked as `[x]`.
2. **Run full quality gate once** (see [Quality Gates](#quality-gates)). Read full output, confirm 0 failures.
3. If gates fail: fix, then re-run full gate. Never re-run without applying fixes. Repeat until pass.
4. Announce: "I'm using the finishing-a-development-branch skill to complete this work."
5. **REQUIRED SUB-SKILL:** Use `superpowers:finishing-a-development-branch`

---

## Quality Gates

Run **only once** — after all tasks/batches complete — before Step 5 (Complete Development). Do not run per task.

Use the commands from the plan's **Quality Gates** section. Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc` (PowerShell: `;` | bash: `&&`). Examples:

- **Node:** `npm test` or `yarn test`
- **Python:** `pytest` or `cd backend && uv run ruff check . && uv run pytest` (bash) / `cd backend; uv run ruff check .; uv run pytest` (PowerShell)
- **Rust:** `cargo test`
- **Go:** `go test ./...`

**If a gate fails:**

1. Fix the issue — do not skip, suppress, or `# noqa` without understanding the error
2. Re-run the full gate sequence from the top
3. If you can't fix it within 2 attempts: stop and report to your human partner with the full error output

---

## When to Stop and Ask

**Stop immediately and report when:**

- A test fails for a reason not described in the plan
- A quality gate fails and you don't understand why after 2 attempts
- A file you need to modify doesn't exist or has changed significantly
- An external dependency is missing or at an unexpected version
- You find yourself about to modify the test to make it pass
- An instruction is ambiguous and guessing would affect the approach
- Any verification fails repeatedly

**Ask for clarification rather than guessing.** Guessing compounds errors across subsequent tasks.

---

## Anti-Patterns — Never Do These

| Anti-pattern | Why it's harmful |
|--------------|------------------|
| Delete or weaken a failing test | Removes behavioral guarantees silently; undetectable in review |
| Skip the red phase ("I know this will work") | A test never proven to fail may not actually test the thing it claims |
| Suppress linter errors with `# noqa` without understanding | Masks real problems; debt accumulates invisibly |
| Edit multiple files before running tests | Makes failures impossible to localize |
| Proceed to next task with failing tests "to fix later" | Breaks the next task's baseline |
| Continue past a blocker by guessing | Errors compound; later tasks build on bad foundations |
| Use library APIs from memory | Training data is stale; use Context7 to verify current signatures |

---

## When to Revisit Earlier Steps

**Return to Step 1 (Review) when:**

- The human updates the plan based on your feedback
- A fundamental assumption in the plan is invalidated mid-execution
- The approach needs rethinking — stop, don't force through

**Update the plan doc first**, then re-sync execution. The plan is the source of truth.

---

## Remember

- Read before you write — tilth_search, tilth_read to locate; tilth_edit (with hashline anchors) for edits; tilth_deps before breaking changes
- Pull current docs before implementing against any external library (Context7)
- Follow plan steps exactly — they are bite-sized for a reason
- TDD phases are strictly separated — red, then green, never combined
- Quality gates are deterministic blockers — not suggestions
- Between batches: report, then wait
- Stop when blocked — don't guess, don't improvise
- Never start on `main`/`master` without explicit human consent

---

## Integration

**Required workflow skills:**

- `superpowers:using-git-worktrees` — REQUIRED when on main/develop: set up isolated workspace before starting. When on a feature branch, skip worktree and proceed in current workspace.
- `superpowers:writing-plans` — Creates the plan this skill executes
- `superpowers:requesting-code-review` — Code review template for reviewer subagents
- `superpowers:finishing-a-development-branch` — Complete development after all tasks

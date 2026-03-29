# [Feature Name] Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans OR superpowers:subagent-driven-development (per user choice) to implement this plan task-by-task.

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences about the approach]

**Tech Stack:** [Key technologies/libraries]

**Design Doc:** [Link to approved design doc, e.g. `docs/plans/YYYY-MM-DD-NNNNNN-<topic>-design.md`]

**Quality Gates:** [Full commands — use syntax for user's OS. Example: bash `cd backend && uv run ruff check . && ...` | PowerShell `cd backend; uv run ruff check .; ...`] — run **once** after all tasks complete.

**Project Structure:**

- Source: [e.g. `src/` or `backend/app/`]
- Tests: [e.g. `tests/` or `backend/tests/`]
- Docs: `docs/`

---

## Task N: [Component Name]

**Context:** [1-2 sentences on what this task achieves and why it comes here in the sequence]

**Files:**

- Create: [exact path]
- Modify: [exact path] (lines X–Y if known)
- Test: [exact path]

**Step 1: Write the failing test**

[Complete, copy-pasteable test code]

**Step 2: Write minimal implementation**

[Complete, copy-pasteable implementation code]

> **Tests:** Do not run tests per task. Tests execute in Final Verification (quality gates) after all tasks complete.

---

## Task N: Error Handling — [Scenario Name]

**Spec reference:** §[N] — [Error scenario description] (if applicable)

**Step 1: Write the failing test**

[Test that expects the error]

**Step 2: Write minimal implementation**

[Implementation code]

> Same 2-step TDD pattern as above.

---

## Final Verification (after all tasks complete)

Run full quality gates once. If any check fails: fix the issues, then re-run the full gate. Repeat until all pass. Never re-run without applying fixes first.

```
[Quality gate commands here — copy from plan header]
```



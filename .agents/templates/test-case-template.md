# <Topic> — Automation Test Cases

**Date:** YYYY-MM-DD
**Status:** Draft | Approved
**Scope:** [Feature, bug ID, or area being tested]
**Related:** [Optional: link/path to design doc, plan, PR, or issue]
**Resources:** [Optional: list attached requirement/spec files used to generate these TCs — include relative paths]
**Source:** Resource-based | Codebase-based
**Coverage notes:** [Optional: explain if a negative case is N/A]

---

## Planning checklist (before Draft is ready for review)

- [ ] **All** relevant TCs generated — exhaustive coverage for the scope, each covering a **distinct** behavior
- [ ] **No duplicate scenarios** — pairs reviewed; **Summary** rows are not redundant
- [ ] Cases are **feature- and project-specific** (concrete routes, labels, links to **Related** docs)
- [ ] Every TC is classified **🟢 or 🔴** — no TC is missing its marker
- [ ] **Coverage notes** explains any intentional scope exclusions
- [ ] Environment table has Base URL and auth approach
- [ ] Each TC has acceptance criteria and expected result aligned with 🟢/🔴 intent
- [ ] Each TC has **Test data** (concrete inputs or **None** / see Environment)
- [ ] Each TC has **Postconditions** (expected system state after the case; or **N/A** with reason)
- [ ] **Executor rules (MCP)** section is present
- [ ] **Given / When / Then** filled for TCs where the Steps table alone is hard to scan
- [ ] Each TC has a **Final action** (teardown) or **N/A** with reason
- [ ] **Screenshots & reports** (suite-level) is present; no per-TC **Evidence** blocks in this doc
- [ ] **Problems & solutions** lists every blocker (or states "None")
- [ ] **Resource-based only:** **Resources** field lists all source files; every testable item from resources has a corresponding TC

---

## Environment

| Key             | Value                                                   |
| --------------- | ------------------------------------------------------- |
| Base URL        | e.g. http://localhost:5173                              |
| API (if needed) | e.g. http://localhost:8000                              |
| Auth            | [None / test user / env var name — never paste secrets] |
| Data            | [Suite-wide seed / DB fixture — not per-field inputs]   |

Per-TC **Test data** below holds **this case's** inputs; use **Environment → Data** for shared setup only.

---

## Executor rules (MCP)

Document-level defaults for MCP execution. Follow **`using-playwright-mcp`**; adjust only if this document needs different behavior.

- Take **`browser_snapshot`** once at the start of each TC. Use `ref` values from the latest snapshot. On element mismatch/stale-ref error, take a new snapshot and **retry** the step.
- After **navigate** or actions that trigger **async load**: `browser_wait_for` and/or snapshot again before asserting the next UI state.
- If the **expected control or text is missing**: **stop**, capture screenshot, add or update **Problems & solutions** — do **not** guess clicks or refs.
- **Final action** — after assertions and evidence, every TC must end with the documented teardown. Do not leave dirty UI state for the next case.
- **Screenshots:** Playwright MCP writes to repo-root **`output/`** with whatever filename it returns. **Do not** embed images in this doc — put `![alt](../../output/<filename>.png)` in the **test report** only (see **Screenshots & reports** below).

---

## Screenshots & reports (suite-level)

Define **once** for the whole document — do **not** repeat per-TC **Evidence** sections.

| Rule                  | Detail                                                                                                                                   |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| **During execution**  | Use `browser_take_screenshot`; note the returned path/filename under `output/`. No required rename pattern.                              |
| **Where proof lives** | **`docs/test_results/…-report.md`** — embed the **same** basename: `![alt](../../output/<filename>.png)`                                 |
| **After a run**       | Add **`**Report:**` `docs/test_results/…-report.md`** below **Status** only. Do **not** paste screenshots or run results into this file. |

From `docs/test_cases/`, **`../../output/file.png`** points at repo-root `output/` (do **not** use `output/file.png` inside `![]()` — preview breaks).

---

## Summary (🟢 Positive / 🔴 Negative)

Each **Title** must be unique and describe a **single** verifiable outcome. Generate **all** relevant cases — exhaustive coverage.

| ID     | Scenario | Title | Priority | Risk |
| ------ | -------- | ----- | -------- | ---- |
| TC-001 | 🟢       | …     | P0       | …    |
| TC-002 | 🔴       | …     | P0       | …    |
| TC-003 | 🟢       | …     | P1       | …    |
| TC-00N | …        | …     | …        | …    |

> Add as many rows as needed — do not cap at a fixed number.

---

## 🟢 TC-001: <short title>

**Priority:** P0 | P1 | P2
**Type:** happy path | edge case | regression

**Preconditions**

- [ ] …

**Test data**

- … (specific inputs, files, role — placeholders + env var names only; **no secrets**)
- Or: **None** (covered by Environment / preconditions only)

**Given / When / Then** (optional — use when Steps are long or need a quick-glance summary)

- **Given** … (context)
- **When** … (the triggering user action)
- **Then** … (observable outcome — should match **Expected result**)

**Acceptance criteria**

- …
- …

**Steps**

| #   | Action           | Expected result | MCP execution notes                                               |
| --- | ---------------- | --------------- | ----------------------------------------------------------------- |
| 1   | Open …           | …               | `browser_navigate` → `browser_snapshot`                           |
| 2   | Click …          | …               | From snapshot, `browser_click` with `ref` for accessible name "…" |
| 3   | …                | …               | `browser_fill` / `browser_wait_for` as needed                     |
| …   | **Final action** | …               | Teardown per **Final action** below                               |

**Final action** (required)

- **What to do after evidence:** e.g. "Success path closes modal automatically — **N/A**" / "Click **Cancel** to discard draft" / "Delete created row `…`" / "Navigate to `/` to reset context"
- **N/A** only when there is no dirty state and nothing remains open (explain in one line)

**Expected result (overall)**

- …

**Postconditions**

- After a **PASS**, the system is in a known state: … (e.g. URL, visible entity, persisted data described without secrets)
- After **Final action**: neutral baseline for the suite
- Or: **N/A** — … (e.g. read-only smoke; state unchanged)

---

## 🔴 TC-002: <short title>

**Priority:** P0 | P1 | P2
**Type:** negative / validation | security | boundary | edge

**Preconditions**

- [ ] …

**Test data**

- … (invalid input, wrong role, boundary value — **no secrets**)
- Or: **None**

**Given / When / Then** (optional)

- **Given** …
- **When** …
- **Then** … (expected controlled failure — align with **Acceptance criteria**)

**Acceptance criteria**

- User sees [specific error / no submit / no navigation] — **not** a generic "error"

**Steps**

| #   | Action           | Expected result | MCP execution notes                                                                         |
| --- | ---------------- | --------------- | ------------------------------------------------------------------------------------------- |
| 1   | …                | …               | …                                                                                           |
| …   | **Final action** | …               | After screenshot of expected error: **Cancel** / **Discard** / revert fields / close dialog |

**Final action** (required)

- **What to do after evidence:** typically abandon unsaved invalid edits (e.g. **Cancel** on the form/modal) or reset fields
- **N/A** only when the case leaves no dirty state (rare for 🔴); explain

**Expected result (overall)**

- …

**Postconditions**

- After a **PASS**, the controlled failure state holds: … (e.g. form still open, field error visible, no navigation)
- After **Final action**: UI returned to neutral (no orphan dirty state)
- Or: **N/A** — …

---

<!-- Repeat the TC-00N block above for each additional test case -->

---

## Problems & solutions (blockers)

| Problem | Proposed solution | Status          |
| ------- | ----------------- | --------------- |
| …       | …                 | Open / Resolved |

---

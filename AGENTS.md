# AGENTS.md — AI Workflow (archisider)

This repository is the **AI Workflow** workspace itself (skills, templates, and docs). `AGENTS.md` is the **source of truth** for how agents should operate in this repo.

## Pipeline Overview

**Workflow:** brainstorming → writing-plans → subagent-driven-development (or executing-plans) → finishing-a-development-branch

## Installation (Cursor)

Install Superpowers plugin in Cursor Agent chat:

```
/plugin-add superpowers
```

## Commands (Skills)

| Command                       | Skill                                      | When to Use                                                                                                                              |
| ----------------------------- | ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `/brainstorm`                 | superpowers:brainstorming                  | Before any creative work; design exploration. Auto-invokes `generate-automation-tests` when goal is testing                              |
| `/write-plan`                 | superpowers:writing-plans                  | After design approved; create implementation plan                                                                                        |
| `/execute-plan`               | superpowers:executing-plans                | Execute plan in batches with review checkpoints                                                                                          |
| `/subagent-dev`               | superpowers:subagent-driven-development    | Execute plan with subagent per task (same session)                                                                                       |
| `/git-worktree`               | superpowers:using-git-worktrees            | Create isolated workspace before feature work                                                                                            |
| `/debug`                      | superpowers:systematic-debugging           | 4-phase root-cause debugging                                                                                                             |
| `/tdd`                        | superpowers:test-driven-development        | RED-GREEN-REFACTOR during implementation                                                                                                 |
| `/finish-branch`              | superpowers:finishing-a-development-branch | When all tasks complete; merge/PR/keep/discard                                                                                           |
| `/code-review`                | superpowers:requesting-code-review         | Request review against plan between tasks                                                                                                |
| `/generate-release-artifacts` | generate-release-artifacts                 | Changelog, commit message, PR title/description                                                                                          |
| `/context-hub`                | using-context-hub                          | Fetch curated API/SDK docs (OpenAI, Stripe, etc.) before writing code; fallback to Context7                                              |
| `/postgresql-mcp`             | using-postgresql-mcp                       | Query PostgreSQL via MCP (counts, schema, EXPLAIN, natural-language SQL)                                                                 |
| `/playwright-mcp`             | using-playwright-mcp                       | Browser automation and UI verification via Playwright MCP                                                                                |
| `/generate-automation-tests`  | generate-automation-tests                  | Resource confirmation gate → exhaustive UI scenario docs → Playwright MCP run → report. Credential env read requires explicit permission |
| `/synthesize-requirements`    | requirement-synthesis                      | Google Sheets → structured requirements Markdown via spec-xlsx-mcp → `docs/requirements/`                                                |
| `/uat-mcp`                    | using-uat-mcp                              | Read UAT/bug lists from Google Sheets via uat-mcp → `docs/uat-bugs/` (spec cross-check + optional Playwright)                            |
| `/fix-uat-bugs`               | fix-uat-bugs                               | Auto-fix `needs_fix` bugs from the synced list → verify with Playwright → update Sheet + Markdown                                        |

## Workspace Structure

This repo intentionally contains the workflow building blocks:

```
Workspace/
├── .agents/            # Skills, templates, and common rules (Codex + Cursor-friendly)
├── docs/               # Documentation + workflow artifacts
│   ├── plans/          # Design docs and implementation plans (this repo commits examples)
│   ├── test_cases/     # Optional: UI automation scenario docs
│   ├── test_results/   # Optional: UI automation execution reports
│   └── lessons.md      # Repo-specific rules and past corrections
└── README.md           # Entry point
```

## Workflow

1. **Start a feature/change:** `/brainstorm` or "Help me plan this change"
2. **Design approved:** `/write-plan` → saves to `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-plan.md`
3. **Implement:** When on main/develop, run `/git-worktree` first. Then `/subagent-dev` or `/execute-plan`
4. **Complete:** `/finish-branch`

## Terminal Commands (Platform-Aware)

Use platform-appropriate syntax for all terminal commands. See `.agents/rules/terminal-platform-aware.mdc`.

- PowerShell: `;` and `2>$null`
- bash/zsh: `&&` and `||`

## Agent Behavior Rules (Repo Overrides)

These are *repo-specific* rules on top of the base workflow:

1. **Docs-first changes:** Prefer updating docs/templates over adding new tooling.
2. **Keep references consistent:** If you update skills/templates, also update `README.md`, `docs/WORKFLOW.md`, and `docs/README.md` when relevant.
3. **Read lessons first:** If `docs/lessons.md` exists, read it at the start of every session.
4. **No placeholder plans:** Plans/design docs must use real file paths and real commands; no `TODO(customize)` left behind.

## Quality Gates (This Repo)

Documentation-only repo: keep gates lightweight and runnable everywhere.

- Verify required files + key references:
  - `test -f AGENTS.md && test -f CLAUDE.md && test -f docs/lessons.md`
  - `rg -n '\\.agents/rules/terminal-platform-aware\\.mdc' AGENTS.md CLAUDE.md`
- Verify templates were actually customized (no copy-instructions left):
  - `if rg -n "Copy this f""ile" AGENTS.md CLAUDE.md docs/lessons.md; then exit 1; fi`

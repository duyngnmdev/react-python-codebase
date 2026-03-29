# AI Workflow

This is the base workflow for agentic development, built on [Superpowers](https://github.com/obra/superpowers). Copy or symlink this AI Workflow into your project so it can use the same pipeline (Cursor: `.cursor/`; Codex: `.agents/` where applicable).

## Quick Start

1. **Install Superpowers** (one-time): In Cursor Agent chat, run `/plugin-add superpowers`.
2. **Install Context Hub** (optional): Run `npm install -g @aisuite/chub` for curated API/SDK docs.
3. **Start a feature**: Say "help me plan this feature" or run `/brainstorm`.
4. **After the design is approved**: Run `/write-plan`, which saves to `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-plan.md`.
5. **Implement**: Run `/git-worktree` to create an isolated workspace, then run `/subagent-dev` or `/execute-plan`.
6. **Complete**: Run `/finish-branch` to merge, open a PR, keep the branch, or discard it.

## AI Workflow Skills

Workspace skills in `.agents/skills/` provide project-agnostic workflows. Override them per project as needed:

| Skill                           | Purpose                                                                                                       |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| **brainstorming**               | Design exploration; uses chub, Ref, Context7, Exa for research                                                |
| **writing-plans**               | Bite-sized tasks with file paths, TDD phases, quality gates                                                   |
| **executing-plans**             | Execute plan in batches with human checkpoints                                                                |
| **subagent-driven-development** | Subagent per task (same session)                                                                              |
| **using-context-hub**           | Fetch curated API/SDK docs (OpenAI, Stripe, etc.) before writing code                                         |
| **generate-release-artifacts**  | Changelog, commit message, PR title/description → `docs/release-drafts/`                                      |
| **generate-automation-tests**   | Draft UI automation test cases for Playwright MCP → **Approved** + explicit run auth → MCP execution → report in `docs/test_results/`; each TC has **Final action (teardown)** or **N/A** |
| **requirement-synthesis**       | Synthesize structured Markdown requirements from Google Sheets via spec-xlsx-mcp → `docs/requirements/`       |
| **using-uat-mcp**               | Read UAT/bug lists from Google Sheets via uat-mcp → `docs/uat-bugs/` (spec cross-check + optional Playwright) |
| **fix-uat-bugs**                | Auto-fix `needs_fix` bugs from the synced list → verify with Playwright → update Sheet + Markdown            |

## Commands

| Command                       | Purpose                                                                       |
| ----------------------------- | ----------------------------------------------------------------------------- |
| `/brainstorm`                 | Design exploration; applies chub, Ref, Context7, Exa for research             |
| `/write-plan`                 | Create bite-sized implementation plan                                         |
| `/execute-plan`               | Execute plan in batches                                                       |
| `/subagent-dev`               | Subagent per task (same session)                                              |
| `/git-worktree`               | Create isolated workspace                                                     |
| `/context-hub`                | Fetch curated API/SDK docs before writing code; fallback to Context7          |
| `/debug`                      | Systematic root-cause debugging                                               |
| `/tdd`                        | RED-GREEN-REFACTOR                                                            |
| `/finish-branch`              | Complete development branch                                                   |
| `/code-review`                | Request review against plan                                                   |
| `/generate-release-artifacts` | Changelog, commit message, PR title/description for current or branch changes |
| `/postgresql-mcp`             | Query PostgreSQL via MCP (optional)                                           |
| `/playwright-mcp`             | Browser automation via Playwright MCP (optional)                              |
| `/generate-automation-tests`  | Playwright MCP UI automation: test-case docs (Draft → Approved), run, report, **Final action** per TC |
| `/synthesize-requirements`    | Google Sheets → structured requirements Markdown via spec-xlsx-mcp            |
| `/uat-mcp`                    | Read UAT/bug lists from Google Sheets via uat-mcp → `docs/uat-bugs/`          |
| `/fix-uat-bugs`               | Auto-fix `needs_fix` bugs from `docs/uat-bugs/` and write back verification   |

## Docs Location

- Design docs: `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-design.md`
- Implementation plans: `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-plan.md`
- Requirements: `docs/requirements/YYYY-MM-DD-<slug>/YYYY-MM-DD-<slug>-requirements.md` (from `/synthesize-requirements`)
- UAT bug list: `docs/uat-bugs/uat-bug-list-YYYY-MM-DD.md` (from `/uat-mcp`, `/fix-uat-bugs`)
- Release drafts: `docs/release-drafts/` (changelog, PR drafts from `/generate-release-artifacts`)
- Feature test cases: `docs/test_cases/YYYY-MM-DD-NNNNNN-<topic>-test-case.md` (Draft/Approved, then run). Each case includes **Executor rules**, **Test data**, **Postconditions**, and **Final action (teardown)**.
- Test execution reports: `docs/test_results/YYYY-MM-DD-NNNNNN-<topic>-report.md` (embed screenshots via paths relative to the report file; see skill **Evidence paths in Markdown**)
- Lessons: `docs/lessons.md` (project-specific rules and prior corrections)

**Note:** `docs/plans/` and `docs/release-drafts/` may be excluded from version control per project. Workflow artifacts are generated locally.

## Terminal Commands

Use the syntax appropriate for your platform. See `.agents/rules/terminal-platform-aware.mdc`:

- **PowerShell:** `;` and `2>$null`
- **bash/zsh:** `&&` and `||`

# CLAUDE.md — Superpowers Workflow

> Copy this file to your project root as `CLAUDE.md`. Customize for your project.

This workspace uses [Superpowers](https://github.com/obra/superpowers) for agentic development: brainstorming, bite-sized plans, TDD, and subagent-driven implementation.

## Pipeline

```
brainstorming → design approved → writing-plans → subagent-driven-development OR executing-plans → finishing-a-development-branch
```

## Source of Truth

- Orchestrator: `AGENTS.md`
- Plans: `docs/plans/` (design docs and implementation plans)
- Lessons: `docs/lessons.md` (optional — project-specific rules)
- Worktree directory: `.worktrees/` (project-local). Verify ignored before creation.

## Terminal Commands

Use platform-appropriate syntax for all terminal commands. Check `user_info` (OS, Shell). Copy `.agents/rules/terminal-platform-aware.mdc` to project. PowerShell: `;` and `2>$null`. bash: `&&` and `||`.

## Agent Behavior Rules

1. **Plan before build** — 3+ steps or architectural decisions → plan mode first
2. **Subagent strategy** — Offload research and parallel work to subagents
3. **Self-improvement** — Update `docs/lessons.md` after user corrections (if present)
4. **Verification** — Prove it works before marking done
5. **Elegance** — For non-trivial changes, ask "Is there a more elegant way?"
6. **Autonomous bug fixing** — Fix bugs without hand-holding
7. **Simplicity** — Minimal code; root causes; senior standards

## Workflow

- **New feature**: `/brainstorm` or "help me plan X" → design → `/write-plan` → (if on main/develop: `/git-worktree`) → `/subagent-dev` or `/execute-plan` → `/finish-branch`
- **Bug fix**: Fix directly; use `/debug` for systematic root-cause analysis
- **Research**: When brainstorming, apply chub (for API docs), Ref, Context7, Exa when available

## Context Hub & MCP (Optional)

- **Context Hub (chub):** `npm install -g @aisuite/chub` — `/context-hub` fetches curated API/SDK docs before writing code. Use for OpenAI, Stripe, Anthropic, etc.
- **PostgreSQL MCP** — When project uses PostgreSQL: `/postgresql-mcp` for counts, schema, EXPLAIN, natural-language SQL. Override `using-postgresql-mcp` with project tables.
- **Playwright MCP** — When project has web UI: `/playwright-mcp` for browser automation. Override `using-playwright-mcp` with base URLs and key pages.
- **UI automation scenarios** — `/generate-automation-tests`: scenario markdown in `docs/test_cases/` → Approved → MCP run → `docs/test_results/`; distinct from ad-hoc `/playwright-mcp`. Each TC specifies **Final action (teardown)**.
- **Requirements (Google Sheets)** — `/synthesize-requirements` (spec-xlsx-mcp) writes structured specs to `docs/requirements/`.
- **UAT (Google Sheets)** — `/uat-mcp` reads UAT/bug lists (uat-mcp) → `docs/uat-bugs/`; `/fix-uat-bugs` fixes all `needs_fix` and can write verification back to the Sheet.

## Quality Gates (Define for Your Project)

Replace with your project's commands. Use syntax for user's OS (PowerShell: `;` | bash: `&&`):

- **Backend (Python):** `cd backend; uv run ruff check .; ...` (PowerShell) or `cd backend && uv run ruff check . && ...` (bash)
- **Frontend (Node):** `yarn lint; yarn build; yarn test` (PowerShell) or `yarn lint && yarn build && yarn test` (bash)
- **Other:** Adapt to your stack (cargo test, go test, etc.)

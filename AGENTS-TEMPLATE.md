# AGENTS.md — Superpowers Workflow

> Copy this file to your project root as `AGENTS.md`. Customize the overrides section for your project.

## Pipeline Overview

**Superpowers workflow:** brainstorming → writing-plans → subagent-driven-development (or executing-plans) → finishing-a-development-branch

## Installation

Install Superpowers plugin in Cursor Agent chat:

```
/plugin-add superpowers
```

## Commands (Superpowers Skills)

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

```
Workspace/
├── docs/
│   ├── plans/           # Design docs and implementation plans
│   ├── release-drafts/  # Changelog, PR drafts
│   ├── requirements/    # Optional: synthesized requirements from /synthesize-requirements
│   ├── uat-bugs/         # Optional: synced UAT bug list + verification notes from /uat-mcp, /fix-uat-bugs
│   ├── test_cases/      # Optional: UI automation scenarios (Draft → Approved) from /generate-automation-tests
│   ├── test_results/    # Optional: execution reports after approved runs
│   └── lessons.md       # Project-specific rules (optional)
├── .worktrees/         # Git worktrees (project-local)
└── [your source dirs]
```

## Workflow

1. **Start a feature**: `/brainstorm` or "Help me plan this feature"
2. **Design approved**: `/write-plan` → saves to `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-plan.md`
3. **Implement**: When on main/develop, run `/git-worktree` first. Then `/subagent-dev` or `/execute-plan`
4. **Complete**: `/finish-branch` → merge/PR/keep/discard

## Terminal Commands (Platform-Aware)

When running or suggesting terminal commands, use syntax matching the user's OS and Shell (check `user_info`). Copy `.agents/rules/terminal-platform-aware.mdc` to project. PowerShell: `;` and `2>$null`. bash: `&&` and `||`.

## Agent Behavior Rules

- **Plan before build** — 3+ steps or architectural decisions → plan mode first
- **Subagent strategy** — Offload research and parallel work to subagents
- **Self-improvement** — Update `docs/lessons.md` after user corrections (if present)
- **Verification** — Prove it works before marking done
- **Simplicity** — Minimal code changes; find root causes

## Project Overrides (Customize for Your Project)

Add workspace skill overrides in `.agents/skills/` to customize:

- **Quality gates** — Define commands for lint, format, type-check, test
- **Spec references** — If your project has task specs (e.g. `docs/specs/`), reference them in plans
- **Branch rules** — Use worktree only when on main/develop; skip on feature branches
- **Lessons** — Path to project-specific rules (default: `docs/lessons.md`)
- **Requirements synthesis** — Conventions for `docs/requirements/` outputs (naming, translation policy, templates)
- **UAT (Google Sheets)** — Scope rules + verification note style for `/uat-mcp` and `/fix-uat-bugs`

Example override structure in `.agents/skills/`:

```
.agents/skills/
├── brainstorming/SKILL.md      # Add spec lookup paths if needed
├── writing-plans/SKILL.md      # Add quality gates, project structure
├── executing-plans/SKILL.md    # Add quality gates
├── subagent-driven-development/SKILL.md
├── using-git-worktrees/SKILL.md
├── generate-release-artifacts/SKILL.md
├── using-context-hub/SKILL.md       # Optional: project-specific doc IDs, preferred lang
├── using-postgresql-mcp/SKILL.md    # Optional: when project uses PostgreSQL MCP
├── using-playwright-mcp/SKILL.md    # Optional: when project uses Playwright MCP
├── using-uat-mcp/SKILL.md           # Optional: read UAT/bug lists from Google Sheets (uat-mcp)
└── fix-uat-bugs/SKILL.md            # Optional: auto-fix synced UAT bugs (uat-mcp + Playwright)
```

## Quality Gates (Define for Your Project)

Replace with your project's commands. Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`:

- **Backend (Python):** PowerShell `cd backend; uv run ruff check .; ...` | bash `cd backend && uv run ruff check . && ...`
- **Frontend (Node):** PowerShell `yarn lint; yarn build; yarn test` | bash `yarn lint && yarn build && yarn test`
- **Other:** Adapt to your stack (cargo test, go test, etc.)

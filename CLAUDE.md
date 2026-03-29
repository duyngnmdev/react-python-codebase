# CLAUDE.md — AI Workflow (archisider)

This repository is the **AI Workflow** workspace itself. Use this file for Claude-specific guidance. The **orchestrator / source of truth** is `AGENTS.md`.

## Pipeline

```
brainstorming → design approved → writing-plans → subagent-driven-development OR executing-plans → finishing-a-development-branch
```

## Source of Truth

- Orchestrator: `AGENTS.md`
- Workflow overview: `docs/WORKFLOW.md`
- Plans: `docs/plans/` (design docs and implementation plans)
- Lessons: `docs/lessons.md` (repo-specific rules and past corrections)
- MCP config examples: `docs/mcp-config.md`

## Terminal Commands

Use platform-appropriate syntax for all terminal commands. See `.agents/rules/terminal-platform-aware.mdc`.

- PowerShell: `;` and `2>$null`
- bash/zsh: `&&` and `||`

## Agent Behavior Rules

1. **Plan before build** — 3+ steps or architectural decisions → plan mode first
2. **Keep docs in sync** — update workflow docs when you change skills/templates
3. **Self-improvement** — add entries to `docs/lessons.md` after user corrections
4. **Verification** — use the plan’s Final Verification gates before declaring done
5. **Simplicity** — minimal changes; avoid introducing new toolchains unless requested

## Workflow

- **New change:** `/brainstorm` → (approve design) → `/write-plan` → choose `/subagent-dev` or `/execute-plan`
- **Bug fix:** Fix directly; use `/debug` if root cause is unclear
- **Research:** Prefer curated docs via `/context-hub` when integrating third-party APIs; otherwise use Ref/Context7/Exa when available


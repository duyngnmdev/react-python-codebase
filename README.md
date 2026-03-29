# How to Use the AI Workflow

This guide explains how to use the AI workflow effectively. It is based on [Superpowers](https://github.com/obra/superpowers) — project-agnostic skills for agentic development across all projects.

**Note:** The skills in this project are overrides/customizations of Superpowers. For the full list of skills (including those not overridden here, such as `/debug`, `/tdd`, `/finish-branch`, `/code-review`), see the [Superpowers repository](https://github.com/obra/superpowers).

---

## Table of Contents

- [How to Use the AI Workflow](#how-to-use-the-ai-workflow)
- [Step 1: Before You Start](#step-1-before-you-start) (includes [Terminal Commands](#terminal-commands-platform-aware))
- [Step 2: Design](#step-2-design)
- [Step 3: Plan](#step-3-plan)
- [Step 4: Execute](#step-4-execute)
- [Step 5: Complete](#step-5-complete)
- [Commands Reference](#commands-reference)
- [Skills Reference](#skills-reference)
- [Optional MCP (PostgreSQL, Playwright)](#optional-postgresql--playwright-mcp)
- [UI automation test cases (Playwright MCP)](#ui-automation-test-cases-playwright-mcp)
- [execute-plan vs subagent-dev](#execute-plan-vs-subagent-dev)
- [Project Customization](#project-customization)
- [Installation](#installation)
- [File Structure](#file-structure)
- [Documentation index (`docs/`)](docs/README.md)
- [FAQ](#faq)

---

## How to Use the AI Workflow

Follow this flow for features, refactors, or any non-trivial work:

```
/brainstorm  →  /write-plan  →  /git-worktree  →  /subagent-dev or /execute-plan  →  /finish-branch
```

**Design → Plan → Execute → Complete.** Each step has guidelines below.

For **structured UI verification** (scenario markdown, Draft → Approved, MCP-driven run, report), use **`/generate-automation-tests`** — or just ask `/brainstorm` to test a feature (it auto-invokes). See [UI automation test cases](#ui-automation-test-cases-playwright-mcp).

---

## Step 1: Before You Start

### Prerequisites

- **Superpowers:** Install in Cursor Agent chat: `/plugin-add superpowers`
- **Context Hub (chub):** `npm install -g @aisuite/chub` — curated API/SDK docs (OpenAI, Stripe, etc.). Use before writing code that integrates third-party libraries. See [using-context-hub](.agents/skills/using-context-hub/SKILL.md).
- **Recommended MCP servers** (improve research and code navigation):
  - **Ref MCP** (documentation search/read): https://docs.ref.tools/install/index
  - **Exa MCP** (web + code search): https://exa.ai/docs/reference/exa-mcp
  - **Context7 MCP** (up-to-date library docs): https://context7.com/docs/installation
  - **Repomix MCP** (repository packing, architecture analysis): https://repomix.com/guide/installation
  - **Tilth MCP** (code intelligence): tilth_search, tilth_read, tilth_files, tilth_edit, tilth_deps — prefer over Read, Grep, Glob

### MCP Quick Config

Add this to your MCP client config:

```json
{
  "mcpServers": {
    "Ref": {
      "type": "http",
      "url": "https://api.ref.tools/mcp?apiKey=YOUR_REF_API_KEY"
    },
    "exa": {
      "type": "http",
      "url": "https://mcp.exa.ai/mcp"
    },
    "context7": {
      "url": "https://mcp.context7.com/mcp",
      "headers": {
        "CONTEXT7_API_KEY": "YOUR_CONTEXT7_API_KEY"
      }
    },
    "repomix": {
      "command": "npx",
      "args": ["-y", "repomix", "--mcp"]
    },
    "tilth": {
      "args": ["tilth", "--mcp", "--edit"],
      "command": "npx"
    }
  }
}
```

Replace `YOUR_REF_API_KEY` and `YOUR_CONTEXT7_API_KEY` with your API keys.

**Guideline:** Set up MCP servers before starting; they improve brainstorming research and code navigation.

### Optional: MCP Servers (DB, Browser, Sheets)

For projects that use databases, browser automation, or Google Sheets–driven workflows:

- **PostgreSQL MCP** — Query database via MCP. Add to `.cursor/mcp.json`; see [docs/mcp-config.md](docs/mcp-config.md).
- **Playwright MCP** — Browser automation for UI verification. Add to `.cursor/mcp.json`; see [docs/mcp-config.md](docs/mcp-config.md).
- **spec-xlsx-mcp** — Google Sheets → structured requirements Markdown (`/synthesize-requirements`) → `docs/requirements/`. Config: [docs/mcp-config.md](docs/mcp-config.md).
- **uat-mcp** — Google Sheets → UAT/bug lists (`/uat-mcp`, `/fix-uat-bugs`) → `docs/uat-bugs/`. Config: [docs/mcp-config.md](docs/mcp-config.md).

Commands: `/postgresql-mcp`, `/playwright-mcp`, `/synthesize-requirements`, `/uat-mcp`, `/fix-uat-bugs`. **Config:** [docs/mcp-config.md](docs/mcp-config.md)

### UI automation test cases (Playwright MCP)

Use **`/generate-automation-tests`** for **scenario-style** UI tests (not checked-in `*.spec.ts`): Draft test cases in `docs/test_cases/` → **Status: Approved** → explicit run authorization → drive the browser with **Playwright MCP** per **`/playwright-mcp`** → report in `docs/test_results/` with embedded evidence.

- **Skill:** [.agents/skills/generate-automation-tests/SKILL.md](.agents/skills/generate-automation-tests/SKILL.md)
- **Auto-invoke:** `/brainstorm` auto-invokes this skill when the user's goal is testing/verification.
- **Resource gate:** If no requirements/specs attached, confirms with user first (codebase-based vs attach resources).
- **Distinction:** `/playwright-mcp` = ad-hoc browser steps; `/generate-automation-tests` = full workflow (cases + gates + report).
- **Coverage:** Exhaustive — all relevant 🟢 positive and 🔴 negative scenarios; each TC defines a **Final action (teardown)** or **N/A** with reason.
- **Credentials:** Never reads env file unless user explicitly requests; test docs use env var placeholders only.

### Terminal Commands (Platform-Aware)

**Avoid wrong syntax.** When running or suggesting terminal commands, use syntax that matches the user's OS and shell (check `user_info`). See [.agents/rules/terminal-platform-aware.mdc](./.agents/rules/terminal-platform-aware.mdc).

- **PowerShell:** use `;` and `2>$null` (not `&&`, `||`, or `2>nul`)
- **bash/zsh:** use `&&` and `||`
- Skills may show examples for one platform; convert to the user's platform before executing

**Docs:** [docs/rules/terminal-commands.md](docs/rules/terminal-commands.md)

---

## Step 2: Design

**Command:** `/brainstorm` or "Help me plan this feature"

### What to do

1. Start with `/brainstorm` before any creative work — features, components, refactors, config changes.
2. Answer clarifying questions one at a time.
3. Review the proposed approaches and choose one.
4. Explicitly approve the design (e.g., "proceed", "looks good", "I accept") before moving on.

### Guidelines

- **Design before code.** Do not skip to implementation.
- **Do not approve until you are satisfied.** The agent will not invoke `/write-plan` until you explicitly approve.
- **Bug fixes:** Skip brainstorming; fix directly. Use `/debug` for systematic root-cause analysis.

---

## Step 3: Plan

**Command:** `/write-plan`

### What to do

1. After design approval, run `/write-plan`.
2. Review the implementation plan in `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-plan.md`.
3. Explicitly approve the plan before execution (e.g., "proceed", "go ahead").

### Guidelines

- **Plan approval is required.** Do not invoke `/execute-plan` or `/subagent-dev` until you approve the plan.
- **If the design is still Draft or has open questions,** go back to `/brainstorm` first.
- Plans include bite-sized tasks with exact file paths and TDD phases (red → green).

---

## Step 4: Execute

**Commands:** `/git-worktree` → `/subagent-dev` or `/execute-plan`

### What to do

1. **If on main/develop:** Run `/git-worktree` to create an isolated branch. **If already on a feature branch:** Skip worktree.
2. Choose execution mode:
   - **Same session, continuous progress:** `/subagent-dev`
   - **Separate session, human checkpoints:** `/execute-plan`
3. Let the agent run tasks. For `/execute-plan`, review each batch and give feedback before the next.

### Guidelines

- **Use worktree for feature work when on main/develop.** Keeps main clean.
- **Quality gates run once after all tasks.** All of them must pass before marking the work complete.
- **Tasks are independent?** Prefer `/subagent-dev`. **Tightly coupled or want per-batch review?** Prefer `/execute-plan`.

---

## Step 5: Complete

**Command:** `/finish-branch`

### What to do

1. When all tasks are done and the quality gates have passed, run `/finish-branch`.
2. Choose: merge, open PR, or discard.

### Guidelines

- **Verify before completing.** Never mark done without proving it works.
- **Release prep:** Use `/generate-release-artifacts` for changelog, commit message, PR title/description → `docs/release-drafts/`.

---

## Commands Reference

| Command                       | What It Does                                                                                                  |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `/brainstorm`                 | Design exploration before any creative work. Auto-invokes `/generate-automation-tests` when goal is testing.  |
| `/write-plan`                 | Creates bite-sized implementation plan in `docs/plans/`.                                                      |
| `/execute-plan`               | Executes plan in batches with human checkpoints (separate session).                                           |
| `/subagent-dev`               | Executes plan with fresh subagent per task + two-stage review (same session).                                 |
| `/git-worktree`               | Creates isolated workspace before feature work.                                                               |
| `/finish-branch`              | Completes development: merge, PR, or discard.                                                                 |
| `/generate-release-artifacts` | Changelog, commit message, PR title/description → `docs/release-drafts/`.                                     |
| `/context-hub`                | Fetch curated API/SDK docs with chub before writing code for integrations. Use it for OpenAI, Stripe, Anthropic, etc. Fallback: Context7. |
| `/postgresql-mcp`             | Query PostgreSQL database via MCP. Counts, lists, schema, EXPLAIN, natural-language SQL.                      |
| `/playwright-mcp`             | Browser automation and UI verification via Playwright MCP. Test, verify, interact with web UI.                |
| `/generate-automation-tests`  | Resource confirmation gate → exhaustive UI scenario docs → Playwright MCP run → report. Credential env read requires explicit permission. |
| `/synthesize-requirements`    | Google Sheets → structured requirements Markdown via spec-xlsx-mcp → `docs/requirements/`.                    |
| `/uat-mcp`                    | Read UAT/bug lists from Google Sheets via uat-mcp → `docs/uat-bugs/` (+ spec cross-check).                    |
| `/fix-uat-bugs`               | Auto-fix `needs_fix` bugs from `docs/uat-bugs/` → verify → update Sheet + Markdown verification.              |
| `/debug`                      | 4-phase root-cause debugging.                                                                                 |
| `/tdd`                        | RED-GREEN-REFACTOR during implementation.                                                                     |
| `/code-review`                | Request review against plan between tasks.                                                                    |

---

## Skills Reference

### brainstorming

**Command:** `/brainstorm`

Explores context, asks questions, runs research (Ref, Context7, Exa MCP), proposes 2–3 approaches, writes a design doc (Draft → Approved), and invokes writing-plans after approval. **Auto-invokes `generate-automation-tests`** when the user's goal is testing/verification (Hard Gate).

**Full doc:** [.agents/skills/brainstorming/SKILL.md](.agents/skills/brainstorming/SKILL.md)

---

### writing-plans

**Command:** `/write-plan`

**Precondition:** Design doc with **Status: Approved**. Writes bite-sized tasks with file paths, TDD phases, quality gates. Saves to `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-plan.md`.

**Full doc:** [.agents/skills/writing-plans/SKILL.md](.agents/skills/writing-plans/SKILL.md)

---

### executing-plans

**Command:** `/execute-plan`

Executes the plan in a **separate session**. Batches tasks (default: 3), reports progress, waits for human feedback, and uses Tilth and Repomix for code navigation.

**Full doc:** [.agents/skills/executing-plans/SKILL.md](.agents/skills/executing-plans/SKILL.md)

---

### subagent-driven-development

**Command:** `/subagent-dev`

Executes the plan in the **same session**. Uses a fresh subagent for each task, includes two-stage review (spec compliance → code quality), and maintains continuous progress.

**Full doc:** [.agents/skills/subagent-driven-development/SKILL.md](.agents/skills/subagent-driven-development/SKILL.md)

---

### generate-release-artifacts

**Command:** `/generate-release-artifacts`

Generates changelog, conventional commit, PR title, PR description → `docs/release-drafts/`.

**Full doc:** [.agents/skills/generate-release-artifacts/SKILL.md](.agents/skills/generate-release-artifacts/SKILL.md)

---

### using-context-hub

**Command:** `/context-hub`

Fetch curated API/SDK documentation with chub before writing code. Use when integrating OpenAI, Stripe, Anthropic, or any third-party library. If chub has no match, fall back to Context7 MCP. Requires `npm install -g @aisuite/chub`.

**Full doc:** [using-context-hub/SKILL.md](.agents/skills/using-context-hub/SKILL.md)

---

### using-postgresql-mcp

**Command:** `/postgresql-mcp`

Query PostgreSQL database via MCP. Use for counts, lists, schema discovery, EXPLAIN, or natural-language SQL generation. Requires PostgreSQL MCP server configured in `.cursor/mcp.json`.

**Full doc:** [using-postgresql-mcp/SKILL.md](.agents/skills/using-postgresql-mcp/SKILL.md)

---

### using-playwright-mcp

**Command:** `/playwright-mcp`

Browser automation and UI verification via Playwright MCP. Use when testing, verifying, or interacting with the project's web UI. Requires Playwright MCP server configured in `.cursor/mcp.json`.

**Full doc:** [.agents/skills/using-playwright-mcp/SKILL.md](.agents/skills/using-playwright-mcp/SKILL.md)

---

### generate-automation-tests

**Command:** `/generate-automation-tests`

Produces **markdown UI test scenarios** (acceptance criteria, MCP-friendly steps), **Draft → Approved** gate, execution via Playwright MCP, and a **report** under `docs/test_results/`. Supports **resource-based** (from attached specs/requirements with verification checklist) and **codebase-based** generation. **Resource confirmation gate** asks user when no resources attached. **Credential policy:** never reads env file unless user explicitly requests. Each TC includes **Final action (teardown)** or documented **N/A**.

**Full doc:** [.agents/skills/generate-automation-tests/SKILL.md](.agents/skills/generate-automation-tests/SKILL.md)

---

### requirement-synthesis

**Command:** `/synthesize-requirements`

Synthesize structured, reader-facing requirements Markdown from Google Sheets via spec-xlsx-mcp. Outputs to `docs/requirements/` and keeps user-visible UI copy + identifiers verbatim while translating spec narrative to the authoring language.

**Full doc:** [.agents/skills/synthesize-requirements/SKILL.md](.agents/skills/synthesize-requirements/SKILL.md)

---

### using-uat-mcp

**Command:** `/uat-mcp`

Read UAT/bug lists from Google Sheets via uat-mcp, sync to `docs/uat-bugs/`, cross-check scope against `docs/requirements/*-requirements.md`, and (optionally) browser-verify in-scope items with Playwright MCP.

**Full doc:** [.agents/skills/using-uat-mcp/SKILL.md](.agents/skills/using-uat-mcp/SKILL.md)

---

### fix-uat-bugs

**Command:** `/fix-uat-bugs`

Auto-fix bugs marked `needs_fix` in the synced UAT bug list, verify with Playwright, and write verification back to the Sheet (plus Markdown).

**Full doc:** [.agents/skills/fix-uat-bugs/SKILL.md](.agents/skills/fix-uat-bugs/SKILL.md)

---

## execute-plan vs subagent-dev

| Aspect                | `/execute-plan`                         | `/subagent-dev`                    |
| --------------------- | --------------------------------------- | ---------------------------------- |
| **Session**           | Separate session (often in worktree)    | Same session                       |
| **Who does the work** | Single agent (you)                      | Fresh subagent per task            |
| **Human involvement** | Human-in-the-loop at every batch        | No human-in-loop between tasks     |
| **Batch size**        | Default 3 tasks; 1 for high-risk        | One task at a time                 |
| **Review**            | Quality gates only                      | Spec compliance + code quality     |
| **Progress**          | Report → wait for feedback → next batch | Continuous; controller drives flow |

**Choose `/execute-plan` when:** Separate session, review each batch, or tightly coupled tasks.

**Choose `/subagent-dev` when:** Same session, continuous progress, or mostly independent tasks.

---

## Project Customization

Override skills in `.agents/skills/` to add:

- **Terminal commands** — Copy `.agents/rules/terminal-platform-aware.mdc` to project; use platform-appropriate syntax (PowerShell: `;` | bash: `&&`)
- **Spec references** — e.g. `docs/specs/` or `backend/docs/[platform]/` for task workflows
- **Quality gates** — Use syntax for user's OS; e.g. PowerShell `cd backend; uv run ...` | bash `cd backend && uv run ...`
- **Branch rules** — Use worktree only when on `main`/`develop`; skip on feature branches
- **Lessons** — `docs/lessons.md` for project-specific rules and prior corrections
- **Context Hub** — Override `using-context-hub` with project-specific doc IDs, preferred language, output path
- **PostgreSQL MCP** — Override `using-postgresql-mcp` with project tables, soft-delete rules, example queries
- **Playwright MCP** — Override `using-playwright-mcp` with base URLs, key pages, verification scenarios
- **Automation test cases** — Override `generate-automation-tests` with product routes, locale labels, and evidence paths; keep **Final action** rules aligned with your app’s Cancel/Reset behavior
- **Requirements synthesis** — Conventions for `docs/requirements/` outputs (slugs, translation policy, templates)
- **UAT (Google Sheets)** — Override `using-uat-mcp` / `fix-uat-bugs` for scope rules and verification note style

Create `AGENTS.md` and optionally `CLAUDE.md` in the project root. See [AGENTS-TEMPLATE.md](./AGENTS-TEMPLATE.md) and [CLAUDE-TEMPLATE.md](./CLAUDE-TEMPLATE.md).

---

## Installation

### Option A: Copy to Project

Copy the `ai-workflow/` folder into your project as `.agents/skills/` (or a subfolder). Override specific skills per project.

### Option B: Symlink or Reference

Symlink or reference `ai-workflow/` from each project's `.agents/skills/` so updates propagate.

### Option C: Global Skills

Place in a shared location (e.g. `~/.agents/skills/` or `$CODEX_HOME/skills/`) and reference from projects.

---

## File Structure

```
ai-workflow/
├── README.md                    ← You are here
├── docs/
│   ├── WORKFLOW.md              ← Short pipeline + docs layout (companion to README)
│   ├── rules/
│   │   └── terminal-commands.md
│   ├── plans/                   ← Example plans may live here (optional per-repo gitignore)
│   ├── release-drafts/           ← Example outputs from /generate-release-artifacts
│   ├── requirements/             ← Example outputs from /synthesize-requirements (spec-xlsx-mcp)
│   ├── uat-bugs/                  ← Example outputs from /uat-mcp + /fix-uat-bugs (uat-mcp)
│   ├── test_cases/              ← generate-automation-tests: Draft/Approved scenario docs
│   └── test_results/          ← Execution reports (PASS/FAIL, embedded screenshots)
├── AGENTS-TEMPLATE.md           ← Copy to project root as AGENTS.md
├── CLAUDE-TEMPLATE.md           ← Copy to project root as CLAUDE.md (optional)
├── .agents/                     ← Codex skills + spec templates (optional)
│   ├── rules/
│   │   └── terminal-platform-aware.mdc   ← Copy to project .agents/rules/
│   ├── skills/
│   │   ├── brainstorming/
│   │   ├── writing-plans/
│   │   ├── executing-plans/
│   │   ├── subagent-driven-development/
│   │   ├── using-git-worktrees/
│   │   ├── generate-release-artifacts/
│   │   ├── generate-automation-tests/    ← UI scenario docs + MCP run + report
│   │   ├── using-context-hub/          ← Optional: project-specific doc IDs
│   │   ├── using-postgresql-mcp/       ← Optional: PostgreSQL MCP
│   │   ├── using-playwright-mcp/       ← Optional: Playwright MCP
│   │   ├── using-uat-mcp/              ← Optional: UAT from Google Sheets (uat-mcp)
│   │   └── fix-uat-bugs/               ← Optional: auto-fix UAT bugs (uat-mcp + Playwright)
│   └── commands/                ← Slash commands (brainstorm, write-plan, …)
```

---

## FAQ

### Which command do I use first?

**Start a feature:** `/brainstorm` or "Help me plan this feature" in Agent chat.

**Bug fix:** Fix directly; use `/debug` for systematic root-cause analysis.

### Where do plans go?

Design docs: `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-design.md` (Status: Draft → Approved)

Implementation plans: `docs/plans/YYYY-MM-DD-NNNNNN-{slug}-plan.md`

### Do I need a worktree?

**Yes** for feature work when on main/develop. Run `/git-worktree` before `/subagent-dev` or `/execute-plan`. When already on a feature branch, skip worktree.

### execute-plan vs subagent-dev — which one?

- **Same session, continuous progress:** `/subagent-dev`
- **Separate session, human checkpoints:** `/execute-plan`

### What if the agent makes a mistake?

Add it to `docs/lessons.md` in your project. Implementers and brainstormers read it at session start (if the file exists).

### How do I use PostgreSQL or Playwright MCP?

Add the MCP server to `.cursor/mcp.json` (see [docs/mcp-config.md](docs/mcp-config.md)). Override the skill in `.agents/skills/using-postgresql-mcp/` or `.agents/skills/using-playwright-mcp/` with project-specific tables, base URLs, and key pages. Then use `/postgresql-mcp` or `/playwright-mcp`.

### How do UI automation test cases work?

Run **`/generate-automation-tests`** (or `/brainstorm` — it auto-invokes when the goal is testing). If you attach requirement/spec files, TCs are generated based on those resources with a verification checklist. If not, the skill asks you to confirm (codebase-based or attach resources). Flow: Draft → approve → authorize execution → run with Playwright MCP → report in `docs/test_results/`. For pages requiring login, credentials are read from env only when you explicitly request it. See [generate-automation-tests/SKILL.md](.agents/skills/generate-automation-tests/SKILL.md).

### How do I synthesize requirements from Google Sheets?

Configure `spec-xlsx-mcp` (see [docs/mcp-config.md](docs/mcp-config.md)), then run `/synthesize-requirements`. Outputs land in `docs/requirements/`.

### How do I read UAT or auto-fix UAT bugs from Google Sheets?

Configure `uat-mcp` (see [docs/mcp-config.md](docs/mcp-config.md)). Use `/uat-mcp` to sync `docs/uat-bugs/` and classify bugs (spec cross-check + optional Playwright). Use `/fix-uat-bugs` to fix all `needs_fix` bugs and write verification back to the Sheet.

### What are quality gates?

Define them per project in `AGENTS.md` or in the plan header. Use syntax for the user's OS per `.agents/rules/terminal-platform-aware.mdc`:

- **PowerShell:** `cd backend; uv run ruff check .; uv run ruff format --check .; uv run mypy app/; uv run pytest`
- **bash:** `cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app/ && uv run pytest`
- **Node:** `yarn lint; yarn build; yarn test` (PowerShell) or `yarn lint && yarn build && yarn test` (bash)

Run **once** after all tasks complete. All must pass before marking implementation complete.

---
name: brainstorming
description: "You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation."
---

# Brainstorming Ideas Into Designs

## Overview

Help turn ideas into fully formed designs and specs through natural collaborative dialogue.

Start by understanding the current project context, then ask questions one at a time to refine the idea. For non-trivial features, run parallel research tracks before proposing approaches. Once you understand what you're building, present the design and get user approval.

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

### When the goal is verification (feature or bugfix testing)

<HARD-GATE>
If the user's goal is **testing or verification** of a feature/bugfix (e.g. "test this feature", "verify this page", "generate test cases"), you MUST **immediately invoke the generate-automation-tests skill** — do NOT continue with the brainstorming design exploration flow. This is an **auto-invoke**, not a suggestion.

**Pass along user intent modifiers:** If the user's prompt includes phrases like "no approval needed", "không cần approve", "auto-run", "from codebase", or similar, these MUST be carried through to the generate-automation-tests skill so it can:
- **Skip Phase 1** when "from codebase" is specified
- **Auto-approve and auto-execute** when "no approval needed" is specified
- **Both** when both are specified

Do NOT strip intent modifiers or re-interpret them — pass them through verbatim.
</HARD-GATE>

The **generate-automation-tests** skill handles the full workflow: resource confirmation → test case drafting → approval gate → Playwright MCP execution → report. Test artifacts live in `docs/test_cases/` and `docs/test_results/`. That skill requires every TC to define a **final action (teardown)** so the UI is left in a neutral state (e.g. cancel after validation screenshots, close dialogs when not saving).

<HARD-GATE>
Do NOT invoke any implementation skill, write any code, scaffold any project, or take any implementation action until you have presented a design and the user has approved it. This applies to EVERY project regardless of perceived simplicity.
</HARD-GATE>

<HARD-GATE>
Do NOT invoke execute-plan or subagent-driven-development until the user has explicitly approved the implementation plan. Creating the plan (writing-plans) is NOT approval. After the plan is written, present it for review and WAIT for explicit acceptance (e.g., "proceed", "I accept", "looks good", "go ahead") before starting implementation.
</HARD-GATE>

## Anti-Pattern: "This Is Too Simple To Need A Design"

Every project goes through this process. A todo list, a single-function utility, a config change — all of them. "Simple" projects are where unexamined assumptions cause the most wasted work. The design can be short (a few sentences for truly simple projects), but you MUST present it and get approval.

## Checklist

You MUST create a task for each of these items and complete them in order:

1. **Explore project context** — check files, docs, recent commits; read project specs if defined in AGENTS.md or workspace overrides
2. **Ask clarifying questions** — one at a time, understand purpose/constraints/success criteria
3. **Run research tracks** — spawn parallel subagents (Tracks A, B, and optionally C) for non-trivial features; skip for effort-S tasks with no unknowns
4. **Synthesize findings** — combine track summaries, update Fact Ledger, resolve conflicts
5. **Propose 2-3 approaches** — with trade-offs and your recommendation, informed by research
6. **Write design doc (Draft)** — save to `docs/plans/YYYY-MM-DD-NNNNNN-<topic>-design.md` with **Status: Draft**; include **Open Questions** section if clarifying questions remain
7. **Present design** — in sections scaled to their complexity, get user approval after each section; when user answers open questions, update the design doc and remove resolved questions
8. **Update design doc (Approved)** — when user explicitly approves, update the design file: set **Status: Approved**
9. **Transition to implementation** — invoke writing-plans skill to create implementation plan
10. **Plan approval gate** — present the plan for review; do NOT invoke execute-plan or subagent-dev until the user explicitly approves (e.g., "proceed", "I accept", "looks good")

## Process Flow

```dot
digraph brainstorming {
    "User request" [shape=box, style=filled, fillcolor="#74c0fc"];
    "Is goal testing / verification?" [shape=diamond];
    "Auto-invoke generate-automation-tests" [shape=doublecircle, style=filled, fillcolor="#51cf66"];
    "Explore project context" [shape=box];
    "Ask clarifying questions" [shape=box];
    "Run research tracks (parallel)" [shape=box];
    "Synthesize findings" [shape=box];
    "Propose 2-3 approaches" [shape=box];
    "Write design doc (Draft)" [shape=box];
    "Present design sections" [shape=box];
    "User approves design?" [shape=diamond];
    "Update design doc (Approved)" [shape=box];
    "Invoke writing-plans skill" [shape=doublecircle];

    "User request" -> "Is goal testing / verification?";
    "Is goal testing / verification?" -> "Auto-invoke generate-automation-tests" [label="yes"];
    "Is goal testing / verification?" -> "Explore project context" [label="no"];
    "Explore project context" -> "Ask clarifying questions";
    "Ask clarifying questions" -> "Run research tracks (parallel)" [label="non-trivial"];
    "Ask clarifying questions" -> "Propose 2-3 approaches" [label="trivial (effort S)"];
    "Run research tracks (parallel)" -> "Synthesize findings";
    "Synthesize findings" -> "Propose 2-3 approaches";
    "Propose 2-3 approaches" -> "Write design doc (Draft)";
    "Write design doc (Draft)" -> "Present design sections";
    "Present design sections" -> "User approves design?";
    "User approves design?" -> "Update design doc (Approved)" [label="yes"];
    "User approves design?" -> "Present design sections" [label="no, revise"];
    "Update design doc (Approved)" -> "Invoke writing-plans skill";
}
```

**The terminal state is invoking writing-plans.** Do NOT invoke execute-plan or subagent-driven-development. The ONLY skill you invoke after brainstorming is writing-plans. The writing-plans skill creates the plan and presents it for approval — implementation begins only after the user explicitly accepts the plan.

## The Process

### Understanding the Idea

- Check out the current project state first (files, docs, recent commits)
- At start: read `docs/lessons.md` if it exists — project-specific rules and prior corrections
- If the project has task specs (e.g. in AGENTS.md or workspace overrides), read them when the task falls within their scope
- Ask questions one at a time to refine the idea
- Prefer multiple choice questions when possible, but open-ended is fine too
- Only one question per message — if a topic needs more exploration, break it into multiple questions
- Focus on understanding: purpose, constraints, success criteria

### Research Tracks (Non-Trivial Features)

For trivial features (effort S, no unknowns in the Fact Ledger), skip to [Exploring Approaches](#exploring-approaches).

Spawn **3 Task calls in a single assistant message** to run tracks in parallel as independent subagents. Each subagent performs heavy research internally and returns only a concise structured summary. Raw search results, page contents, and intermediate reasoning must remain inside the subagent's context and **must not enter the main context window**.

Each Task call must include:

1. The research goal and specific questions to answer
2. The tools to use (listed per track below)
3. The relevant Fact Ledger items for that track
4. This exact output instruction:

> **Return ONLY a structured summary (max 500 words).
> Do not include raw search results, full page contents, or intermediate reasoning.
> Format: bullet points grouped by finding category.**

#### Source Quality Policy

**Tier 1 (preferred):** Official specifications · Official product documentation · Framework documentation
**Tier 2 (secondary):** Vendor documentation · Engineering blogs · Community technical articles

Any Tier 2 claim must be corroborated by at least one Tier 1 source before being promoted to **Verified Fact**.

---

#### Track A — Technical Feasibility & Documentation

**Research goal:** Can this feature be implemented using the current architecture and technology stack?

Before consulting external documentation, analyze the **current repository architecture and existing implementation patterns** using:

- **tilth_search** — locate implementations and patterns. Use `kind: "content"` for literal strings; `kind: "callers"` for call-site analysis
- **Repomix** — full repository snapshot for architecture-level analysis when deeper understanding is required

**Tools (priority order):**

1. `tilth_search` — locate symbol definitions, usages. Pass `context` when editing a specific file to boost nearby results
2. `repomix` — full repository snapshot for architecture-level analysis
3. **When feature involves third-party APIs/SDKs (OpenAI, Stripe, Anthropic, etc.):** run `chub search "<name>"` then `chub get <id> --lang py|js` — curated, versioned docs (Tier 1). Fallback to Ref/Context7 if chub has no match.
4. `mcp__ref__ref_search_documentation` — official documentation (include library name and feature)
5. `mcp__ref__ref_read_url` — full content of relevant documentation pages
6. `mcp__context7__query_docs` — secondary source for framework-specific examples

**Summary must include:**

1. Relevant existing patterns found in the repository
2. Official documentation guidance (with links)
3. Library capabilities and limitations
4. Integration risks
5. Recommended approach with suggested file paths

---

#### Track B — External Best Practices

**Research goal:** How have other teams solved this problem? What are the most reliable implementation patterns?

**Tools (priority order):**

1. **When feature involves third-party APIs/SDKs:** run `chub search "<name>"` then `chub get <id> --lang py|js` — curated docs first
2. `mcp__ref__ref_search_documentation` — authoritative library documentation
3. `mcp__exa__web_search_exa` — implementation guides, engineering blogs, recent references
4. `web_search` — broader technical approaches (fallback)

**Summary must include:**

1. Top 5 authoritative sources (with links)
2. 5–10 distilled best practices
3. Rejected approaches and why they were discarded
4. Clear recommendation with trade-offs

---

#### Track C — Security & Compliance _(skip if no security implications)_

When skipping, spawn only Track A + Track B.

**Research goal:** Identify risks, vulnerabilities, and compliance requirements.

**Tools:**

1. `mcp__ref__ref_search_documentation` — official security documentation for frameworks
2. `mcp__exa__web_search_exa` — OWASP guidelines, security advisories, vulnerability research
3. `tilth_search` — locate authentication, validation, sanitization code in the repository

**Summary must include:**

1. Applicable security standards
2. Potential vulnerabilities
3. Required mitigations
4. Security and compliance checklist

---

### Synthesis

After all subagents return their summaries:

1. **Combine findings** from all tracks and resolve conflicting information
2. **Update the Fact Ledger** — promote confirmed assumptions to Verified Facts; flag invalidated assumptions
3. **Produce a final recommendation** with a confidence level
4. Check whether unresolved Facts to Look Up remain — if so, perform a **targeted follow-up using a single tool call** (do not launch another full research round)

### Exploring Approaches

- Propose 2-3 different approaches with trade-offs, informed by research findings
- Present options conversationally with your recommendation and reasoning
- Lead with your recommended option and explain why

### Design Doc Template

Every design doc MUST follow the template at **`.agents/templates/design-doc-template.md`** — read it before writing.

- **Draft** — Work in progress; may have open questions or pending user approval.
- **Approved** — User has explicitly approved; safe to create implementation plan.
- When user answers open questions, update the design with their answers and remove resolved items from **Open Questions**.

### Presenting the Design

- The design doc exists as a Draft before you present; present from it
- Scale each section to its complexity: a few sentences if straightforward, up to 200–300 words if nuanced
- Ask after each section whether it looks right so far
- Cover: architecture, components, data flow, error handling, testing
- Be ready to go back and clarify when something doesn't make sense
- When user answers open questions, update the design doc and remove them from Open Questions

## After the Design

**Filename convention:** `YYYY-MM-DD-NNNNNN-<topic>-design.md`

- **YYYY-MM-DD** — today's date
- **NNNNNN** — 6-digit per-day sequence (000001, 000002, …). List `docs/plans/` for that date (files matching `YYYY-MM-DD-`), parse the numeric segment from each filename, take max + 1. If none exist, use `000001`. Do NOT use placeholders — always derive from existing files.

**Documentation lifecycle:**

1. **Draft** — After proposing approaches, write design to `docs/plans/YYYY-MM-DD-NNNNNN-<topic>-design.md` with **Status: Draft**. Include **Open Questions** if any.
2. **Approved** — When user explicitly approves, update the same file: set **Status: Approved**, clear or resolve **Open Questions**.
3. Use elements-of-style:writing-clearly-and-concisely skill if available

**Implementation:**

- Invoke the writing-plans skill only when the design has **Status: Approved**
- Do NOT invoke any other skill — writing-plans is the next step
- **Plan approval gate:** When writing-plans finishes, the plan is presented for review. Do NOT invoke execute-plan or subagent-driven-development until the user explicitly approves (e.g., "proceed", "I accept", "looks good"). Answering a clarifying question is design scope — not plan approval.

## Key Principles

- **Automation tests (Playwright MCP)** — For UI automation test specs and execution reports, use **generate-automation-tests** (or `/generate-automation-tests`), not this brainstorming checklist
- **One question at a time** — Don't overwhelm with multiple questions
- **Multiple choice preferred** — Easier to answer than open-ended when possible
- **YAGNI ruthlessly** — Remove unnecessary features from all designs
- **Research before proposing** — For non-trivial features, run tracks before suggesting approaches
- **Explore alternatives** — Always propose 2–3 approaches before settling
- **Incremental validation** — Present design, get approval before moving on
- **Be flexible** — Go back and clarify when something doesn't make sense

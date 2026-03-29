---
name: using-context-hub
description: >
  Use this skill when you need documentation for a third-party library, SDK, or API
  before writing code — e.g. "use the OpenAI API", "call the Stripe API", "use the
  Anthropic SDK", or any external service. Fetch docs with chub before answering.
  If chub has no match, fall back to Context7 MCP.
---

# Using Context Hub (chub) — API/SDK Docs

When you need documentation for a library or API, fetch it with the `chub` CLI rather than guessing from training data. This gives you current, curated API docs. If chub has no match, use Context7 MCP.

**Prerequisite:** `npm install -g @aisuite/chub` (Node.js ≥18)

**Terminal:** Use platform-appropriate syntax. See `.agents/rules/terminal-platform-aware.mdc`.

## Step 1 — Find the right doc ID

**PowerShell:**
```powershell
chub search "<library name>" --json 2>$null
```

**bash/zsh:**
```bash
chub search "<library name>" --json 2>/dev/null
```

Pick the best-matching `id` from the results (e.g. `openai/chat`, `anthropic/sdk`, `stripe/api`). If nothing matches, try a broader term or use Context7.

## Step 2 — Fetch the docs

```bash
chub get <id> --lang py
```

Use `--lang js` or `--lang ts` as needed. Omit `--lang` if the doc has only one language variant.

**Save to file (optional):**
- **PowerShell:** `chub get openai/chat --lang py -o docs/openai-docs.md`
- **bash:** same command

## Step 3 — Use the docs

Read the fetched content and use it to write accurate code. Do not rely on memorized API shapes — use what the docs say.

## Step 4 — Annotate what you learned (optional)

After completing the task, if you discovered something not in the doc — a gotcha, workaround, or project-specific detail — save it so future sessions start smarter:

```bash
chub annotate <id> "Webhook verification requires raw body — do not parse before verifying"
```

Annotations are local, persist across sessions, and appear automatically on future `chub get` calls. Keep notes concise and actionable.

## Step 5 — Give feedback (optional)

Rate the doc so authors can improve it. Ask the user before sending.

```bash
chub feedback <id> up
chub feedback <id> down --label outdated
```

Available labels: `outdated`, `inaccurate`, `incomplete`, `wrong-examples`, `wrong-version`, `poorly-structured`, `accurate`, `well-structured`, `helpful`, `good-examples`.

## Quick reference

| Goal | Command |
|------|---------|
| List everything | `chub search` |
| Find a doc | `chub search "stripe"` |
| Exact id detail | `chub search stripe/api` |
| Fetch Python docs | `chub get stripe/api --lang py` |
| Fetch JS docs | `chub get openai/chat --lang js` |
| Save to file | `chub get anthropic/sdk --lang py -o docs.md` |
| Fetch multiple | `chub get openai/chat stripe/api --lang py` |
| Save a note | `chub annotate stripe/api "needs raw body"` |
| List notes | `chub annotate --list` |
| Rate a doc | `chub feedback stripe/api up` |

## Supported libraries (examples)

chub is a registry; content grows as contributors add docs. Common IDs:

- **OpenAI:** `openai/chat`, `openai/package` (Python, JS, Go)
- **Stripe:** `stripe/api`, `stripe/package`, `stripe/payments`
- **Anthropic:** `anthropic/claude-api`, `anthropic/package`
- **React:** `react/react`, `react/react-dom`
- **LangChain:** `langchain/openai`
- **Azure OpenAI:** `azure/openai`

Run `chub search "<name>"` to discover what's available.

## Fallback

If `chub search` returns no relevant results, use **Context7 MCP** (`query_docs`) to pull current documentation.

## Project Customization

Override this skill in your project's `.agents/skills/using-context-hub/SKILL.md` to add:

- **Project-specific doc IDs** — Libraries your project uses frequently
- **Preferred language** — Default `--lang py` or `--lang js` for your stack
- **Output path** — e.g. `docs/api-docs/` for fetched docs

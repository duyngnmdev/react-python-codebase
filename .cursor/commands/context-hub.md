---
description: "Fetch curated API/SDK docs with chub before writing code. Use when integrating OpenAI, Stripe, Anthropic, or any third-party library. Fallback to Context7 MCP if chub has no match."
---

Read and follow the using-context-hub skill.

- **Before writing code** that uses a third-party API or SDK, run `chub search "<library>"` to find docs.
- **Fetch the doc** with `chub get <id> --lang py|js|ts` and use it — do not rely on memorized API shapes.
- **If chub has no match**, use Context7 MCP (`query_docs`) as fallback.
- **Terminal:** Use platform-appropriate syntax per `.agents/rules/terminal-platform-aware.mdc` (PowerShell: `2>$null` | bash: `2>/dev/null`).

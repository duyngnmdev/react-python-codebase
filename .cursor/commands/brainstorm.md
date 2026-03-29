---
description: "Use before any creative work. Explores requirements and design before implementation. Applies chub, Ref, Context7, and Exa for research when available."
---

Invoke the superpowers:brainstorming skill. When researching, **apply** these tools to enhance results when available:

- **Context Hub (chub):** `chub search "<lib>"` then `chub get <id> --lang py|js` — curated API/SDK docs (OpenAI, Stripe, etc.). Use first when feature involves third-party APIs.
- **Ref** (user-Ref): `ref_search_documentation`, `ref_read_url` — official docs, specs
- **Context7** (user-context7): `query_docs` — framework docs, code examples (fallback if chub has no match)
- **Exa** (user-exa): `web_search_exa` — implementation patterns, blog posts, recent references

When available, prefer chub for API docs, then MCP over generic web_search. Document sources in research notes.

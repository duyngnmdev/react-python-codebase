# MCP Configuration

This page covers optional MCP servers and tools for projects that use PostgreSQL, browser automation, third-party API integrations, or Google Sheets–driven workflows (requirements + UAT).

---

## Context Hub (chub) — API/SDK Docs

**When to use:** Use this before writing code that integrates with third-party APIs or SDKs (OpenAI, Stripe, Anthropic, etc.). Fetch curated, versioned docs instead of guessing from training data.

**Setup:**

1. Install globally: `npm install -g @aisuite/chub` (Node.js ≥18)
2. No MCP config is needed because chub is a CLI tool.

**Usage:**

```bash
chub search "openai"           # find docs
chub get openai/chat --lang py   # fetch Python docs
```

**Command:** `/context-hub`

**Fallback:** If chub has no match, use Context7 MCP (`query_docs`) instead.

**Docs:** [.agents/skills/using-context-hub/SKILL.md](../.agents/skills/using-context-hub/SKILL.md)

---

## PostgreSQL MCP

**When to use:** Use this for projects with a PostgreSQL database. It lets you query data, inspect schema, run EXPLAIN, and generate SQL from natural language.

**Setup:**

1. Add to `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "postgresql-mcp": {
      "command": "cmd",
      "args": ["/c", "d:\\path\\to\\postgresql-mcp\\run-mcp.bat"],
      "cwd": "d:/path/to/postgresql-mcp",
      "env": {
        "PG_HOST": "localhost",
        "PG_PORT": "5432",
        "PG_USER": "your_user",
        "PG_PASSWORD": "your_password",
        "PG_DATABASE": "your_db",
        "PG_ENV": "development",
        "PG_READ_ONLY": true,
        "PG_STATEMENT_TIMEOUT": 30000
      }
    }
  }
}
```

2. Customize `.agents/skills/using-postgresql-mcp/SKILL.md` with project-specific tables and example queries.

**Command:** `/postgresql-mcp`

---

## Playwright MCP

**When to use:** Use this for projects with a web UI. It provides browser automation for testing, verification, and interaction.

**Setup:**

1. Add to `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "playwright-mcp": {
      "command": "cmd",
      "args": ["/c", "d:\\path\\to\\playwright-mcp\\run-mcp.bat"],
      "cwd": "d:/path/to/playwright-mcp",
      "env": {
        "PLAYWRIGHT_HEADLESS": false,
        "PLAYWRIGHT_BROWSER": "chromium",
        "PLAYWRIGHT_OUTPUT_DIR": "d:/path/to/your-project/output",
        "PLAYWRIGHT_TIMEOUT": "30000",
        "NOPECHA_KEY": ""
      }
    }
  }
}
```

**NOPECHA_KEY** — Optional. This enables CAPTCHA solving (reCAPTCHA, hCaptcha, Cloudflare Turnstile, etc.) when using Chromium. Get your API key at [nopecha.com](https://nopecha.com/). Leave it empty to disable.

2. Copy `playwright-mcp/samples/skills/using-playwright-mcp/SKILL.md` to `.agents/skills/using-playwright-mcp/SKILL.md` and customize with base URLs, key pages, and verification scenarios.

**Command:** `/playwright-mcp`

---

## spec-xlsx-mcp (Google Sheets → Requirements)

**When to use:** Use this when you want to synthesize structured Markdown requirements from a Google Sheet (see `/synthesize-requirements` → `docs/requirements/`).

**Setup:**

1. Add to `.cursor/mcp.json` (adjust `command/args/cwd` to your spec-xlsx-mcp checkout):

```json
{
  "mcpServers": {
    "spec-xlsx-mcp": {
      "command": "cmd",
      "args": ["/c", "d:\\path\\to\\spec-xlsx-mcp\\run-mcp.bat"],
      "env": {
        "MCP_PROJECT_ROOT": "",
        "MCP_DEFAULT_GOOGLE_SHEET_URL": ""
      }
    }
  }
}
```

2. Ensure Google auth files are accessible to the MCP server process (common pattern: `google_auth.json` + `google_token.json` in the configured `cwd`, per that server’s docs).

**Command:** `/synthesize-requirements`

---

## uat-mcp (Google Sheets → UAT + Bug List)

**When to use:** Use this when reading UAT/bug lists from Google Sheets, syncing `docs/uat-bugs/`, and (optionally) writing verification back to the Sheet (`/uat-mcp`, `/fix-uat-bugs`).

**Setup:**

1. Add to `.cursor/mcp.json` (adjust `command/args/cwd` to your uat-mcp checkout):

```json
{
  "mcpServers": {
    "uat-mcp": {
      "command": "cmd",
      "args": ["/c", "d:\\path\\to\\uat-mcp\\run-mcp.bat"],
      "cwd": "",
      "env": {
        "UAT_SPREADSHEET_ID": "",
        "UAT_PROJECT_ROOT": ""
      }
    }
  }
}
```

2. Ensure Google auth files are accessible to the MCP server process (common pattern: `google_auth.json` + `google_token.json` in the configured `cwd`, per that server’s docs).

**Notes:**

- If your MCP entry runs the server from a tool checkout directory (not your app repo), set `UAT_PROJECT_ROOT` so `docs/uat-bugs/` is written into the consumer project.

**Commands:** `/uat-mcp`, `/fix-uat-bugs`

---

## Platform Notes

- **Windows:** Use `cmd` with `/c` and a `.bat` script path. In JSON, use paths like `d:\\path\\to\\...`; for `cwd`, use `d:/path/to/...`.
- **macOS/Linux:** Use `node` or `npx` with the MCP entry point, and adjust `command` and `args` based on the project docs.

---
name: using-playwright-mcp
description: Browser automation and UI verification via Playwright MCP. Use when the user asks to test, verify, or interact with the project's web UI.
---

# Using Playwright MCP

**Use the project's Playwright MCP server** for browser tools (e.g. `playwright`, `playwright-mcp`). Do not use cursor-ide-browser — project-specific Playwright MCP saves screenshots to the project's output directory and works across IDEs.

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

## Interaction Model: Accessibility Tree First

**Always use `browser_snapshot()` before interacting with elements.** Mutation tools (click, type, fill, navigate) auto-return updated snapshots.

The snapshot returns a structured accessibility tree with `ref` IDs:

```
- nav "Main Menu"
  - a "Dashboard" [ref=e1]
  - a "Settings" [ref=e2]
- h1 "Page Title" [ref=e3]
- tablist
  - tab "Tab 1" [selected] [ref=e4]
  - tab "Tab 2" [ref=e5]
```

Use `ref` IDs for interactions — never CSS selectors:
- `browser_click(ref="e4")` — click element by ref
- `browser_fill(ref="e10", value="hello")` — clear and fill

---

## Tools

| Tool | Parameters | Returns | Description |
|------|------------|---------|--------------|
| `browser_navigate` | `url` | Snapshot | Navigate to URL |
| `browser_snapshot` | — | Snapshot | Get accessibility tree with ref IDs |
| `browser_click` | `ref` | Snapshot | Click element |
| `browser_type` | `ref`, `text`, `submit=False` | Snapshot | Type text (appends) |
| `browser_fill` | `ref`, `value` | Snapshot | Clear and replace text |
| `browser_hover` | `ref` | Snapshot | Hover over element |
| `browser_select_option` | `ref`, `value` | Snapshot | Select dropdown option |
| `browser_press_key` | `key` | Snapshot | Press keyboard key |
| `browser_take_screenshot` | `full_page=False`, `highlight_refs=None`, `highlight_mode="auto"` | File path | Save screenshot. Use `full_page=True` for evidence. `highlight_refs` draws red rectangles on refs; `highlight_mode="union"` merges into one box |
| `browser_evaluate` | `expression` | JS result | Execute JavaScript |
| `browser_wait_for` | `text=""`, `timeout=30000` | Snapshot | Wait for text or network idle |
| `browser_scroll` | `x=0`, `y=0`, `direction="down"`, `amount=3` | Snapshot | Scroll page (use before click if element obscured) |
| `browser_handle_dialog` | `accept=True`, `prompt_text=""`, `delay_ms=0` | Status | Handle next alert/confirm/prompt (call before trigger) |
| `browser_resize` | `width`, `height` | Snapshot | Resize viewport for responsive testing |
| `browser_close` | — | Confirmation | Close browser |
| `browser_tab_new` | `url=""` | Snapshot | Open new tab |
| `browser_tab_list` | — | Tab list | List open tabs |
| `browser_tab_select` | `index` | Snapshot | Switch tab |
| `browser_tab_close` | — | Confirmation | Close current tab |
| `browser_file_upload` | `ref`, `paths` | Snapshot | Upload files |
| `browser_pdf` | — | File path | Export page as PDF |
| `browser_console_messages` | `clear=False` | Text | Captured console messages (log, warn, error) |
| `browser_network_requests` | `clear=False` | Text | Captured network requests (method, URL, status) |

---

## Project Customization

Override this skill in your project's `.agents/skills/using-playwright-mcp/SKILL.md` to add:

- **Base URLs** — Frontend (e.g. http://localhost:5173), Backend API (e.g. http://localhost:8000)
- **Key pages** — Routes and what to verify on each
- **Common verification scenarios** — Step-by-step flows for your app
- **MCP server name** — The exact server ID in `.cursor/mcp.json` (e.g. `playwright`, `playwright-mcp`)

---

## Workflow

1. `browser_navigate` → `browser_snapshot` → verify content
2. Use `browser_click` / `browser_type` / `browser_fill` as needed
3. For obscured elements: `browser_scroll` before clicking
4. Use `browser_take_screenshot` to capture evidence
5. Use `browser_console_messages` and `browser_network_requests` for debugging

---

## Integration with PostgreSQL MCP

When both MCPs are available: seed data via PostgreSQL MCP → verify display via Playwright MCP.

1. **PostgreSQL MCP:** `execute_query("INSERT INTO ...")` — seed test data
2. **Playwright MCP:** `browser_navigate` + read snapshot — verify data appears in UI
3. Produce verification report

---

## Verification Report

After every verification, produce this report:

```markdown
## Verification Report

**Target:** <URL>
**Date:** <timestamp>
**Status:** PASS | FAIL | PARTIAL

### Steps

| # | Action | Expected | Actual | Status |
|---|--------|----------|--------|--------|
| 1 | ... | ... | ... | PASS/FAIL |

### Evidence

- Screenshot: `output/<name>.png`

### Summary

<Natural language summary>
```

---

## Security Configuration (Optional)

Set in `.cursor/mcp.json` env block for the Playwright MCP server:

- **`PLAYWRIGHT_ALLOWED_ORIGINS`** — Comma-separated allowed origins (empty = allow all)
- **`PLAYWRIGHT_BLOCKED_ORIGINS`** — Comma-separated blocked origins
- **`PLAYWRIGHT_EVALUATE_MODE`** — `restricted` (default), `unrestricted`, or `disabled`
- **`PLAYWRIGHT_AUDIT_LOG`** — File path for audit logging

---

## Best Practices

1. **Snapshot before interact** — always read the snapshot before clicking or typing
2. **Use refs, not selectors** — refs from snapshots are deterministic
3. **Mutation tools auto-snapshot** — click, type, fill, navigate all return updated snapshots
4. **Scroll before click if obscured** — for nested scroll containers, use `browser_scroll` to bring the element into view before clicking
5. **Wait for dynamic content** — use `browser_wait_for` for content that loads asynchronously
6. **Short waits** — prefer incremental waits (2s snapshot check loops) over long single waits
7. **One action per call** — don't try to batch multiple clicks

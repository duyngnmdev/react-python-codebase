---
description: "Browser automation and UI verification via Playwright MCP. Use when the user asks to test, verify, or interact with the project's web UI."
---

Read and follow the using-playwright-mcp skill. Use the project's Playwright MCP server (configured in `.cursor/mcp.json`).

- **Base URLs:** Define in project override (e.g. Frontend http://localhost:5173, Backend API http://localhost:8000)
- **Workflow:** `browser_navigate` → `browser_snapshot` → verify content → `browser_click` / `browser_type` / `browser_fill` as needed
- **Obscured elements:** Use `browser_scroll` before clicking if element is not in view
- **Evidence:** Use `browser_take_screenshot` to capture verification results
- **Debugging:** Use `browser_console_messages` and `browser_network_requests` to verify no errors
- **Integration:** Can combine with PostgreSQL MCP — seed data via `execute_query`, then verify display via Playwright

---
description: "Read UAT and bug lists from Google Sheets via uat-mcp. Use when the user asks to read UAT, list bugs, fetch sheet data, or list sheets. If the user also asks to fix bugs in the same prompt (e.g. read UAT and fix all), follow using-uat-mcp then fix-uat-bugs in one run."
---

Read and follow the using-uat-mcp skill. Use the uat-mcp server (configured in `.cursor/mcp.json`).

## Quick Reference

- **Config:** MCP `cwd` + `google_auth.json` / `google_token.json` + env `UAT_SPREADSHEET_ID` (spec-xlsx style)
- **Natural language:** "Read UAT", "List bugs", "List sheets" → AI calls the right tool; "Read UAT and fix all" → full Read UAT flow then **fix-uat-bugs** skill in the same run

## When to Use

- Reading UAT: "Read UAT", "Load test cases"
- Bug list: "Show bug list", "List bugs"
- Sheet info: "What sheets are there", "List sheets"

## Workflow

- **"Read UAT" / "List bugs"** → `uat_read_uat()` — auto-finds bug sheet, returns data
- **"List sheets"** → `uat_list_sheets()` — uses config, returns tab list

## Tools

| Tool              | Purpose                                                             |
| ----------------- | ------------------------------------------------------------------- |
| `uat_read_uat`    | Read UAT/bugs. No params. Auto-finds sheet.                         |
| `uat_read_sheet`  | Read specific sheet. Params: spreadsheet_id, sheet_name, range_spec |
| `uat_list_sheets` | List all tabs. spreadsheet_id optional (from config)                |

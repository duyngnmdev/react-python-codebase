---
description: "Auto-fix UAT bugs from the synced bug list (needs_fix) via uat-mcp + Playwright. Use when the user asks to fix UAT bugs, auto-fix all bugs, or run the fix phase after Read UAT."
---

Read and follow the **fix-uat-bugs** skill. Use the **uat-mcp** server (configured in `.cursor/mcp.json`) and **Playwright MCP** for browser verification (`@playwright/mcp` — do not use a forked Playwright skill from this repo).

## Prerequisites

- Run **`uat_read_uat`** first (or ensure `docs/uat-bugs/uat-bug-list-YYYY-MM-DD.md` exists and matches the sheet).
- Consumer app reachable at bug **Reference URL** (or your test URL).
- **Editor** access to the Google Sheet if writing verification back to the sheet.

## Quick Reference

- **Config:** Same as `/uat-mcp` — `google_auth.json` / `google_token.json`, `UAT_SPREADSHEET_ID`, optional `UAT_PROJECT_ROOT` when using `uv run --directory …`.
- **Flow:** Parse bug list → fix each `needs_fix` → `uat_update_bug_verification(..., write_to_sheet=true)` → optional **`uat_add_fix_report`** → **`uat_flush_all_verifications_to_sheet()`** once at end.

## When to Use

- "Fix UAT bugs", "Auto fix all bugs", "Fix bugs in the bug list"
- After a Read UAT run with **fix intent** (can chain from `/uat-mcp` in the same session)

## Tools (uat-mcp)

| Tool                                   | Purpose                                                            |
| -------------------------------------- | ------------------------------------------------------------------ |
| `uat_read_uat`                         | Sync bug list + layout manifest (if not already done this session) |
| `uat_update_bug_verification`          | Per-bug status + note; Sheet writeback when `write_to_sheet=true`  |
| `uat_add_fix_report`                   | Optional Fix Report table in Markdown (+ Sheet rows)               |
| `uat_flush_all_verifications_to_sheet` | **Required** end-of-run: push all Verification rows to Sheet       |

See **fix-uat-bugs** skill for full rules (English notes for Sheet, no dev jargon in Sheet columns).

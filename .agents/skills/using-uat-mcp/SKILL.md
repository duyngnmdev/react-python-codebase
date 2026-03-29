---
name: using-uat-mcp
description: "Read UAT from Google Sheets via uat-mcp (spec-xlsx style: google_auth.json + google_token.json + UAT_SPREADSHEET_ID env). Syncs docs/uat-bugs + uat-sheet-layout.json. Read UAT: compare bugs to docs/requirements/*-requirements.md (spec-xlsx-mcp output), then browser-verify in-scope bugs + uat_update_bug_verification (writes Sheet). If the prompt has fix intent (e.g. read uat and fix all), hand off to fix-uat-bugs after full Read UAT flow."
---

<HARD-GATE>
When the user says "Read UAT" or "List bugs": you MUST run the FULL FLOW. Do NOT only call uat_read_uat and stop. For **each** bug: unless the Sheet already marks **out_of_scope**, **compare** the bug to **`docs/requirements/*-requirements.md`** (see **Spec cross-check** below). Use **Playwright** (using-playwright-mcp) only for bugs **in scope** after that spec step — **not** for bugs you classify as **`out_of_scope`** or **`unclear`** from spec (those get **`uat_update_bug_verification` once** with no browser). Call **`uat_update_bug_verification` exactly once per bug** unless correcting a mistake. Stopping after `uat_read_uat` = FAILURE.
</HARD-GATE>

# Using UAT MCP

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

## Browser verification (no duplicate skill in this repo)

This repository **only** ships the UAT MCP Python server and this skill. **Do not** copy a custom Playwright skill from here.

For `browser_navigate`, `browser_snapshot`, `browser_click`, etc., follow the **using-playwright-mcp** skill that comes with the **Playwright MCP** server (enable it in Cursor → MCP; typically `@playwright/mcp` or your team’s equivalent). That skill documents tool names, refs, and screenshots.

## CRITICAL — Read UAT / List bugs = FULL FLOW

If the user says **"Read UAT"**, **"List bugs"**, **"Load test cases"**, or **"Show bug list"** — do **not** only call `uat_read_uat`.

Run the **full flow**:

1. Call `uat_read_uat()` → sync `docs/uat-bugs/uat-bug-list-YYYY-MM-DD.md` (**local date**).
2. **For EACH bug** (in this order):
   - **If the Sheet already has `out_of_scope`:** no Playwright; **not required** to cross-check `docs/requirements/` (unless the user asks for an audit). Call `uat_update_bug_verification` only if you need to refresh the note in Markdown after sync.
   - **Spec cross-check (out of scope / unclear)** — when the bug is **not** out_of_scope on the Sheet:
     - Read specs under **`{project_root}/docs/requirements/*-requirements.md`** (produced by **spec-xlsx-mcp**). **Pick a file:** (1) Sheet column with a slug/screen segment matching the filename (e.g. `exclusion-settings`) if present; (2) else URL / title / Steps; (3) else keyword search across multiple `*-requirements.md` files.
     - Compare Title / Steps / Expected to sections/tables in the spec (No / Item / headings). Call **spec-xlsx-mcp** tools only if files are missing or requirements need regenerating.
     - **`out_of_scope`** — request is not in the signed spec or contradicts scope; **note required:** **filename + heading or table row** (or state clearly that you scanned `*-requirements.md` and found no matching item).
     - **`unclear`** — spec touches the topic but is **not detailed enough** to decide; **note** explains the gap (**do not** use `out_of_scope` for “spec is thin”).
     - **In scope** — continue: Playwright following Steps → Actual vs Expected (**using-playwright-mcp**). Do **not** use `out_of_scope` for app defects when the spec already describes the behavior — use `needs_fix` / `pass` / etc.

- **`uat_update_bug_verification`:** at most **once** per bug (unless fixing an error). After spec, if **`out_of_scope`** or **`unclear`** → call **immediately**, **no** Playwright. If **in scope** → after Playwright, call **once** with `pass` / `needs_fix` / `non_bug` / `duplicate` as usual. In **Read UAT** flow, keep `write_to_sheet=false` (default) so this updates Markdown only.

3. Report in chat.

## Auto-fix handoff (intent-based)

When the same user request includes clear **fix intent** (for example: "fix", "auto-fix", "fix all", "read uat and fix all"), continue in the **same run** after the Read UAT full flow. Execute the **fix-uat-bugs** skill for the fix phase (do not require a separate `/fix-uat-bugs` command):

1. Parse the active `docs/uat-bugs/uat-bug-list-YYYY-MM-DD.md`.
2. Auto-fix **all bugs currently marked `needs_fix`**.
3. Verify each fix, then call `uat_update_bug_verification(..., write_to_sheet=true)` per bug.
4. Finish with `uat_flush_all_verifications_to_sheet()` once.

If there is **no fix intent**, stop after the Read UAT full flow and report results only.

**Status mapping (note):** Tool tokens `pass` / `fixed` / `needs_fix` / `unclear` / `non_bug` / … are written in Markdown Verification using **human labels**: **`pass` and `fixed` both render as “Fixed”** (always include **root cause** or retest proof in **`note`**, English); **`unclear` and `non_bug` both render as “Not a bug”** in the cell (prefer tool `non_bug` when the decision is “not a defect”). FAIL→`needs_fix`; duplicate→`duplicate` (note: duplicate of Bug #N); out of scope→`out_of_scope` (**note:** cite spec file + section). **All `note` text for Google Sheet must be English.**

## When to Use

Apply this skill when the user asks about:

- Reading UAT: "Read UAT", "Load test cases" — **full flow** (sync + spec cross-check + in-scope browser verify + update)
- Bug list: "Show bug list", "List bugs" — **full flow** (same)
- Sheet info: "What sheets are there", "List sheets"
- Any request to fetch data from the UAT Google Sheet

- **Project root** (OAuth + **`docs/uat-bugs/`**): **`UAT_PROJECT_ROOT`** or **`MCP_UAT_PROJECT_ROOT`** if set; otherwise process **`cwd`**. If **`mcp.json`** uses **`uv run --directory …/uat-mcp`**, the child process **`cwd`** is often **uat-mcp** — set **`UAT_PROJECT_ROOT`** to the consumer app path so bug lists and **`uat-sheet-layout.json`** land in the right repo.
- **MCP `cwd`:** often the consumer app folder (for **`google_auth.json`** / **`google_token.json`**). With **`--directory`**, set **`env.UAT_PROJECT_ROOT`** to that **same** absolute path (see README §7 example: **scout-automatic-system** + **uat-mcp**).
- **Env on the MCP server:** **`UAT_SPREADSHEET_ID`** or **`MCP_UAT_SPREADSHEET_ID`** (required for `uat_read_uat` / `uat_sync_to_file` / `uat_list_sheets` unless the tool is called with an explicit **`spreadsheet_id`** argument).
- Optional env: **`GOOGLE_CLIENT_SECRET_PATH`**, **`MCP_GOOGLE_CLIENT_SECRET_PATH`**, **`GOOGLE_OAUTH_TOKEN_PATH`**, **`MCP_GOOGLE_OAUTH_TOKEN_PATH`** (see repo README).
- **Spec docs for scope:** Read UAT expects readable **`docs/requirements/*-requirements.md`** under the same **project root** as **`docs/uat-bugs/`**. Enable **spec-xlsx-mcp** in the consumer workspace when you need to **regenerate** those files; you do not need to call it on every bug if Markdown is already on disk.

The **Google account** you sign in with must access the spreadsheet; **Editor** is needed for **`uat_add_fix_report`** Sheet writeback. First Sheets call may open the browser once.

Sheet discovery is automatic — the tool finds the bug/UAT sheet by name keywords.

## Natural Language → Tool Mapping

| User says                                                      | Action                                                                                                                             |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| "Read UAT" / "List bugs" / "Load test cases" / "Show bug list" | **FULL FLOW** — `uat_read_uat` + cross-check **`docs/requirements/`** + Playwright (in-scope bugs) + `uat_update_bug_verification` |
| "Read UAT and fix all" / "Load test cases then fix"            | **FULL FLOW + AUTO-FIX HANDOFF** — run Read UAT full flow, then auto-fix **all `needs_fix`** in the active bug list                |
| "Fix UAT bugs" / "Auto fix all bugs"                           | Auto-fix flow for all `needs_fix` bugs                                                                                             |
| "List sheets" / "What sheets are there"                        | `uat_list_sheets`                                                                                                                  |
| "Read sheet X" (specific)                                      | `uat_read_sheet`                                                                                                                   |

**Interpret intent.** "Read UAT" or "List bugs" means the full flow (see **CRITICAL** above). If the same prompt also includes fix intent, run the auto-fix handoff immediately after full flow.

## Tools

### uat_read_uat

Read UAT/bug data and sync to `docs/uat-bugs/uat-bug-list-YYYY-MM-DD.md` (**local date**). Also writes `docs/uat-bugs/uat-sheet-layout.json` (headers + tab) for Sheet writeback. No parameters. Uses config; auto-finds bug/UAT sheet. Rewrites file to mirror Sheet; preserves Verification when possible.

### uat_read_sheet

Read rows from a specific sheet. Use when the user names a sheet.

- **spreadsheet_id:** From URL `.../d/{id}/edit`
- **sheet_name:** Tab name
- **range_spec:** Optional A1 range (e.g. `A1:G10`)

### uat_list_sheets

List all sheet tabs. Uses config when spreadsheet_id is omitted.

- **spreadsheet_id:** Optional; from config when empty

### uat_add_fix_report

Add Fix Report to the active bug list file. **Also writes each row to Google Sheet** after auto-fix: **short** status (`Fixed`, `In Progress`, `Pending`, …) from `result`; **`action`** text to a **Comment / Note** column if detected (**`action` is copied verbatim** — **English only**; **plain, tester/PM-facing** language; no file paths or component/CSS jargon). Requires prior `uat_read_uat` (layout manifest).

- **summary:** JSON array of [{bug_id, action, result}]

### uat_update_bug_verification

Update verification in the active bug list **Markdown**. Set `write_to_sheet=true` to also write to **Google Sheet** (short status + optional note column). Requires prior **`uat_read_uat`** (layout manifest) for Sheet writeback. Call **once per bug**: after a **spec-only** verdict (`out_of_scope` / `unclear`) **or** after **Playwright** for in-scope bugs. For **Read UAT**, keep default `write_to_sheet=false`; for **post-fix sync**, use `write_to_sheet=true`. Check tool output for **`Sheet status …`** or **`SHEET_WRITEBACK_FAILED`** when Sheet writeback is enabled. **`uat_add_fix_report`** is optional: use it for the aggregated **Fix Report** table in `.md` (it also writes each row to the Sheet).

- **bug_id:** Bug ID (e.g. "1", "2")
- **status:** needs_fix | fixed | non_bug | duplicate | unclear | pass | out_of_scope
- **note:** Required for non_bug, duplicate, unclear, out_of_scope. Must explain the reason clearly **in English** (Sheet comment column).
- **write_to_sheet:** Optional bool (default `false`). Use `true` only when you intentionally sync final results to Google Sheet (typically after fix phase).

---
name: auto-fix-uat-bugs
description: "Auto-fix UAT bugs (needs_fix) and report. Trigger: Fix UAT bugs, Auto fix all bugs. Flow: parse active uat-bug-list-YYYY-MM-DD.md → fix → verify → uat_update_bug_verification (Markdown + Sheet); optional uat_add_fix_report for Fix Report table."
---

<HARD-GATE>
**Sheet sync:** Each **`uat_update_bug_verification`** call updates **Markdown and Google Sheet** (status + optional note). Check tool output for **`Sheet status ...`** or **`SHEET_WRITEBACK_FAILED`** (manifest / Bug ID / auth). **`uat_add_fix_report`** still adds the **Fix Report** table in markdown and **also** writes each JSON row to the Sheet — use it for a run summary; if you only used `uat_update_bug_verification` per bug, the Sheet is already updated.
</HARD-GATE>

# Auto-Fix UAT Bugs

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

## When to Use

Apply when the user asks to:
- Fix UAT bugs
- Auto fix all bugs
- Fix bugs in bug list
- Read UAT and fix (same prompt as **using-uat-mcp** with fix intent — this skill runs after the Read UAT full flow)

## Flow

1. **Read bug list** — After `uat_read_uat`, open `docs/uat-bugs/uat-bug-list-YYYY-MM-DD.md` (today’s local date). Parse bugs with Verification status needs_fix; treat **unclear** as “no code change until confirmed” unless you close it as **not a bug** (see step 3).
2. **needs_fix:** For each — search codebase → edit source → browser verify. On success call **`uat_update_bug_verification(bug_id, "fixed", "<root cause + user-visible outcome>", write_to_sheet=true)`** — status **`fixed`** (not `pass`) with **`note` = root cause** in plain English (why it was wrong, what you changed in product terms). If still broken: `needs_fix` with retest note.
3. **unclear / policy:** Do **not** ship code without a decision. If the team agrees the report is **not a defect** (policy / intended behavior), use **`uat_update_bug_verification(bug_id, non_bug, "<reason in English>", write_to_sheet=true)`** instead of leaving **`unclear`**. Reserve **`unclear`** only while confirmation is still genuinely pending.
4. **duplicate / already non_bug:** Skip fix.
5. **Fix Report table (optional):** Call **`uat_add_fix_report`** once with rows like `{bug_id, history, action, result, verification?}`. **History** = short “before” snapshot (e.g. actual vs expected from the bug). **Result** = `fixed` | `skipped` | `unclear` | etc. **Verification** defaults from **Result** (`fixed` → `Fixed`; policy closure → `Not a bug`). Legacy `{bug_id, action, result}` still works; **History** defaults to `—`.
6. **Final full-sheet sync (required):** After fix run completes, call **`uat_flush_all_verifications_to_sheet()`** once to write **all bugs in the active uat-bug-list file** to Google Sheet (including statuses not touched in this run). This is the canonical end-of-run sync.

## Sheet note (`action` / `note`) — plain language, English only (required)

The **`action`** and **`note`** strings are written **verbatim** to the Sheet **comment/note** column. UAT testers and PMs read it — **not** developers only.

- **Language:** **English only** for any text that goes to Google Sheet (`uat_update_bug_verification` **`note`**, `uat_add_fix_report` **`action`**). Do not mix Japanese or other languages in Sheet columns — use English even if the bug title or steps are in Japanese.
- **Write:** what changed in **product terms** (screen name, visible button label, user-visible behavior, outcome for retest).
- **Do not put in `action`:** file paths (`global.css`), design tokens, CSS class names, component props (`Button variant success`, `outlineDestructive`), or other implementation breadcrumbs.
- **Technical detail** (files changed, commits, props) belongs in the **Fix Report markdown** section in `uat-bug-list-*.md`, git commit/PR, or chat — **not** in the JSON **`action`** field that feeds the Sheet.

**Bad vs good (examples):**
- Bad: `global.css success tokens + Button variant success; ExclusionSettings 「設定を保存」`
- Good: `Save Settings button now shows green success style on Exclusion Settings screen.`
- Bad: `Button outlineDestructive (赤ホバー); テンプレート一覧削除アイコン`
- Good: `Delete icon on template list uses red hover state on both tabs.`

## Summary format

Each row (preferred): `{bug_id, history, action, result, verification?}`. Examples:
- needs_fix fixed: `{bug_id: "1", history: "Save button stayed blue", action: "Save Settings uses success color after save.", result: "fixed", verification: "Fixed"}`
- closed as not a bug: `{bug_id: "4", history: "English copy in NG/OK areas", action: "Not a bug: intentional bilingual test data per PM.", result: "non_bug", verification: "Not a bug"}`
- out_of_scope: `{bug_id: "2", history: "—", action: "Templates screen not in signed spec.", result: "skipped", verification: "—"}`

## Prerequisites

- **using-uat-mcp** (this repo)
- **using-playwright-mcp** — skill bundled with Playwright MCP (enable MCP server in Cursor); do not copy a fork from uat-mcp
- App running (Reference URL)

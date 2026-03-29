# <Topic> — Automation Test Report

**Date:** YYYY-MM-DD
**Updated:** _(Vietnam wall clock UTC+7 — **bash:** `TZ='Asia/Ho_Chi_Minh' date '+%Y/%m/%d - %H:%M:%S'` · **PowerShell:** `[System.TimeZoneInfo]::ConvertTimeBySystemTimeZoneId((Get-Date), 'SE Asia Standard Time').ToString('yyyy/MM/dd - HH:mm:ss')` — do not use default `date` on UTC hosts or times will be 7h wrong)_
**Test case document:** `docs/test_cases/YYYY-MM-DD-NNNNNN-<topic>-test-case.md`
**Resources:** [Same as test-case doc — list attached requirement/spec files, or "Codebase-based"]
**Execution status:** Complete | Partial | Blocked
**Overall result:** PASS | FAIL | PARTIAL
**Re-runs performed:** 0 | 1 | 2

> **Screenshot evidence (required):** Proof must be **markdown image references** so previews render in the IDE — not path-only text.
>
> Use the **exact filename** Playwright MCP saved under repo-root `output/`, e.g. `![What this proves](../../output/screenshot_20260324_120000.png)`.
>
> **Do not** use only a backticked path (`` `../../output/foo.png` ``), a bare filesystem path, or a link with no `![]()` as the sole evidence for a TC.

## Environment

- Browser / URL / commit or build: …

## Summary (🟢 Positive / 🔴 Negative)

| ID     | Scenario | Title | Result | Notes                     |
| ------ | -------- | ----- | ------ | ------------------------- |
| TC-001 | 🟢       | …     | PASS   | …                         |
| TC-002 | 🔴       | …     | PASS   | Expected validation shown |
| TC-00N | …        | …     | …      | …                         |

> **Scenario legend:** 🟢 = **Positive case** (valid input, happy path — expects success) · 🔴 = **Negative case** (invalid input, forbidden action, edge case — expects controlled failure)
>
> **Result values:** `PASS` · `FAIL` · `SKIP` (SKIP requires reason in Notes)

---

## Re-test / execution metadata

> Fill on **every** report touch (including **no browser run**).

| Field                | Value                                                                                                     |
| -------------------- | --------------------------------------------------------------------------------------------------------- |
| **Run type**         | Full suite \| Partial (list TC IDs) \| No browser (baseline unchanged) \| User override — full regression |
| **Previous Updated** | _(copy prior **Updated** if re-test)_                                                                     |
| **Decision**         | Short rationale for this run                                                                              |
| **Build / Commit**   | Short git SHA                                                                                             |

---

## Test-case revisions & outdated TCs

> Fill when the test-case doc was stale vs code and edited. Delete if N/A. Link rows to **Code changes** when a code fix drove the update.

| TC ID  | What was outdated | Test-case change (summary) | Re-tested? | Link                 |
| ------ | ----------------- | -------------------------- | ---------- | -------------------- |
| TC-00N | …                 | …                          | Yes / No   | See **Code changes** |

---

## Verification checklist (complete before marking run done)

- [ ] Every approved TC ID appears in the **Summary** table with PASS, FAIL, or SKIP
- [ ] Every SKIP has a documented reason (only for environment/MCP blockers — never for precondition dependency)
- [ ] No TC was **skipped due to precondition dependency** — preconditions were fulfilled manually
- [ ] Each TC detail section has at least one **`![alt](../../output/<file>.png)`** line (image **preview**) — path-only evidence does not count
- [ ] Every TC was preceded by a **`browser_snapshot`** — element errors triggered re-snapshot + retry
- [ ] 🟢 PASS: evidence shows the expected success state
- [ ] 🔴 PASS: evidence shows the expected controlled failure (error message / blocked action)
- [ ] Every FAIL includes: Symptom · Likely root cause · Follow-up action
- [ ] If code was fixed: **Code changes** section lists every change (file, diff summary, reason)
- [ ] Re-run results for previously-failed TCs are documented (if applicable)
- [ ] **Re-test / execution metadata** is filled (including **No browser** runs)
- [ ] **Test-case revisions & outdated TCs** is filled or explicitly deleted as N/A
- [ ] Each executed TC's **Final action** was performed (or N/A documented)
- [ ] **Problems & solutions** table: no Open items — or stakeholder explicitly accepted deferral
- [ ] Source test-case doc covers **all behaviors** of the feature (Coverage notes explains any exclusions)
- [ ] All TCs are classified with 🟢 or 🔴 — no TC is missing its marker

---

## 🟢 TC-001: <title>

**Result:** PASS | FAIL | SKIP

**Summary:** [MANDATORY — Short description of WHAT this TC verifies and WHY. E.g. "Verify that the edit screen loads correctly for an existing member and displays all fields with current data."]

**What was verified:**

- [x] [Key assertion 1 — checked = observed during execution, unchecked = not observed]
- [x] [Key assertion 2]
- [ ] [Key assertion 3 — unchecked means this was NOT observed (contributes to FAIL if expected)]

> **This block is MANDATORY for every TC.** It describes what the AI actually checked during execution. Use `[x]` for items that were confirmed and `[ ]` for items that were NOT confirmed.

**Execution Narrative** (short narrative — optional but helpful)

- [Describe what was observed — URL, visible UI state, assertion that confirms the result]
- **Final action performed:** [MANDATORY — state the ACTUAL teardown action that was EXECUTED via MCP tools. E.g. "Clicked 「キャンセル」 to discard changes" / "N/A — success auto-closed modal"]

**Screenshot proof (required — markdown preview, not path-only)**

![<Short description of what this proves>](../../output/<mcp-screenshot-filename>.png)

> Add more `![alt](../../output/<file>.png)` lines per step as needed. Each line must use **`![]()`** so the image renders in preview.

**If FAIL**

> **📍 Highlighted screenshot MANDATORY:** You MUST use `browser_take_screenshot(full_page=True, highlight_refs=[...], highlight_mode="union")` to mark error areas with red rectangles. A FAIL screenshot WITHOUT `highlight_refs` is a **violation**.

- **Symptom:** …
- **Likely root cause:** …
- **Follow-up:** …

---

## 🔴 TC-002: <title>

**Result:** PASS | FAIL | SKIP

**Summary:** [MANDATORY — Short description of the negative case objective. E.g. "Verify that submitting an empty name field shows a required-field validation error and blocks save."]

**What was verified:**

- [x] [Error message/state 1 — e.g. 「入力必須項目です」 displayed below name field]
- [x] [Blocked behavior — e.g. Save button remains disabled]
- [ ] [Any expected behavior NOT observed — leave unchecked]

> **This block is MANDATORY for every TC.** For 🔴 negative TCs, list the error messages, blocked behaviors, and disabled states that were expected.

**Execution Narrative** (short narrative)

- [Expected error/blocked state observed — quote the UI message or describe the blocked action]
- **Final action performed:** [MANDATORY — state the ACTUAL teardown action. E.g. "Clicked 「キャンセル」 to discard invalid edits" / "Navigated to /control to reset form state"]

**Screenshot proof (required — markdown preview, not path-only)**

![<Short description of validation or blocked state>](../../output/<mcp-screenshot-filename>.png)

> Add more `![alt](../../output/<file>.png)` lines as needed.

**If FAIL** (unexpected: success path when error was expected, or wrong error)

> **📍 Highlighted screenshot MANDATORY:** You MUST use `browser_take_screenshot(full_page=True, highlight_refs=[...], highlight_mode="union")` to mark unexpected success state or wrong error with red rectangles.

- **Symptom:** …
- **Likely root cause:** …
- **Follow-up:** …

---

<!-- Repeat the TC-00N block above for each additional test case -->

---

## Failures & root cause summary

> Fill only when there are FAIL or SKIP results. Delete this section if all pass.

| TC ID  | Result | Symptom | Root Cause | Follow-up |
| ------ | ------ | ------- | ---------- | --------- |
| TC-00N | FAIL   | …       | …          | …         |

---

## Code changes (auto-fix)

> Fill only when code was fixed during the test cycle. Delete this section if no fixes were made.

| File | Change summary | Root cause | Reason for fix | Related TC |
| ---- | -------------- | ---------- | -------------- | ---------- |
| …    | …              | …          | …              | TC-00N     |

---

## Re-run results

> Fill only when failed TCs were re-run after fixes. Delete this section if initial run was all-pass.

| TC ID  | Initial result | Re-run result | Notes                       |
| ------ | -------------- | ------------- | --------------------------- |
| TC-00N | FAIL           | PASS          | Fixed in code changes above |

---

## Problems & solutions

| Problem | Proposed solution | Status          |
| ------- | ----------------- | --------------- |
| …       | …                 | Open / Resolved |

---

> **Screenshot evidence rule:** Files live in repo-root `output/`; the report is under `docs/test_results/`. Use **`../../output/<exact-filename>`** from the MCP screenshot result. Evidence **must** be a **markdown image embed** `![description](../../output/<file>.png)`. Never use `output/<file>.png` inside `![]()` (wrong relative root), and never rely on path-only text instead of `!()()`.
>
> **FAIL screenshot rule:** When a TC fails, you MUST use `browser_take_screenshot(full_page=True, highlight_refs=[...], highlight_mode="union")` to draw red rectangles over error areas. A FAIL screenshot without `highlight_refs` is a **violation**. Always `browser_snapshot` first to get fresh refs.
>
> **Summary + What was verified rule:** Every TC detail section MUST include **Summary** (what was tested and why) and **What was verified** (checklist of assertions with `[x]`/`[ ]`). Omitting these blocks is a **violation**.
>
> **Final action rule:** Every TC must document the ACTUAL teardown action that was EXECUTED via MCP tools. Writing "Clicked Cancel" without actually calling `browser_click` is a **violation**.

---
description: "Generate UI automation test cases (Playwright MCP). Markdown test-case docs with Draft→Approved gate, execute via using-playwright-mcp, report under docs/test_results/. Aligns with skill generate-automation-tests."
---

Invoke the **generate-automation-tests** skill (`.agents/skills/generate-automation-tests/SKILL.md`). **Read the Phase Router in the skill first** (before Phase 1).

**Command:** `/generate-automation-tests` — implements the **generate-automation-tests** skill (see skill YAML and Phase Router for full rules).

**Phase router (summary):**

1. **Phase 0 —** Search `docs/test_cases/` for this feature/topic **before anything else**. If matching test cases exist, **do not** enter Phase 1 (no resource A/B question). If a report exists too, classify PASS/FAIL/SKIP per TC and use git since the report’s `Updated` time to decide selective re-run vs timestamp-only update (full table in skill).
2. **Phase 1 —** Only when **no** existing test cases: confirm source — attached resources → Phase 2A; explicit “from codebase” / “based on code” → Phase 2B bypass; otherwise ask skill’s A/B question.
3. **Phases 2A/2B —** Draft scenarios; **auto-approve** if the prompt says e.g. “no approval needed” / “auto-run” / “skip approval” → set **Status: Approved** and skip Phase 3.
4. **Phase 3 —** User approves draft → set **Status: Approved**.
5. **After Approved —** **Proceed to Phase 4 immediately** (no extra “may I run?” in chat). Exception: login TCs need **`.env.test`** handling per skill (read via tool; never ask in chat to read it).

**Phase 4 — Execute & report:** Follow **using-playwright-mcp**; report template `.agents/templates/test-report-template.md`. Snapshot before **every** TC; **FAIL** evidence uses `browser_take_screenshot(full_page=True, highlight_refs=[...], highlight_mode="union")`; **PASS** uses `full_page=True` without highlights. Run all TCs in order; continue on FAIL. Per-TC: Summary + **What was verified**, real **Final action** via MCP, confirm clean state.

**Phase 5 —** After all TCs: if failures are **code bugs**, auto-fix → re-test failed TCs only → **max 3 attempts** per TC; document every change in report **Code Changes**; revert and document if cap hit.

**What you produce:** Scenario-style markdown — **not** checked-in `*.spec.ts` / `npx playwright test`. Execution is **MCP-driven** from the doc.

**Coverage:** 🟢 positive and 🔴 negative cases. Each test-case doc: **Executor rules (MCP)** once; per-TC **Test data** / **Postconditions** / **Final action (teardown)** (or N/A with reason); optional **Given / When / Then**; **Planning checklist**; **Problems & solutions** for blockers; **Verification checklist** in the report and before completion.

**Evidence (reports):** Do not list only bare paths — embed or link per **Evidence paths in Markdown** in the skill (canonical `docs/test_results/` ↔ repo-root `output/`, correct `../` depth). Screenshots: `<test-case-stem>-tc-NNN[-step].png` (skill Rule 5). Logs/JSON/console/network: fenced excerpt and/or descriptive link.

**Re-test:** If the test-case doc links a report (`**Report:**`), read it first (skill **Re-test gate**). Do **not** re-run 🔴-expected FAIL when code unchanged; re-run when classification table says so (SKIP reason resolved, unexpected FAIL, outdated TC, etc.). All PASS + no SKIP + doc still accurate → update report **Updated** only (Vietnam UTC+7).

**Report `**Updated:**`:** Vietnam wall clock (UTC+7) — `TZ='Asia/Ho_Chi_Minh' date '+%Y/%m/%d - %H:%M:%S'` (or skill-equivalent on Windows). Plain `date` on UTC hosts is wrong for this field.

**Artifacts**

- Cases: `docs/test_cases/YYYY-MM-DD-NNNNNN-<topic>-test-case.md`
- Report: `docs/test_results/YYYY-MM-DD-NNNNNN-<topic>-report.md`

**Distinction:** **`/playwright-mcp`** — ad-hoc browser automation per **using-playwright-mcp**. **`/generate-automation-tests`** — full workflow (router, drafts, approval/auto-approve, Phase 4–5, structured report).

**Execution gate:** Do **not** run Playwright MCP for a suite until the test-case file is **Status: Approved** (including auto-approve from the user prompt). Do **not** ask for a separate “run tests” confirmation after approval — go straight to execution per skill.

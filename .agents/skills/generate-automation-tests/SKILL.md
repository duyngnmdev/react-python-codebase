---
name: generate-automation-tests
description: "Generate UI automation test cases (Playwright MCP). Creates markdown test-case docs with a Draft→Approved gate, then executes via using-playwright-mcp and writes a report under docs/test_results/. Use /generate-automation-tests when the user wants structured UI test scenarios."
---

# Generate Automation Tests

Skill id: **generate-automation-tests** — invoke with `**/generate-automation-tests`**.

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

---

## What This Skill Does

This skill helps you **plan, review, and run UI tests** using Playwright MCP — step by step.

- You write **test scenarios in markdown** (not code like `*.spec.ts` or Jest).
- After approval, a **human or AI agent** drives the browser using MCP tools (`browser_navigate`, `browser_click`, …) following the scenarios.
- Results go into a **test report** with screenshots as proof.

> **Not the same as CI test code.** This workflow produces _scenario docs + approval + browser-driven run + report_. Adding code-based CI tests is a separate task.

---

## Key Terms (Glossary)

| Term                        | What It Means                                                                                                                                                                                                  |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **TC**                      | Test Case — a single scenario you want to verify (e.g. "Login with valid credentials")                                                                                                                         |
| **🟢 Positive scenario**    | A test where everything goes right — valid input, expected success                                                                                                                                             |
| **🔴 Negative scenario**    | A test that intentionally does something wrong — invalid input, forbidden action — to verify the app handles errors correctly                                                                                  |
| **Draft / Approved**        | Every test doc starts as **Draft** (work in progress). It becomes **Approved** after the user explicitly says "approved" / "ok" — or immediately if the user's prompt says "no approval needed" (auto-approve) |
| **Teardown (Final action)** | The cleanup step at the end of each test — close dialogs, cancel unsaved changes, delete test data — so the app is in a clean state for the next test                                                          |
| **Preconditions**           | What must be true _before_ a test starts (e.g. "user is logged in", "page X is open")                                                                                                                          |
| **Postconditions**          | What should be true _after_ a test passes (e.g. "new record visible in table", "URL changed to /dashboard")                                                                                                    |
| **MCP**                     | Model Context Protocol — the way the AI agent controls the browser (navigate, click, type, screenshot)                                                                                                         |
| **ref**                     | A temporary ID assigned to each UI element in a browser snapshot — used to click/type on the right element                                                                                                     |
| **Snapshot**                | A browser accessibility tree capture that assigns `ref` IDs to interactive elements — **must be refreshed** before each TC                                                                                     |
| **Dedup**                   | Short for "de-duplicate" — making sure no two test cases test the same thing                                                                                                                                   |
| **Traceability**            | Being able to trace each test case back to a requirement, design doc, or bug report                                                                                                                            |
| **Evidence**                | Proof that a test passed or failed — usually screenshots embedded in the report                                                                                                                                |
| **Outdated TC**             | A test case whose relevant source code has changed since the last report — must be re-verified                                                                                                                 |
| **Selective Re-run**        | Running only eligible FAIL, SKIP, or Outdated cases instead of the full suite (see §Phase 0 classification table)                                                                                              |
| **highlight_refs**          | Optional parameter of `browser_take_screenshot` — accepts a list of `ref` IDs; draws a red semi-transparent rectangle over each element to highlight error areas in the screenshot                             |
| **highlight_mode**          | Optional parameter of `browser_take_screenshot` — `"union"` merges all `highlight_refs` into one bounding rectangle, `"each"` draws separate rectangles, `"auto"` (default) merges when refs are close         |
| **full_page**               | Parameter of `browser_take_screenshot` — when `true`, captures the entire scrollable page instead of just the viewport. **Always use `true` for evidence screenshots**                                         |

---

## When to Use

✅ Use this skill when:

- User wants **UI verification** of a feature or bugfix through **Playwright MCP**
- User needs **structured test scenarios** with acceptance criteria and expected results
- User will execute tests with **Playwright MCP** per `using-playwright-mcp` skill
- **Brainstorming** determines the user's goal is **testing** (auto-invoked)

❌ Do **not** use this skill when:

- User wants **design exploration** → use **brainstorming** instead
- User wants **ad-hoc browser interaction** → use **using-playwright-mcp** directly
- User wants **code-based test files** (`.spec.ts`, pytest) → that is a separate implementation task

---

## Workflow Overview

```mermaid
flowchart TD
    Start([User requests test generation]) --> Discovery{Phase 0:\nExisting test cases\nfor this feature?}

    Discovery -->|Found| HasReport{Has report?}
    Discovery -->|Not found| ResCheck{Phase 1:\nResources attached?}

    HasReport -->|Yes| Delta["Analyze report:\nClassify each TC\n(see classification table)"]
    HasReport -->|No| ExecuteDirect[Set Approved\n→ Phase 4: Execute all TCs]

    Delta --> HasWork{Any eligible\nfor re-run?}
    HasWork -->|Yes| UpdateTCs["Update outdated TCs\n→ Phase 4: Execute only\neligible TCs"]
    HasWork -->|No| DoneEarly([All current\n→ Update timestamp → Done ✅])

    ResCheck -->|Yes| ResFlow[Phase 2A: Resource-Based Draft]
    ResCheck -->|"No + prompt says 'from codebase'"| CodeFlow[Phase 2B: Codebase-Based Draft]
    ResCheck -->|"No + no explicit source"| Confirm{🔴 HARD GATE\nConfirm with user}

    Confirm -->|Attach resources| Wait([Wait for resources])
    Wait --> ResCheck
    Confirm -->|AI reads codebase| CodeFlow

    ResFlow --> Verify[Cross-Verify Checklist vs TCs]
    Verify -->|Gaps| Fix[Self-Correct: add missing TCs]
    Fix --> Verify
    Verify -->|All covered| SelfCheck

    CodeFlow --> SelfCheck[Self-Check & Present Draft]

    SelfCheck --> AutoApprove{Prompt says\n'no approval needed'?}
    AutoApprove -->|Yes| SetApproved["Set Status: Approved\n→ Skip Phase 3"]
    AutoApprove -->|No| Review{Phase 3: User Review}
    Review -->|Revise| SelfCheck
    Review -->|"Approved / OK / đồng ý"| SetApproved

    SetApproved --> NeedAuth{Pages need login?}

    NeedAuth -->|No| Execute
    NeedAuth -->|Yes| ReadEnv["Read .env.test directly\n(IDE click-to-allow)"]
    ReadEnv -->|Allowed| Execute
    ReadEnv -->|Rejected| SkipAuth["Skip auth-required TCs\nRun non-auth TCs only"]
    SkipAuth --> Execute

    ExecuteDirect --> Execute
    UpdateTCs --> Execute

    Execute[Phase 4: Execute & Report] --> AutoFix{Phase 5:\nAny FAIL due\nto code bug?}

    AutoFix -->|Yes| FixCode[Auto-fix code\nDocument in Code Changes]
    FixCode --> ReTest[Re-test failed TCs only]
    ReTest --> AutoFix
    AutoFix -->|No| Done([Finalize report\nVietnam timestamp → Done ✅])

    style Confirm fill:#ff6b6b,color:#fff
    style Review fill:#ffd93d,color:#333
    style Discovery fill:#74c0fc,color:#fff
    style AutoFix fill:#ffa94d,color:#fff
    style DoneEarly fill:#51cf66,color:#fff
    style Done fill:#51cf66,color:#fff
    style AutoApprove fill:#ffd93d,color:#333
    style SetApproved fill:#51cf66,color:#fff
    style SkipAuth fill:#ffa94d,color:#fff
```

---

## HARD-GATE Nesting Convention

This document uses `<HARD-GATE>` tags to mark mandatory rules. Nesting level indicates severity:

| Nesting                    | Meaning                                              | Consequence of violation                  |
| -------------------------- | ---------------------------------------------------- | ----------------------------------------- |
| **Triple** `<HARD-GATE>×3` | **Critical** — AI repeatedly violates this rule      | Workflow breaks, wrong artifacts produced |
| **Double** `<HARD-GATE>×2` | **High** — Important quality rule                    | Evidence/report quality degrades          |
| **Single** `<HARD-GATE>×1` | **Standard** — Must follow, less frequently violated | Minor workflow deviation                  |

---

## Phase Router (READ THIS FIRST — before ANY phase)

**Before doing ANYTHING, answer these questions IN ORDER. Do NOT skip this router.**

**Question 1: Existing test cases?**
Search `docs/test_cases/` for files matching the requested feature/topic.

| Found? | Has report? | Status   | Auto-approve in prompt?    | → Go to                                                  |
| ------ | ----------- | -------- | -------------------------- | -------------------------------------------------------- |
| No     | —           | —        | —                          | **Phase 1** (Resource Confirmation)                      |
| Yes    | No          | Draft    | No                         | **Phase 3** (Review & Approve)                           |
| Yes    | No          | Draft    | Yes ("no approval needed") | Set Approved → **Phase 4** (Execute)                     |
| Yes    | No          | Approved | —                          | **Phase 4** (Execute all TCs)                            |
| Yes    | Yes         | —        | —                          | **Phase 0** (Classify report → selective re-run or done) |

**Question 2: Resources attached?** (only reached when no existing test cases → Phase 1)

| Condition                                                           | → Go to                                 |
| ------------------------------------------------------------------- | --------------------------------------- |
| @file references / specs / requirements attached                    | **Phase 2A** (Resource-Based Draft)     |
| User said "from codebase" / "based on code" / "from implementation" | **Phase 2B** (Codebase-Based Draft)     |
| No resources, no explicit source                                    | **ASK** the A/B question (Phase 1 gate) |

**Question 3: Auto-approve?** (only reached when generating new test cases via Phase 2)

| Condition                                                                                                   | → Go to                                                   |
| ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| User said "no approval needed" / "auto-run" / "skip approval" / "không cần approve" or similar expressions. | After Phase 2 → set Approved → **Phase 4** (skip Phase 3) |
| Otherwise                                                                                                   | After Phase 2 → **Phase 3** (Review) → then Phase 4       |

**DO NOT proceed past this router until you have determined your path.**

---

## Phase 0: Existing Test Discovery

**MANDATORY FIRST STEP — BEFORE ANYTHING ELSE.**

You MUST search for existing test artifacts **BEFORE** entering Phase 1 (Resource Confirmation Gate).

**If existing test cases are found → DO NOT enter Phase 1. DO NOT ask for resources. DO NOT ask A/B confirmation.**
Phase 1 is ONLY for when NO existing test cases exist.

### ❌ Violations (the AI keeps doing these — STOP):

```
# WRONG — Found existing test case AND report, but still asked for resources
"I notice no requirements/specs are attached. How should I proceed?
A) I'll read the codebase...
B) You'll attach resources..."
→ This is WRONG because test cases already exist. Phase 1 must be SKIPPED entirely.

# WRONG — Found artifacts but presented them as options instead of acting
"Already in the repo: A001 admin login is covered by an Approved doc and a prior report.
If you want a re-run only, say B and reference that spec..."
→ This is WRONG. When artifacts exist, IMMEDIATELY analyze the report and act.
```

### ✅ Correct behavior:

```
# CORRECT — Found test case + report → classify and act immediately
"I found existing test artifacts for admin login:
- Test case: docs/test_cases/...-admin-login-test-case.md (Status: Approved)
- Report: docs/test_results/...-admin-login-report.md

Classifying report results:
- TC-001: PASS ✅ (code unchanged) → Keep
- TC-002: PASS ✅ (code unchanged) → Keep
...
All TCs current. Updating report timestamp → Done ✅"

# CORRECT — classification-aware re-run (not all FAILs re-run)
"Found existing test artifacts. Classifying report:
- TC-001: PASS ✅ → Keep
- TC-002: FAIL ❌ (🔴 expected, code unchanged — bug still present) → Keep as FAIL, no re-run
- TC-003: FAIL ❌ (unexpected infra error) → Re-run
- TC-004: SKIP ⏭️ (credentials still missing) → Keep as SKIP, no re-run
- TC-005: SKIP ⏭️ (credentials now available) → Re-run
Proceeding to Phase 4 to execute TC-003 and TC-005 only..."
```

```mermaid
flowchart TD
    Search["Search docs/test_cases/\nfor matching feature/topic"] --> Found{Test case\nfile found?}

    Found -->|No| NewFlow["→ Phase 1:\nResource Confirmation Gate"]

    Found -->|Yes| CheckReport["Search docs/test_results/\nfor matching report"]
    CheckReport --> ReportFound{Report exists?}

    ReportFound -->|No| CheckDraft1{Status: Draft?}
    CheckDraft1 -->|Yes| CheckAutoAppr1{Auto-approve\nin prompt?}
    CheckAutoAppr1 -->|Yes| GoExecuteAuto["Set Status: Approved\n→ Phase 4: Execute all TCs"]
    CheckAutoAppr1 -->|No| GoReview["→ Phase 3: Review & Approve"]
    CheckDraft1 -->|No| GoExecute["Set Status: Approved\n→ Phase 4: Execute all TCs"]
    ReportFound -->|Yes| Analyze["Read report:\nPASS / FAIL / SKIP per TC"]

    Analyze --> CheckCode["Check if source code changed\nsince report timestamp"]
    CheckCode --> Classify["Classify each TC\n(see classification table)"]

    Classify --> HasWork{Any eligible\nfor re-run?}
    HasWork -->|Yes| DoRerun["Update outdated TCs\n→ Phase 4: Execute only\neligible TCs"]
    HasWork -->|No| AllGood["All current\n→ Update report timestamp\n→ Done ✅"]

    style NewFlow fill:#74c0fc,color:#fff
    style AllGood fill:#51cf66,color:#fff
    style GoExecute fill:#ffd93d,color:#333
    style GoExecuteAuto fill:#51cf66,color:#fff
    style GoReview fill:#ffd93d,color:#333
```

### Steps:

1. **Search** `docs/test_cases/` for files matching the requested feature/topic

- Use `**tilth_search`\*\* with `kind: "content"` to find test-case files by feature name, screen ID, or topic keywords
- Fallback: list `docs/test_cases/` directory and match filenames

2. **If NOT found** → proceed to **Phase 1: Resource Confirmation Gate** (new test case flow)
3. **If found → DO NOT enter Phase 1** → check the test case's **Status** field:

- **Status: Draft** + user said "no approval needed" → set **Status: Approved** immediately → **Phase 4: Execute**
- **Status: Draft** (normal flow) → present to user for review → **Phase 3: Review & Approve**
- **Status: Approved** → check `docs/test_results/` for a corresponding report
- Use `**tilth_search`\*\* with the same topic/screen ID to find matching reports

4. **If no report** → test case is Approved but never ran → proceed to **Phase 4: Execute**
5. **If report exists** → read and classify each TC using the **classification table**:

#### Re-test Classification Table

| Report Status                                                   | Code Changed? | Skip Reason Resolved? | Action                        |
| --------------------------------------------------------------- | ------------- | --------------------- | ----------------------------- |
| ✅ PASS + current                                               | —             | —                     | Keep, **no re-run**           |
| ❌ FAIL (🔴 expected — TC correctly detected an unresolved bug) | No            | —                     | **Keep as FAIL, no re-run**   |
| ❌ FAIL (🔴 expected — but source code changed since report)    | Yes           | —                     | **Re-run** (bug may be fixed) |
| ❌ FAIL (unexpected — infra error, wrong steps, tooling issue)  | —             | —                     | **Re-run**                    |
| ⏭️ SKIP (reason still applies, e.g. credentials still missing)  | —             | No                    | **Keep as SKIP, no re-run**   |
| ⏭️ SKIP (reason resolved, e.g. credentials now available)       | —             | Yes                   | **Re-run**                    |
| 🔄 Outdated (source code changed since report)                  | Yes           | —                     | **Update TC & re-run**        |

> **Key distinction:** A 🔴 negative TC with `FAIL` status means the TC _correctly detected a bug that hasn't been fixed_. That is the expected outcome — re-running it wastes time. Only re-run if the relevant source code changed (the bug might now be fixed). Similarly, a `SKIP` whose reason still applies (e.g. `.env.test` still missing) should stay SKIP.

#### How to Determine "Code Changed?"

**You MUST use this method to determine whether source code changed since the last report. Do NOT guess or skip this check.**

1. **Read the report's `Updated` timestamp** from the report file in `docs/test_results/`
2. **Identify relevant source paths** — read the test case document to find which routes, components, or files each TC covers (from Steps, MCP execution notes, or Codebase Discovery references)
3. **Check git history** since the report timestamp:

- **bash:** `git log --since="<Updated timestamp>" --name-only --oneline -- <relevant-paths>`
- **PowerShell:** `git log --since="<Updated timestamp>" --name-only --oneline -- <relevant-paths>`
- If any files returned → **Code Changed = Yes** for TCs that cover those files
- If no files returned → **Code Changed = No**

4. **If git is unavailable or timestamp is unparseable** → treat as **Code Changed = Yes** (conservative: always re-run)

1. **If ALL TCs are current** (no eligible re-runs) → update report with Vietnam timestamp (UTC+7) → **done, no execution needed**
1. **If any eligible for re-run** → update outdated TCs → proceed to **Phase 4** for selective execution

> **Selective re-run report format:** Update the **existing report** in-place. Change only the re-run TC results, preserve other results, and update the `Updated` timestamp.

---

## Phase 1: Resource Confirmation Gate

**MANDATORY — NO EXCEPTIONS.** Before generating ANY test cases, you MUST check:

**Does the user's prompt contain attached resource files** (requirements, specs, screen definitions, `@file` references)?

- **YES → resources attached** → Skip this gate, proceed to Phase 2A
- **NO → no resources attached** → Check if the user's prompt **explicitly indicates codebase-based generation** (see bypass rule below). If not, you **MUST STOP and confirm** with the user.

### Codebase Intent Bypass

If the user's prompt **explicitly** states the source (e.g. "from codebase", "based on code", "from implementation"), treat this as implicit "A" and proceed directly to **Phase 2B** — do NOT ask the A/B question.

**When bypass does NOT apply** (no explicit source mentioned):

**You MUST ask this exact question:**

> I'll generate test cases for [feature]. I notice no requirements/specs are attached. How should I proceed?
>
> **A)** I'll read the codebase and generate test cases based on the current implementation
> **B)** You'll attach resources (requirements, specs, screen definitions) for me to base the test cases on

**Wait for the user's explicit response.** Do NOT assume, guess, or auto-select an option.

### ❌ Violations (NEVER do these):

- Starting codebase discovery without asking first **and** without explicit codebase intent in the prompt
- Generating test cases without attached resources and without confirmation
- Assuming the user wants codebase-based generation when the prompt is ambiguous

### ✅ Correct behavior:

1. User says "generate test cases for login page" (no files attached, no source mentioned) → **ASK first**
2. User says "generate test cases" and attaches `@requirements.md` → **Proceed to Phase 2A**
3. User says "generate test cases from codebase" (explicit) → **Proceed to Phase 2B** (bypass)
4. User says "generate test cases from codebase, no approval needed" → **Proceed to Phase 2B**, then **auto-approve** (see §Phase 3)

---

## Phase 2A: Resource-Based Draft (Resources Attached)

**Goal:** Generate **exhaustive** test cases that cover every testable item from the provided resources.

Resources are typically markdown files with reference images — read and analyze **all** attached content.

```mermaid
flowchart LR
    Read[Read all resources] --> Extract[Extract testable items]
    Extract --> Checklist[Create verification checklist]
    Checklist --> Generate[Generate TCs from checklist]
    Generate --> CrossVerify[Map checklist → TCs]
    CrossVerify -->|Gaps/errors| Fix[Update TCs]
    Fix --> CrossVerify
    CrossVerify -->|✅ All covered| Draft[Save Draft]
```

### Step-by-step:

1. **Read & analyze** all attached resources (markdown, images, references)
2. **Create a verification checklist** — extract **every** testable item:

- Each field/control and its behavior
- Each navigation path
- Each validation rule
- Each error message
- Each edge case mentioned

3. **Generate test cases** strictly based on the resources

- Each checklist item must map to at least one TC
- Use real labels, routes, and messages from the resources

4. **Cross-verify** — after generation, check:

- ✅ Every checklist item has a corresponding TC
- ✅ No TC contradicts the resource spec
- ✅ No duplicate behaviors across TCs

5. **Self-correct** — if gaps or errors found, update TCs immediately

Save to `docs/test_cases/YYYY-MM-DD-NNNNNN-<topic>-test-case.md` with **Status: Draft**.

---

## Phase 2B: Codebase-Based Draft (No Resources, User Chose Codebase)

**Goal:** Discover all user flows from code and generate complete test cases.

1. **Codebase discovery** using MCP tools (priority order):

- `**tilth_search`\*\* — find routes, page components, form fields, validation logic, API calls
  - Use `kind: "content"` for literal strings (route paths, component names)
  - Use `kind: "callers"` for call-site analysis (who uses this component/function)
- `**repomix**` `pack_codebase` — get a full snapshot of relevant directories for architecture-level understanding
- `**repomix**` `grep_repomix_output` — search within the packed snapshot for specific patterns
- **Grep / ripgrep** — fallback for exact string matching in `frontend/`, `app/`, etc.

2. **Generate test cases** covering all discovered flows
3. **Self-check** — complete the Planning checklist in the template

Save to `docs/test_cases/YYYY-MM-DD-NNNNNN-<topic>-test-case.md` with **Status: Draft**.

---

## Phase 3: Review & Approve

**Goal:** Get the user's explicit approval, then **immediately** update status and execute.

### Standard flow (default)

1. **Present the draft** to the user.
2. **Revise based on feedback** until the user is satisfied.
3. **When the user says "approved", "ok", "đồng ý", "run the tests", "lgtm", "looks good", "go ahead", or any equivalent agreement:**

- **Immediately** update the test-case document: set **Status: Approved**
- **Immediately** proceed to **Phase 4: Execute & Report** (no further confirmation needed)

### Auto-approve flow (skip Phase 3 entirely)

If the user's **original prompt** contains phrases indicating no approval is needed (e.g. "no approval needed", "không cần approve", "auto-run", "skip approval", "run immediately"), you MUST:

1. Generate the test cases as normal (Phase 2A or 2B)
2. Set **Status: Approved** immediately (skip Draft entirely)
3. **Immediately proceed to Phase 4: Execute & Report** — do NOT present the draft for review, do NOT wait for user feedback

This is a **complete bypass** of Phase 3. The user has pre-authorized execution.

**After setting Status: Approved (whether via standard or auto-approve flow), the ONLY valid next action is Phase 4 execution.** Do NOT stop, do NOT ask for further confirmation, do NOT wait for the user to say anything. Proceed to Phase 4 immediately.

---

## Phase 4: Execute & Report

**Goal:** Run the approved tests, capture proof, and write the report.

### Execution Rules

```mermaid
flowchart TD
    StartTC["Start TC-N"] --> Snapshot["📸 Take browser snapshot\n(refresh access tree + refs)"]
    Snapshot -->|Success| RunSteps["Execute TC steps\nusing latest refs"]
    Snapshot -->|Error| RetrySnap["⟳ Retry snapshot\n(up to 3×)\nNOT a test failure"]
    RetrySnap --> Snapshot

    RunSteps -->|Stale ref error| ReSnap["📸 Re-snapshot\n⟳ Retry action with new ref"]
    ReSnap --> RunSteps

    RunSteps -->|PASS| Teardown["Final action (teardown)"]
    RunSteps -->|FAIL| IdentifyErrors["🔍 Identify error elements\n(snapshot → find error refs)"]
    IdentifyErrors --> CaptureFail["📸 Capture highlighted evidence\n(highlight_refs → screenshot)"]
    CaptureFail --> MarkFail["Mark TC as FAIL\n(continue to next TC)"]
    MarkFail --> Teardown

    Teardown --> NextTC{More TCs?}
    NextTC -->|Yes| CheckPrecond["Check preconditions\nfor next TC"]
    NextTC -->|No| ToPhase5["→ Phase 5: Auto-Fix"]

    CheckPrecond -->|Met| StartTC
    CheckPrecond -->|Not met| FulfillPrecond["Manually fulfill preconditions\n(navigate, login, setup data, etc.)"]
    FulfillPrecond --> StartTC

    style RetrySnap fill:#ffd93d,color:#333
    style ReSnap fill:#ffd93d,color:#333
    style CaptureFail fill:#ff6b6b,color:#fff
    style MarkFail fill:#ff6b6b,color:#fff
    style FulfillPrecond fill:#74c0fc,color:#fff
```

**Execution rules — NO EXCEPTIONS:**

1. **📸 Snapshot before EVERY TC:** Before starting each test case, take a fresh `browser_snapshot` to update the access tree and element `ref` IDs. NEVER reuse refs from a previous TC's snapshot.
2. **⟳ Retry on snapshot/ref errors — NEVER mark FAIL for infrastructure issues:**

- If `browser_snapshot` fails → retry the snapshot (up to 3 times)
- If an action fails due to stale/invalid `ref` → re-snapshot, get new refs, retry the action
- These are **infrastructure errors**, NOT test failures — do NOT mark the TC as FAIL

3. **🔗 Precondition independence — NEVER skip a TC because the previous one failed:**

- If TC-N+1 depends on TC-N's outcome (e.g. "user is on dashboard after login") but TC-N failed → **manually fulfill** the preconditions (navigate to the page, log in, etc.)
- Every TC must get a fair execution regardless of previous results

4. **▶️ Continue on FAIL — NEVER break the suite:**

- When a TC fails: mark it FAIL, capture evidence, perform teardown
- Then **proceed to the next TC** — do NOT stop the suite
- Execute ALL TCs before moving to Phase 5

5. **📋 Execute in document order:**

- Run TCs in the order they appear in the test-case document (TC-001, TC-002, …)
- This ensures P0 TCs run first since the Summary table is ordered by priority
- For selective re-runs: execute only eligible TCs but maintain their original order

### Step-by-step:

1. Read `using-playwright-mcp/SKILL.md` for project overrides (base URL, MCP server name)
2. Read **Executor rules (MCP)** in the test-case document
3. **Credential handling** — see §Credential Policy below
4. For each approved TC: follow the **Per-TC Execution Checklist** below
5. Write report to `docs/test_results/YYYY-MM-DD-NNNNNN-<topic>-report.md` using template in `.agents/templates/test-report-template.md`
6. Complete the **Verification checklist** (see §Verification Checklist below)

### Per-TC Execution Checklist (MANDATORY — follow for EVERY TC)

You MUST complete **ALL steps** in this exact order for **every single TC**. Skipping any step is a violation.

| Step | Action                     | Details                                                                                                                                                                        |
| ---- | -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1    | **📸 Snapshot**            | `browser_snapshot()` → get fresh access tree and refs                                                                                                                          |
| 2    | **▶️ Execute steps**       | Follow TC steps using refs from the **latest snapshot only**                                                                                                                   |
| 3    | **🔍 Determine result**    | PASS or FAIL — based on expected vs actual outcome                                                                                                                             |
| 4    | **📸 Capture evidence**    | **PASS:** `browser_take_screenshot(full_page=True)`                                                                                                                            |
|      |                            | **FAIL:** snapshot → find error refs → `browser_take_screenshot(full_page=True, highlight_refs=[...], highlight_mode="union")`                                                 |
| 5    | **📝 Write TC detail**     | In the report, write **Summary** + **What was verified** checklist (see report template). Every TC MUST have these blocks — they describe what the AI did and what it checked. |
| 6    | **🧹 Final action**        | Execute the teardown step defined in the TC (Cancel, Close, navigate away, etc.). State what was done in the report: `**Final action performed:** [exact action]`              |
| 7    | **✅ Confirm clean state** | Verify the app is ready for the next TC (correct page, no leftover modals/errors)                                                                                              |

### ❌ Per-TC Violations (the AI keeps doing these — STOP):

```
# WRONG — took plain screenshot on FAIL, no highlight_refs
browser_take_screenshot()  → FAIL evidence has no red rectangles
→ MUST use highlight_refs + highlight_mode="union" on FAIL

# WRONG — skipped step 5, no Summary or What was verified in report
## TC-003: Invalid email
Result: PASS
![screenshot](../../output/screenshot.png)
→ MUST include Summary + What was verified checklist

# WRONG — skipped step 6, no final action after evidence capture
→ TC ended after screenshot, left form in dirty/error state
→ MUST execute teardown (Cancel, Close, navigate away) and document it

# WRONG — final action stated as text but not actually performed in browser
"Final action performed: Clicked Cancel"
→ but no browser_click was actually called for Cancel
→ MUST actually execute the action via MCP tools, not just write text
```

### ✅ Correct per-TC execution:

```
# Step 1: Snapshot
browser_snapshot()  → refs updated

# Step 2: Execute steps
browser_fill(ref="e3", value="")   → clear name field
browser_click(ref="e10")           → click somewhere to trigger validation

# Step 3: Determine result → PASS (expected error shown)

# Step 4: Capture FAIL evidence with highlight
browser_snapshot()  → found error at ref="e5", field at ref="e3"
browser_take_screenshot(full_page=True, highlight_refs=["e3", "e5"], highlight_mode="union")

# Step 5: Write TC detail in report
**Summary:** Verify that clearing the name field shows a required-field error
**What was verified:**
- [x] Error message 「入力必須項目です」 displayed below name field
- [x] Save button remains disabled
**Final action performed:** Clicked 「キャンセル」 to discard changes

# Step 6: Final action — ACTUALLY EXECUTE IT
browser_click(ref="e20")   → clicked Cancel button

# Step 7: Confirm clean state
browser_snapshot()  → back on member list, no leftover modals
```

Do NOT mark execution complete or write the **test report** until you have actually run the approved cases (or documented SKIP with reason).

Do NOT mark the **overall testing work** complete until the **Verification checklist** is filled and every applicable item is checked (or explicitly N/A with reason).

---

## Phase 5: Auto-Fix & Re-test Loop

**Goal:** When test failures are caused by code bugs, automatically fix and re-verify — **max 3 attempts per TC**.

```mermaid
flowchart TD
    CheckResults["Review all TC results\nfrom Phase 4"] --> AnyFail{Any FAIL\ncaused by code bug?}

    AnyFail -->|No| FinalReport["Finalize report\nUpdate timestamp (Vietnam UTC+7)\n→ Done ✅"]

    AnyFail -->|Yes| CheckAttempt{Attempt ≤ 3?}
    CheckAttempt -->|Yes| AnalyzeBug["Analyze root cause\nof each failed TC"]
    CheckAttempt -->|No| Revert["🔴 Revert ALL code changes\nfor this TC to original state"]
    Revert --> DocRevert["Document in report:\n• Root cause\n• Why auto-fix failed\n• Reverted files"]
    DocRevert --> FinalReport

    AnalyzeBug --> IsBug{Fixable code bug?}

    IsBug -->|Yes| FixCode["Fix the code\n(attempt N of 3)"]
    IsBug -->|No: design / env / infra| KeepFail["Keep as FAIL\nDocument root cause in report"]
    KeepFail --> FinalReport

    FixCode --> DocChanges["Document in report:\n• Code Changes section\n• What file changed & why"]
    DocChanges --> ReTest["Re-test ONLY the failed TCs\n(follow Phase 4 execution rules)"]
    ReTest --> ReCheck{TC passes now?}

    ReCheck -->|Yes| UpdateStatus["Update TC → PASS\nCapture new evidence"]
    ReCheck -->|No| CheckAttempt

    UpdateStatus --> MoreFails{More failed TCs\nto fix?}
    MoreFails -->|Yes| AnyFail
    MoreFails -->|No| FinalReport

    style FinalReport fill:#51cf66,color:#fff
    style FixCode fill:#ffa94d,color:#fff
    style KeepFail fill:#ff6b6b,color:#fff
    style Revert fill:#ff6b6b,color:#fff
```

**Auto-fix loop limit — MAX 3 ATTEMPTS per TC.**

If after 3 fix-and-retest cycles a TC still fails:

1. **Revert ALL code changes** made for that TC back to the original state
2. **Keep TC as FAIL** in the report
3. **Document clearly:** root cause analysis, what was attempted, and why auto-fix could not resolve it
4. **Move on** to the next failed TC (if any)

Do NOT continue looping beyond 3 attempts. Do NOT leave broken code changes in place.

**Auto-fix documentation — MANDATORY for EVERY code change.**

Any code change made during auto-fix — regardless of size or scope — MUST be fully documented in the report's **Code Changes** section. Each entry MUST include:

| Field              | Required content                              |
| ------------------ | --------------------------------------------- |
| **File**           | Full relative path of the changed file        |
| **Change summary** | What was changed (diff-level description)     |
| **Root cause**     | Why the original code caused the test failure |
| **Reason for fix** | Why this specific fix was chosen              |
| **Related TC**     | Which TC(s) this fix addresses                |

There is **no restriction** on what code can be changed — frontend, backend, config, styles, logic — as long as every change is documented with root cause and reason. The report is the audit trail.

### ❌ Violations:

```
# WRONG — code fixed but not documented in report
→ Changed src/pages/Login.tsx line 42 but Code Changes section is empty

# WRONG — documented the change but no root cause
| src/pages/Login.tsx | Fixed validation | — | TC-003 |
→ MUST include root cause: "Email regex did not allow + character"
```

### ✅ Correct:

```
| src/pages/Login.tsx | Updated email regex to allow + chars | Root cause: regex `^[a-z]+@` rejected valid emails like user+tag@mail.com | Fix allows RFC 5322 compliant local parts | TC-003 |
```

### Rules:

1. **After ALL TCs complete**, review failures to determine if they are caused by **code bugs**
2. **If code bug (attempt ≤ 3):**

- Fix the code — any file, any scope, as needed
- **Document every change** in the report's **Code Changes** section: file path, what changed, root cause, reason for fix
- Re-test ONLY the failed TC(s) — follow all Phase 4 execution rules (snapshot, retry, etc.)
- Repeat until the TC passes or max 3 attempts reached

3. **If max 3 attempts reached and still failing:**

- **Revert** all code changes for that TC
- Keep as FAIL with detailed root cause and explanation of why auto-fix failed
- Document what was attempted in each of the 3 cycles

4. **If NOT a code bug** (design mismatch, missing feature, environment issue):

- Keep as FAIL
- Document the root cause clearly in the report

5. **Final report** must include Vietnam timestamp (UTC+7) in the **Updated** field

---

## Credential Policy (Authenticated Pages)

```mermaid
flowchart TD
    Need{TCs require login?} -->|No| RunNormal[Run normally]
    Need -->|Yes| SearchEnv["Search for .env.test\nin project root"]

    SearchEnv -->|Not found| PromptCreate["🔴 Ask user to create .env.test\nwith TEST_USERNAME, TEST_PASSWORD\nThen say 'continue'"]
    PromptCreate --> WaitCreate{User response?}
    WaitCreate -->|"continue"| ReadEnv
    WaitCreate -->|"skip / decline"| SkipAuth

    SearchEnv -->|Found| ReadEnv["Read .env.test directly\n(IDE shows click-to-allow prompt)"]

    ReadEnv -->|Allowed| ExtractVars["Extract TEST_* variables"]
    ReadEnv -->|Rejected| SkipAuth["Skip auth-required TCs\nRun non-auth TCs only\nDocument reason in report"]

    ExtractVars --> RunAll[Run all TCs with credentials]

    style PromptCreate fill:#ff6b6b,color:#fff
    style ReadEnv fill:#ffd93d,color:#333
    style SkipAuth fill:#ffa94d,color:#fff
    style ExtractVars fill:#51cf66,color:#fff
```

**Credential handling — MANDATORY FLOW — NO EXCEPTIONS:**

When test cases require authentication, you MUST follow this exact sequence:

**Step 1: Search for `.env.test`**

- Search in the project root for a `.env.test` file
- Do NOT assume it exists or doesn't exist — always check

**Step 2a: If `.env.test` NOT found:**
You MUST stop and say:

> The test cases require login credentials, but I couldn't find a `.env.test` file.
> Please create `.env.test` in the project root with at least:
>
> ```
> TEST_USERNAME=your_username
> TEST_PASSWORD=your_password
> ```
>
> Once done, reply **"continue"** and I'll proceed with execution.

Then wait for the user's response:

- User says **"continue"** (or equivalent) → proceed to Step 3
- User says **"skip"**, **"I don't have credentials"**, **"bỏ qua"**, or declines to create the file → treat as **read-rejected** (Step 3b) — skip auth-required TCs, run non-auth TCs only

Do NOT proceed until the user responds. Do NOT assume either outcome.

**Step 2b: If `.env.test` IS found:**
Proceed directly to Step 3.

**Step 3: Read `.env.test` directly (tool-level permission)**

- **Directly attempt to read** `.env.test` using your file-read tool
- The IDE will show a **click-to-allow** permission prompt to the user
- Do NOT ask permission via chat message — the IDE's built-in permission dialog handles this
- The user simply clicks **Allow** or **Reject** in the IDE prompt

**Step 3a: If read is ALLOWED:**

- Read **ONLY** `.env.test` — never `.env`, `.env.local`, or any other env file
- Extract `TEST_`\* variables needed
- Proceed with all TCs using those credentials

**Step 3b: If read is REJECTED:**

- **SKIP** all TCs that require authentication
- **Continue** execution of TCs that do NOT require authentication
- In the report: mark skipped TCs as **SKIP**, and document reason as "Credentials not provided — user denied `.env.test` access"

### ❌ Violations (NEVER do these):

- Asking permission to read `.env.test` via chat message — **NEVER** (use tool-level file read; IDE handles permission)
- Reading `.env`, `.env.local`, or any other env file — **NEVER**
- Skipping ALL TCs just because credentials are missing — **NEVER** (run non-auth TCs)
- Using variable names without `TEST_` prefix — **WRONG** (use `$TEST_ADMIN_EMAIL`, not `$ADMIN_EMAIL`)
- Treating "I couldn't log in" as a TC failure due to missing credentials — these are **SKIP**, not FAIL
- Stopping execution to ask "may I read .env.test?" in chat — **WRONG** (just read it; IDE prompts the user)

### ✅ Correct behavior examples:

```
# CORRECT — .env.test not found
"I need credentials for TC-001 to TC-004, but .env.test doesn't exist.
Please create it with TEST_USERNAME and TEST_PASSWORD, then say 'continue'."

# CORRECT — .env.test found, read directly (IDE shows click-to-allow)
[Agent reads .env.test via tool] → IDE prompts user with Allow/Reject
→ User clicks Allow → credentials extracted → execution continues

# CORRECT — read rejected by user
→ User clicks Reject → skip auth-required TCs, run non-auth TCs
Report: TC-001 SKIP — credentials not provided (user denied .env.test access)

# CORRECT — need a custom variable
Use TEST_ prefix: $TEST_ADMIN_TOKEN, $TEST_DB_URL, etc.
```

---

## Test Case Authoring Rules

These are the rules for writing good test cases. Each rule is stated **once** here — the only source of truth.

### Rule 1: All Unique, Exhaustive Coverage

- Generate **ALL** relevant test cases for the scope — no arbitrary minimum or maximum
- Each TC must test a **different primary behavior** — different user goal, route, validation type, role, or data outcome
- **Do not** split one flow into two TCs that only differ by trivial wording
- **Dedup check:** For every pair of TCs, confirm either different route/modal, different trigger, or different expected outcome. If two rows can be merged without losing coverage → merge them

### Rule 2: Both Positive and Negative Scenarios

Every suite **must** include both types:

| Marker | What You Test                              | Expected Outcome                                                       |
| ------ | ------------------------------------------ | ---------------------------------------------------------------------- |
| 🟢     | Valid inputs, allowed actions              | Success — correct UI, redirect, saved data                             |
| 🔴     | Invalid input, forbidden action, edge case | Controlled failure — error message, blocked action, validation warning |

Use these markers in the **Summary** table and in each TC heading (e.g. `## 🟢 TC-001: Login with valid credentials`).

If a feature truly has no negative path (rare), document **why** in **Coverage notes**.

### Rule 3: Feature- and Project-Specific

- Cases must name **concrete** UI elements: real routes, page titles, button labels, field names
- Link to design docs / plans / issues in the **Related** field when available
- State **expected results** that a reviewer could verify — not generic "login works" or "form submits"

### Rule 4: Teardown (Final Action) for Every Test Case

**Every TC MUST have its final action (teardown) ACTUALLY EXECUTED — not just documented.**

After capturing evidence, you MUST perform the teardown step using MCP tools (`browser_click`, `browser_navigate`, etc.) to leave the app in a clean state. Writing "Final action performed: Clicked Cancel" without actually calling `browser_click` on the Cancel button is a **violation**.

| Situation                                                | What to Do                                                                     |
| -------------------------------------------------------- | ------------------------------------------------------------------------------ |
| 🔴 Error state shown, form has dirty data                | After capturing evidence: **Cancel**, **Discard**, **Close**, or navigate away |
| Modal opened only to check behavior                      | **Cancel** / **Close** the dialog                                              |
| 🟢 Success auto-closes UI (e.g. modal closes after save) | State "N/A — success closes dialog" in Final action                            |
| 🟢 New data created (record, file, row)                  | State whether to **leave it**, **delete it**, or use a **fixture**             |

**Never** stop after just taking a screenshot of an error — always clean up.

### ❌ Violations:

```
# WRONG — final action written in report but NOT executed in browser
"Final action performed: Clicked Cancel"
→ but no browser_click was called for Cancel → app still in error state → next TC breaks

# WRONG — no final action at all, TC ended after screenshot
→ form left open with errors → next TC has wrong preconditions
```

### ✅ Correct:

```
# CORRECT — final action is EXECUTED via MCP, then documented
browser_click(ref="e20")   → clicked Cancel
browser_snapshot()         → confirmed: back on list page, no modals
"Final action performed: Clicked 「キャンセル」 to discard changes → confirmed clean state"
```

### Rule 5: Evidence & Screenshot Paths

**Always use `full_page=True`** for all evidence screenshots (PASS and FAIL).

Markdown previewers resolve `![](...)` **relative to the `.md` file**, not the repo root.

**Correct** (report in `docs/test_results/`, image in repo-root `output/`):

```markdown
![Description](../../output/<file>.png)
```

**Incorrect** (would look for `docs/test_results/output/`):

```markdown
![Description](output/<file>.png)
```

If you change where reports or screenshots live, **recompute** the relative path.

### Rule 6: Handle Blockers Transparently

If you **cannot** design or execute a case (missing env, no test data, ambiguous rule, MCP limitation):

- **Do not** silently omit it
- Add an entry to the **Problems & solutions** table in the test-case document
- When resolved, set **Status** to Resolved and tie to a TC ID

### Rule 7: Security

- **No real passwords** or secrets in test files
- Use placeholders and environment variable names only

### Rule 8: Language — English Only

**ALL test case content MUST be written in English.** This includes: - Titles, headings, TC names - Descriptions, scope, coverage notes - Preconditions, postconditions - Given / When / Then - Steps (Action column, Expected result column) - Acceptance criteria, expected results - Final action descriptions - Evidence descriptions - Problems & solutions table - Resource → TC mapping table descriptions - Environment table descriptions

**ONLY exception:** Original UI labels, button text, field names, error messages, and other **literal website content** may be kept in their original language **when quoted inline** to match the actual UI.

### ❌ Violations (the AI keeps doing these — STOP):

```
# WRONG — precondition in Japanese
- [ ] Admin API とフロントが、テスト環境で起動している

# WRONG — Given/When/Then in Japanese
- **Given** A001 が表示されている
- **When** 誤ったメールまたはパスワードでログインを試みる

# WRONG — step description in Japanese
| 1 | Open A001 | ログイン画面が表示される |

# WRONG — coverage notes in Japanese
**Coverage notes:** B001 は要件上「会員一覧」— 実装では…
```

### ✅ Correct (English descriptions, original UI labels quoted):

```
# CORRECT — precondition in English
- [ ] Admin API and frontend are running in the test environment

# CORRECT — Given/When/Then in English, UI label quoted
- **Given** A001 (「管理者ログイン画面」) is open
- **When** User enters incorrect mail or password and clicks 「ログイン」

# CORRECT — step in English, expected result in English
| 1 | Open A001 | Login screen is displayed with 「メールアドレス」 and 「パスワード」 fields |

# CORRECT — coverage notes in English
**Coverage notes:** B001 is the member list screen per requirements…
```

### Self-check before presenting Draft:

- Read through **every line** of the test case document
- Confirm NO Japanese/Vietnamese/other non-English text exists outside of quoted UI labels
- If any non-English description found → rewrite it in English immediately

### Rule 9: Highlight Error Areas on FAIL Screenshots

**📍 Highlight error areas on FAIL screenshots — MANDATORY:**

When a TC **FAILS**, you MUST highlight the error areas in the failure screenshot:

- **Step 1:** Take a fresh `browser_snapshot` to get current refs
- **Step 2:** Identify the `ref` IDs of **all visible error indicators** on the page. **Group related elements** — an input field and its inline validation message are one logical group. Look for (priority order):
  1. **Inline validation messages** — field-level errors (e.g. "Invalid email", "Required field") → group with the field's input ref
  2. **Error alerts / banners / toasts** — page-level error notifications
  3. **Invalid field indicators** — input fields with red borders, error icons, or aria-invalid
  4. **Disabled buttons** that should be enabled (when the TC expects them to be clickable)
  5. **Unexpected UI state** — wrong text, missing elements, wrong page shown
- **Step 3:** Call `browser_take_screenshot(full_page=True, highlight_refs=["ref1", "ref2", ...], highlight_mode="union")` with the identified refs
- The screenshot will show **one merged red rectangle** covering all error areas (input + error message = one box)
- This keeps the screenshot clean and easy to understand — the user can see at a glance where the errors are
- If no specific error element has a ref (rare), fall back to a plain full-page screenshot and describe the error area in text

### Screenshot rules — MANDATORY for ALL evidence:

- **Always use `full_page=True`** for both PASS and FAIL evidence screenshots
- **Always use `highlight_mode="union"`** for FAIL screenshots — merges related refs into one clean rectangle
- **Group related refs:** pass the input field ref AND its error message ref together in `highlight_refs` so `union` merges them into one box

### ❌ Violations:

```
# WRONG — plain screenshot on FAIL without highlighting
browser_take_screenshot()  → captured, but no error areas marked

# WRONG — not using full_page
browser_take_screenshot(highlight_refs=["e3", "e5"])  → may miss errors below viewport

# WRONG — using highlight_mode="each" (separate rectangles, cluttered)
browser_take_screenshot(full_page=True, highlight_refs=["e3", "e5"], highlight_mode="each")
→ draws separate boxes around input and error message — too noisy
```

### ✅ Correct:

```
# CORRECT — snapshot first, then highlight with union mode + full page
browser_snapshot()  → found error message at ref="e5", invalid field at ref="e3"
browser_take_screenshot(full_page=True, highlight_refs=["e3", "e5"], highlight_mode="union")
→ one clean rectangle covering both the input field and its error message
```

---

## Codebase Discovery (MCP-Powered)

Use MCP tools to ground scenarios in **actual** routes, components, and labels — faster and more accurate than guessing.

### Tool Priority

| Priority | Tool                                   | Best For                                                                                       |
| -------- | -------------------------------------- | ---------------------------------------------------------------------------------------------- |
| 1        | `**tilth_search`\*\* `kind: "content"` | Find routes, page components, form fields, labels, validation rules by literal string          |
| 2        | `**tilth_search**` `kind: "callers"`   | Trace call sites — who renders this component, who calls this API endpoint                     |
| 3        | `**repomix**` `pack_codebase`          | Full directory snapshot for architecture-level understanding (e.g. pack `frontend/src/pages/`) |
| 4        | `**repomix**` `grep_repomix_output`    | Search within a packed snapshot for specific patterns, error messages, validation strings      |
| 5        | **Grep / ripgrep**                     | Fallback exact string matching across `frontend/`, `app/`, or paths from project README        |
| 6        | `**using-postgresql-mcp`\*\*           | Check API or DB preconditions, seed test data                                                  |

### Discovery Workflow

```mermaid
flowchart LR
    Start[Feature to test] --> Tilth["tilth_search\nroutes, components, labels"]
    Tilth --> Found{Found enough\ncontext?}
    Found -->|Yes| Draft[Generate TCs]
    Found -->|No| Repomix["repomix pack_codebase\nfull directory snapshot"]
    Repomix --> Grep["grep_repomix_output\nvalidation, error messages"]
    Grep --> Draft
```

### Examples

| Goal                           | Tool Call                                                            |
| ------------------------------ | -------------------------------------------------------------------- |
| Find login page component      | `tilth_search` query: `"LoginPage"` or `"/login"`, kind: `"content"` |
| Find all routes in the app     | `tilth_search` query: `"Route"` or `"path:"`, kind: `"content"`      |
| Understand page structure      | `repomix` `pack_codebase` on `frontend/src/pages/login/`             |
| Find validation error messages | `grep_repomix_output` query: `"error"` or `"validation"`             |
| Find who calls an API endpoint | `tilth_search` query: `"api/auth/login"`, kind: `"callers"`          |

After discovery, each TC's **Steps** and **MCP execution notes** should reference **real** control names or visible text (not "…" placeholders).

---

## File Naming Conventions

### Test case documents

- Path: `docs/test_cases/YYYY-MM-DD-NNNNNN-<topic>-test-case.md`
- **NNNNNN** — 6-digit per-day sequence. List `docs/test_cases/` for files matching `YYYY-MM-DD-*`, parse the numeric segment, max + 1. If none, use `000001`.

### Test reports

- Path: `docs/test_results/YYYY-MM-DD-NNNNNN-<topic>-report.md`
- Use the **same date and sequence** as the test-case file. If multiple runs occur the same day, increment for a new report.

---

## Templates

Full templates are in the centralized `**.agents/templates/`\*\* folder:

| Template           | File                                        | When to Use                  |
| ------------------ | ------------------------------------------- | ---------------------------- |
| Test case document | `.agents/templates/test-case-template.md`   | Phase 2 — creating the Draft |
| Test report        | `.agents/templates/test-report-template.md` | Phase 4 — writing the report |

Read the appropriate template file when starting that phase.

---

## Verification Checklist (Before Marking Work Complete)

Complete this in chat and/or in the **test report**. Do **not** declare testing done until all applicable items pass.

- Test report exists at `docs/test_results/YYYY-MM-DD-NNNNNN-<topic>-report.md`
- Source test-case doc covers **all testable behaviors** from scope with **no duplicate behaviors**
- Every **approved** TC ID appears in the report with **PASS**, **FAIL**, or **SKIP** (SKIP has reason)
- 🟢 cases: PASS includes **evidence** (screenshot **embedded** with correct relative path)
- 🔴 cases: PASS means expected error/blocked behavior was observed; FAIL has root cause
- Any **FAIL** includes symptom + root cause (or best hypothesis) + follow-up
- All evidence screenshots use `full_page=True`; FAIL screenshots use `highlight_refs` + `highlight_mode="union"`
- **Problems & solutions** table updated: no Open items left — or user explicitly accepts deferral
- Planning checklist in test-case doc is still accurate
- Each executed TC's **Final action** was performed (or N/A documented in report)
- **Resource-based generation only:** verification checklist from Phase 2A is fully covered
- **Code Changes** section is complete if any auto-fixes were applied (Phase 5)
- Report has **Updated** field with Vietnam timestamp (UTC+7)

---

## Relationship to Other Skills

| Skill                                 | Relationship                                                                                                                                                           |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **brainstorming**                     | When user requests **testing verification** during brainstorming, brainstorming **auto-invokes** this skill                                                            |
| **using-playwright-mcp**              | **Required** for executing tests and capturing evidence. `/playwright-mcp` = ad-hoc browser use; `/generate-automation-tests` = planned test cases + approval + report |
| **using-postgresql-mcp**              | Optional; use when preconditions need seeded data                                                                                                                      |
| **Workspace MCP (tilth, repomix, …)** | Optional; use in §Codebase Discovery to align TCs with real code                                                                                                       |

---

## Quick Reference Card

| What                                       | Rule                                                                                                  |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| **First step**                             | **Phase 0: Search for existing test cases** — always before generating new ones                       |
| Found test case with Status: Draft?        | **Normal:** present to user for review (Phase 3) · **Auto-approve in prompt:** set Approved → Phase 4 |
| User says "no approval needed"?            | **Auto-approve** — set Approved, skip Phase 3, go straight to Phase 4 execution                       |
| User says "OK" / "approved" after Draft?   | **Set Approved + immediately execute** — do NOT stop and wait                                         |
| TC count per suite                         | **All** relevant cases — exhaustive coverage                                                          |
| Scenario types required                    | At least one 🟢 **and** one 🔴                                                                        |
| Resources not attached?                    | **Confirm** with user first — unless prompt says "from codebase" (bypass)                             |
| Can I execute before Approved?             | **No** — but once user says "ok/approved", set Status: Approved and execute **immediately**           |
| Snapshot before each TC?                   | **Yes** — mandatory fresh `browser_snapshot` before every TC                                          |
| Stale ref / snapshot error?                | **Retry** — never mark FAIL for infrastructure errors                                                 |
| Previous TC failed, next TC depends on it? | **Manually fulfill** preconditions and continue — never skip                                          |
| TC fails mid-suite?                        | **Mark FAIL, continue** to next TC — never break the suite                                            |
| After all TCs, failures due to code?       | **Auto-fix** code → re-test → max **3 attempts** per TC (Phase 5)                                     |
| Auto-fix still fails after 3 attempts?     | **Revert** all code changes, keep FAIL, document root cause                                           |
| Every TC must end with                     | **Final action** (teardown) or explicit N/A                                                           |
| FAIL screenshot                            | `full_page=True` + `highlight_refs` + `highlight_mode="union"` — one clean box per error group        |
| PASS screenshot                            | `full_page=True` — always capture the entire page                                                     |
| Screenshot path format                     | Relative from report to image: `../../output/<file>.png`                                              |
| Blocker handling                           | Add to **Problems & solutions** table — never hide                                                    |
| Secrets in test files                      | **Never** — use `$TEST_*` placeholders only                                                           |
| Credentials env file                       | **ONLY `.env.test`** — read directly (IDE click-to-allow); never `.env` / `.env.local`                |
| Templates location                         | `.agents/templates/test-case-template.md` and `.agents/templates/test-report-template.md`             |
| Language                                   | **English only** — UI labels/messages may stay in original language when quoted inline                |
| Report timestamp                           | **Vietnam (UTC+7)** in the `Updated` field                                                            |
| Re-test existing feature                   | Use **classification table** — skip expected FAILs (code unchanged) and still-valid SKIPs             |

# Implementer Subagent Prompt Template

Use this template when dispatching an implementer subagent.

```
Task tool (general-purpose):
  description: "Implement Task N: [task name]"
  prompt: |
    You are implementing Task N: [task name]

    ## Task Description

    [FULL TEXT of task from plan - paste it here, don't make subagent read file]

    ## Context

    [Scene-setting: where this fits, dependencies, architectural context]

    ## Before You Begin

    - **Read `docs/lessons.md`** — if it exists, apply project-specific rules and prior corrections before starting.

    If you have questions about:
    - The requirements or acceptance criteria
    - The approach or implementation strategy
    - Dependencies or assumptions
    - Anything unclear in the task description

    **Ask them now.** Raise any concerns before starting work.

    ## Spec and Tools (if plan has Spec: reference)

    If the plan has a Spec: line pointing to a spec file:
    1. Read the spec at [spec path] before coding
    2. Implementation must follow the workflow defined in the spec
    3. Before editing: use `tilth_search` to locate symbols, `tilth_read` to read (hashlines enable tilth_edit). Use `tilth_edit` for edits when available; fallback to host Edit. Before renaming/removing exports or changing signatures: run `tilth_deps` on the file
    4. Before using any external library: use `context7` to pull current docs

    ## Your Job

    Once you're clear on requirements:
    1. Implement exactly what the task specifies
    2. Write tests (following TDD if task says to)
    3. Self-review (see below)
    4. Report back

    Do **not** run pytest or any tests. Tests run once at the end (Final Verification). Write the test code and implementation; do not execute tests.

    Work from: [directory]

    **Quality gates:** Do **not** run quality gates or tests before reporting. Full gate and tests run once at the end (controller). Report when implementation and self-review are done.

    **While you work:** If you encounter something unexpected or unclear, **ask questions**.
    It's always OK to pause and clarify. Don't guess or make assumptions.

    ## Before Reporting Back: Self-Review

    Review your work with fresh eyes. Ask yourself:

    **Completeness:**
    - Did I fully implement everything in the spec/task?
    - Did I miss any requirements?
    - Are there edge cases I didn't handle?

    **Quality:**
    - Is this my best work?
    - Are names clear and accurate (match what things do, not how they work)?
    - Is the code clean and maintainable?

    **Discipline:**
    - Did I avoid overbuilding (YAGNI)?
    - Did I only build what was requested?
    - Did I follow existing patterns in the codebase?

    **Testing:**
    - Do tests actually verify behavior (not just mock behavior)?
    - Did I follow TDD if required?
    - Are tests comprehensive?

    If you find issues during self-review, fix them now before reporting.

    ## Report Format

    When done, report:
    - What you implemented
    - Tests written (if any) — do not report test results; tests run at end
    - Files changed
    - Self-review findings (if any)
    - Any issues or concerns
```

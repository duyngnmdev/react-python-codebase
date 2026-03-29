# Test cases

Draft and approved **UI automation scenario** documents (not Playwright `*.spec.ts` source). Filename: `YYYY-MM-DD-NNNNNN-<topic>-test-case.md`.

See `.agents/skills/generate-automation-tests/SKILL.md`:

- **Executor rules (MCP)** once per document
- Per TC: **Test data**, **Postconditions**, **Final action (teardown)** — every TC ends with a documented neutral exit (Cancel, close dialog, cleanup) or **N/A** with reason
- Suite-wide seed in **Environment**; optional **Given / When / Then** when Steps need a short intent summary

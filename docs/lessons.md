# Lessons Learned

> Project-specific rules and past corrections for this repository. Read this at the start of each session before brainstorming or planning.

## Format

```markdown
### [YYYY-MM-DD] Lesson Title

- **Context**: What task was being worked on
- **Mistake**: What went wrong
- **Correction**: What the user said
- **Rule**: The rule to follow in the future
```

## Lessons

### [2026-03-29] Keep workflow docs and templates aligned

- **Context**: Updating skills/templates (`.agents/`) or the workflow docs (`docs/`) in this repo.
- **Mistake**: Changing one artifact (e.g. a skill or template) but forgetting to update the docs that explain it (or vice versa), leaving the repo internally inconsistent.
- **Correction**: Treat `README.md`, `docs/WORKFLOW.md`, and `docs/README.md` as user-facing entry points; keep them consistent with actual file paths and behavior.
- **Rule**: When you change `.agents/skills/`, `.agents/templates/`, or `.agents/rules/`, also check whether `README.md`, `docs/WORKFLOW.md`, and `docs/mcp-config.md` need updates.

### [2026-03-29] Use platform-appropriate terminal syntax

- **Context**: AI used the wrong terminal syntax for the user’s OS/shell.
- **Mistake**: Defaulting to bash/Unix syntax in PowerShell (or vice versa), causing copy/paste failures.
- **Correction**: Use syntax that matches the user's OS and shell (from environment context / user_info).
- **Rule**: See `.agents/rules/terminal-platform-aware.mdc`. In PowerShell, use `;` and `2>$null`. In bash/zsh, use `&&` and `||`.

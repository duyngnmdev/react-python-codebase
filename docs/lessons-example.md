# Lessons Learned — Example

> Copy this file to the project root as `docs/lessons.md`. Add project-specific rules and past corrections. Implementers and brainstormers should read it at the start of each session.

## Format

```markdown
### [YYYY-MM-DD] Lesson Title

- **Context**: What task was being worked on
- **Mistake**: What went wrong
- **Correction**: What the user said
- **Rule**: The rule to follow in the future
```

## Example: Platform-Appropriate Terminal Syntax

```markdown
### [YYYY-MM-DD] Use Platform-Appropriate Terminal Syntax

- **Context**: AI used the wrong terminal syntax (e.g. on Windows with PowerShell).
- **Mistake**: AI defaults to bash/Unix syntax, which fails in PowerShell (e.g. `&&`, `||`, `2>nul`).
- **Correction**: Use syntax that matches the user's OS and shell (from `user_info`).
- **Rule**: See `.agents/rules/terminal-platform-aware.mdc`. In PowerShell, use `;` and `2>$null`. In bash, use `&&` and `||`.
```

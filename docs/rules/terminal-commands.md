# Terminal Commands — Platform-Aware Rules

> This common rule helps prevent the AI from using the wrong terminal syntax across projects. Copy `.agents/rules/terminal-platform-aware.mdc` into your project when adopting the AI Workflow.

## Problem

AI often defaults to bash or other Unix-style syntax. On Windows with PowerShell, commands like `&&`, `||`, or `2>nul` fail. On macOS and Linux, PowerShell syntax fails as well.

## Solution

**Platform-aware rule:** The AI checks `user_info` (OS, Shell) and uses the correct syntax for that environment.

## Detection

| OS (user_info) | Shell      | Syntax          |
| -------------- | ---------- | --------------- |
| win32          | powershell | PowerShell      |
| win32          | cmd        | cmd             |
| darwin / linux | bash, zsh  | bash            |
| unknown        | unknown    | bash (fallback) |

## Common Mappings

| Pattern         | PowerShell               | bash/zsh       |
| --------------- | ------------------------ | -------------- |
| Chaining        | `;`                      | `&&`           |
| Or              | `; if (-not $?) { ... }` | `\|\|`         |
| Suppress stderr | `2>$null`                | `2>/dev/null`  |
| Env var         | `$env:VAR = "x"`         | `export VAR=x` |

## Usage in Projects

1. **Copy rule:** Copy `.agents/rules/terminal-platform-aware.mdc` into your project's `.agents/rules/` directory.
2. **Reference in skills:** Skills that run terminal commands should include a note such as: "Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`."
3. **Quality gates:** In `AGENTS.md` or plan headers, show both variants: `PowerShell: cmd1; cmd2` | `bash: cmd1 && cmd2`

## Integration with AI Workflow

- **AGENTS.md:** Include a Terminal Commands section with a link to the rule.
- **Skills:** `executing-plans`, `writing-plans`, `subagent-driven-development`, and `using-context-hub` should all reference the rule.
- **docs/lessons.md:** Add a lesson when a user corrects the syntax, for example: "Use platform-appropriate syntax per terminal-platform-aware rule."

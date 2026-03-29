---
name: generate-release-artifacts
description: Generate changelog, git commit message, PR title, and PR description for changes. Use when preparing a release, creating a PR, or drafting commit messages. Writes output to docs/release-drafts/.
---

# Generate Release Artifacts

## Overview

Generate changelog, conventional commit message, pull request title, and pull request description for the user's changes. Output is written to `docs/release-drafts/`.

**Announce at start:** "I'm using the generate-release-artifacts skill."

---

## Process

### Step 0: Parse Inline Message (if provided)

The command may be invoked with a natural language message appended, for example:

```
/generate-release-artifacts please generate as the first time I setup the @.cursor and all files related to AI workflow
```

**If a message is present after the command name:**

- Extract it as `{inline_message}` and carry it through all subsequent steps
- Use it as **framing intent and focus context**:
  - **File hints** — if the message references specific files or paths, treat those as priority areas; give them extra attention in the changelog and PR description
  - **Narrative / purpose** — if the message describes intent, reflect that framing in the PR title, commit message tone, and PR description opening
  - **Scope restriction** — if the message narrows focus, filter the diff analysis to that area
- **Do not ask the user to re-explain** anything the message already covers — skip those questions
- Still ask for anything the message doesn't answer (e.g. scope 1 or 2, base branch if needed)

**If no message is present:** proceed normally from Step 1.

---

### Step 1: Ask for Scope

**If scope was not specified in the inline message, ask the user:**

```
Which scope should I use?

1. **Current change** — staged and unstaged diff (what you're about to commit)
2. **Branch changes** — all commits and diff since base branch (detected from checkout or specified)

Reply with 1 or 2.
```

Wait for user confirmation. Do not infer scope from context.

---

### Step 2: Gather Git Data

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`. Examples below use bash; convert for PowerShell when user is on Windows.

**If scope = Current change:**

```bash
git diff --staged
# If empty:
git diff
```

**If scope = Branch changes:**

1. **Resolve base branch:**
   - Run: `git reflog show HEAD | grep "checkout: moving from .* to $(git branch --show-current)" | tail -1`
   - Parse the "from" branch (e.g. `develop`) from the output.
   - If parsed, ask: "Detected base: `{branch}`. Use this? (y/n)" — if `n`, ask "Which base branch?" and use the user's reply.
   - If not parsed or reflog empty, ask: "Which base branch? (main, master, develop, or specify)" — use the user's reply.
   - Fallback: if user doesn't specify or detection fails, try `main` then `master`.

2. **Gather git data:**

```bash
BASE=$(git merge-base HEAD $RESOLVED_BASE 2>/dev/null)
# If BASE empty (e.g. branch doesn't exist): ask user again for valid base
git log $BASE..HEAD --oneline
git diff $BASE..HEAD --stat
git diff $BASE..HEAD
```

**Note:** Ensure `$RESOLVED_BASE` is the resolved branch name (from detection or user input).

---

### Step 3: Generate Artifacts

**Deeply analyze the full diff before writing anything.** Read every changed file. Understand _what_ changed, _why_ it likely changed, and _what behavior or capability_ it adds/fixes/removes. Then mentally group the changes into **logical tasks or capabilities** — not by file, but by what they collectively achieve.

If an `{inline_message}` was provided, use it to shape emphasis and framing.

Produce the following four artifacts:

---

#### 1. Changelog

The changelog summarizes **what was accomplished**, grouped by logical task or capability area. It is written for a developer reading the git history — they want to understand _what changed and why_, not get a file listing.

**Rules:**

- **One bullet per task or capability**, not per file. Multiple files that together deliver one feature = one bullet.
- Each bullet answers: _what was built or changed, and what does it enable?_
- Use specific technical terms, names of tools, commands, specs, or behaviors where relevant — but do not list every file.
- You may note key file paths parenthetically when they aid orientation, but the bullet should read as a capability statement, not a file manifest.
- Group under section headings: `### Added`, `### Changed`, `### Removed`, `### Fixed` — only include sections that apply.
- Aim for 5–12 bullets total. If there are many small related changes, fold them into one well-written bullet.

---

#### 2. Git Commit Message

One line only. Conventional Commits format: `type(scope): subject`

- No body, no bullet points
- Subject must summarize the **overall purpose** of all changes in ≤72 characters
- If `{inline_message}` describes the intent, use it to sharpen the subject line
- Types: `feat`, `fix`, `refactor`, `docs`, `chore`, `test`

---

#### 3. PR Title

One concise line (e.g. `feat: add user authentication`). Same conventions as commit message subject.

---

#### 4. PR Description

Write a **thorough, technically detailed** PR description. A reviewer who hasn't seen the diff should understand exactly what was built, how it works, and what it affects.

**Rules:**

- **Opening paragraph (2–4 sentences):** State the purpose of this PR — what problem it solves, what system or workflow it establishes, and why it matters. If `{inline_message}` provides narrative context, use it here.

- **Summary section:** One bullet per logical area of change. Each bullet must:
  - Name the area and key files/paths
  - Explain **what was built or changed**
  - Explain **how it works technically**
  - Explain **what it affects or enables** — what can now happen that couldn't before
  - Use sub-bullets for distinct technical sub-points within one area
  - Aim for 4–8 bullets, each substantive enough to stand alone

- **Test Plan section:** Specific, actionable steps referencing real commands, file paths, or observable outputs. Not "verify it works" — instead describe the exact action and expected result.

- **Related section:** Link specs, design docs, issues, or upstream PRs where applicable.

---

### Step 4: Write Output

**Filename:**

- Branch: `docs/release-drafts/{YYYY-MM-DD}-{branch-slug}-changelog.md` (e.g. `2026-03-10-feat-auth.md`)
- Current: `docs/release-drafts/{YYYY-MM-DD-HHmm}-current-changelog.md`

**Template:**

```markdown
# Release Draft: {branch name or "Current Change"}

**Generated:** {ISO timestamp}
**Scope:** {branch changes | current change}

---

## Changelog

### Added

- {capability bullet}

### Changed

- {capability bullet}

### Removed

- {capability bullet}

---

## Git Commit Message

{type}({scope}): {subject}

---

## Pull Request Title

{title}

---

## Pull Request Description

{2-4 sentence opening paragraph explaining purpose and context}

## Summary

- **{Area}** (`{key paths}`):
  {what was built, how it works technically, what it enables}
  - {sub-point if needed}

## Test Plan
- [ ] {specific action} → {expected observable result}
- [ ] {specific action} → {expected observable result}

## Related
- Spec: {if applicable}
- Design doc: {if applicable}
- Issue: {if applicable}
```

---

### Step 5: Report to User

Tell the user the file path and a one-line summary of what was generated.

---

## Edge Cases

- **No changes:** If diff is empty, report "No changes found" and do not write a file.
- **No base branch:** If `main` and `master` both fail, ask user for base branch name.
- **Detected base invalid:** If parsed branch doesn't exist (`git merge-base` fails), treat as detection failure; ask user for base branch.
- **Reflog empty/expired:** Fall back to main/master; if both fail, ask user for base branch name.
- **User declines detected base:** Prompt for base branch name and use it.
- **Worktree:** Works in worktrees; use current worktree's branch and paths.
- **Large diffs (100+ files):** Group into logical capabilities — do not list every file. Identify the 5–10 things that were actually accomplished and write one bullet each.

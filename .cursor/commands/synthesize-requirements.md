---
description: Synthesize structured Markdown from Google Sheets via MCP spec-xlsx-mcp (synthesize_requirements) and .agents/skills/synthesize-requirements/SKILL.md. Translates spec narrative; keeps verbatim only on-screen UI copy and identifiers.
---

# Synthesize structured requirements

Follow **`.agents/skills/synthesize-requirements/SKILL.md`** as the source of truth for conflict handling, output purity, and language policy. Explanatory text defaults to **English** unless `lang` says otherwise.

## Prerequisites

- MCP **`spec-xlsx-mcp`** enabled (see **`README.md`**).
- Templates under **`.agents/spec-templates/`** (`screen-spec.md`, `api-spec.md`, `general.md`).

## Inputs (Google Sheets)

1. **Spreadsheet:** pass **`url`** or **`spreadsheet_id`**; if both are omitted, MCP can use configured default sheet URL (`MCP_DEFAULT_GOOGLE_SHEET_URL`).
2. Optional **`lang`** for explanatory text.
3. Optional **`sheet_title`:** if the user specifies a sheet/tab name, pass it as `sheet_title` in the MCP call.

## Workflow (Google Sheets)

1. Ensure **`docs/requirements/`** exists.
2. **Branching rule (mandatory):**
   - **If `sheet_title` is provided by the user:** call **`synthesize_requirements` once** with that `sheet_title` (single-sheet mode). **Do not** run a manifest-first call.
   - **If `sheet_title` is not provided:** call **`synthesize_requirements`** without `sheet_title` (manifest mode), then iterate `visible_sheet_names` with one call per tab.
3. For each per-sheet JSON: use **`markdown_tables`**, **`images`** (files under **`image_output_dir`**), **`suggested_requirements_path`**, **`template_used`** / classification. **Do not** put tool logs, provenance banners, or **`extraction_notes`** into the `.md` — see SKILL **Output purity**.
4. Synthesize using the right template; write to the path from **`suggested_requirements_path`**; embed images using **`images[].relative_path`** (for example `./img-001.jpg`).
5. **Write mode (mandatory):** create/update the requirements file directly in the workspace. Do **not** output Python/shell commands for file creation unless the user explicitly asks for commands.
6. For per-sheet calls (`sheet_title` set), MCP recreates the target requirement directory on path conflict (delete + recreate), so write to `suggested_requirements_path` without manual duplicate handling.
7. Confirm **absolute paths** in **chat** (not as a traceability banner inside the `.md`).

## Optional (no MCP)

Local **`.csv`** / **`.xlsx`** / **`.xls`** — see the table in **SKILL.md**.

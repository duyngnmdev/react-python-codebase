---
name: requirement-synthesis
description: Synthesize structured Markdown requirements from Google Sheets via MCP tool `synthesize_requirements` and local spec-templates; default authoring language English; verbatim only for user-visible UI copy and identifiers, spec narrative translated.
---

# Requirement synthesis (structured Markdown)

Use when the user wants a **clear, structured** requirements document in Markdown — not a raw grid dump. The MCP tool returns **raw extraction JSON only**; **you** write the final file.

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

## Output purity (reader-facing)

The final `*-requirements.md` is a **reader-facing spec** (BA/PM/dev). Do not treat it as a tool run log.

**Do not write into the requirements file:**

- Provenance banners: spreadsheet title, export date used only for traceability, `Template: …`, or classifier fields such as `classification_confidence`.
- Any section titled like “extraction notes”, “MCP notes”, or “tool notes”.
- Verbatim paste of `extraction_notes`, or technical image provenance in prose (`source:`, `formula_url` vs `xlsx_media`, and similar).
- Phrases such as “theo extraction” / “trong extraction” unless that exact text is a **literal cell value** (rare).

**Keep in chat only (tell the user there):** full `extraction_notes`, `failed_sheets`, absolute paths you report, template ambiguity, `classification_confidence`, manifest vs per-sheet iteration.

**Belongs in the file:** business identifiers from the sheet (Screen ID, URLs, design links), field/API tables, and image embeds using `images[].relative_path` (for example `![caption](./img-001.jpg)`) with optional short captions in the authoring language.

## Prerequisites

- MCP server **`spec-xlsx-mcp`** (see project `README.md`) enabled in the client.
- Templates under **`.agents/spec-templates/`**: `screen-spec.md`, `api-spec.md`, `general.md`.

## Outputs

Write to:

`docs/requirements/YYYY-MM-DD-<slug>/YYYY-MM-DD-<slug>-requirements.md`

- **`YYYY-MM-DD`:** today’s date (export date) in **local date** `YYYY-MM-DD`.
- **`<slug>`** (filesystem-safe): use the **same stem** as the MCP response:
  - Parse from `suggested_requirements_path` in the tool JSON (filename without `-requirements.md`), **or** derive from `sheet_title` / spreadsheet title using the slug rules below so the path matches `image_output_dir` (the same requirement directory stem).

### Slug rules

1. Trim whitespace; lowercase ASCII where reasonable (keep non-Latin letters if needed, but replace spaces with `-`).
2. Replace spaces with `-`; collapse multiple `-` to one.
3. Remove characters not allowed on Windows file names: `<>:"/\|?*`.
4. Trim leading/trailing `-`; max length ~80 characters (truncate if needed).
5. If the same day + slug directory already exists, MCP **force recreates** that specific requirement directory (deletes then recreates it). Never delete `docs/requirements/` itself.

## Primary workflow (Google Sheet)

1. Ensure **`docs/requirements/`** exists.
2. **Branching rule (mandatory):**
   - If the user already provides a sheet/tab name, call `synthesize_requirements` **once** with that `sheet_title` (single-sheet mode). Do **not** do a manifest-first call.
   - If the user does not provide a sheet/tab name, call `synthesize_requirements` without `sheet_title` to get the manifest (`visible_sheet_names`, `iteration_mode="per_sheet"`), then iterate tabs.
3. **All visible sheets (only when no sheet was specified):** For each name in `visible_sheet_names` (workbook tab order; hidden tabs are not listed), call **`synthesize_requirements` again** with the same spreadsheet identifier and **`sheet_title`** set to that tab name. On partial failure (one tab errors), **continue** the rest and collect a `failed_sheets` list for the user.
4. Read the JSON (for each extraction call that includes `sheet_title`):
   - **`markdown_tables`**: source tables/metadata for synthesis.
   - **`images`**: `relative_path` / `file_name` / `source` (`formula_url` vs `xlsx_media`). Images are already on disk under **`image_output_dir`**; embed in the doc using **`images[].relative_path`** (for example `./img-001.jpg`).
   - **`extraction_notes`**: Drive/XLSX caveats, download errors, and whether floating images were scoped to one sheet or taken from the whole workbook export.

- **`template_used`**, **`source_type`**, **`classification_confidence`**: pick **`.agents/spec-templates/`** (`screen-spec.md`, `api-spec.md`, or `general.md`). If uncertain, use **`general.md`** and explain ambiguity in **chat** (not as a banner in the requirements file).

`extraction_notes`, `template_used`, and `classification_confidence` inform how you synthesize and what you report in **chat**; do **not** add a “tool notes” or “MCP” section to the Markdown file.

5. **Synthesize:** rewrite into structured Markdown — grouping rows, trimming empty grid noise; use the authoring language for **specification narrative**, and preserve **verbatim only** user-visible UI copy and identifiers per **Language and translation**.
6. **Do not** invent requirements; only reorganize and clarify what the source supports.
7. Write **one** requirements file **per successful extraction call with `sheet_title`** to **`suggested_requirements_path`** from that call’s JSON (stem is `YYYY-MM-DD-<sheet-slug>`). When using manifest mode, the manifest-only call uses an `untitled` stem for suggested paths — use it only as a placeholder; real outputs use each per-sheet `suggested_requirements_path`. Tell the user the **absolute paths**.
8. **Write mode (mandatory):** create/update files directly in the workspace. Do **not** emit Python/shell commands to create files unless the user explicitly asks for commands.

## Optional inputs (without MCP)

| Kind                | How to load                                                                                                                                          |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`.csv`**          | Read the file from the workspace path (UTF-8; handle BOM if present).                                                                                |
| **`.xlsx`**         | If the repo has a helper script, run it from repo root; use stdout as tabular text for synthesis. Otherwise ask the user to use Google Sheets + MCP. |
| **`.xls`** (legacy) | Ask the user to export **CSV** or **xlsx**, or upload to Google Sheets.                                                                              |

**UI-visible copy** from the source stays **unchanged** unless the user explicitly asks to translate it — see **Language and translation**. Specification narrative is translated to the authoring language; do not treat whole cells as “verbatim” just because the sheet is monolingual.

## Style rules

- The written file should read like an internal requirements document, not a log of running a tool.
- Headings: `#` … `####` consistent within the document.
- For what to translate vs keep verbatim, follow **Language and translation** below.

## Language and translation

Write the document in the **authoring language** (default **English** or user `lang`; professional IT tone for English). **Verbatim source language applies only to text that the end user actually sees or reads in the product UI** (plus stable identifiers), not to every cell in a screen-definition sheet.

### Keep verbatim (do not translate)

- **Stable identifiers and references:** screen/item/API IDs, URLs, paths, environment placeholders, codes, and similar **as documented** (not user-facing sentences).
- **User-visible UI copy:** labels, titles, button/link text, placeholders, in-UI helper text, and **error/validation messages as shown to the user** (including exact punctuation).
- **Clearly quoted UI excerpts** inside a cell (e.g. text in `「」`, `""`, or lines explicitly labeled as the message shown).

### Translate into the authoring language

- **Specification and implementer-facing text** in any column or row: descriptions of **behavior**, **flow**, **success/failure handling**, **navigation intent**, **visibility rules** (e.g. “always”, “when condition X”), and **sheet shorthand** for required/optional/type when that shorthand is **analyst notation**, not the literal string painted on the control.
- **Designer/author notes** (e.g. “show in red per wireframe”) that explain implementation or presentation, unless that sentence is itself the exact string shown in the UI.

**Rule of thumb:** If a reasonable tester could **see that exact string on screen** during normal use, keep it verbatim. If it **explains what the system does** or **how to read the spec**, translate it.

### Mixed cells

Source cells often combine **narrative** (translate) with **embedded UI strings** (verbatim). **Split them:** translate the narrative into the authoring language; keep only the user-visible snippets in the source language — often clearest as **`[…]`** after the English sentence, or a dedicated “UI text (verbatim)” fragment in the table row.

### Anti-patterns

- Keeping **entire** “Action / behavior”, “Required”, or “Visibility” cells in the source language when most of the content is **not** on-screen copy.
- Treating **column names** or **sheet layout** as a signal that all values in that column must stay untranslated; columns are organizational — classify by **user-visible vs spec**, not by header title alone.

### When narrative language ≠ UI language

Typical on 画面定義書: English (or `lang`) prose + **verbatim** UI strings from the product language. Prefer: English/`lang` for summaries and spec columns; verbatim UI in **`[]`** where inline, or in dedicated “Label / message (verbatim)” cells/columns as appropriate.

## Conflict handling policy

- Treat the MCP-provided `suggested_requirements_path` as authoritative.
- For per-sheet extraction calls (`sheet_title` set), when MCP detects an output path conflict, it force recreates the same requirement directory (delete + recreate). Do not attempt to preserve prior files in that directory.
- Do not manually delete broader folders; only work within the path produced by MCP.
- Always recreate and rewrite the requirements file for each successful run, even when the newly synthesized content is identical to the previous version.

## Completion checklist

- [ ] No new requirements invented beyond the source.
- [ ] User-visible UI copy and identifiers preserved verbatim; specification narrative translated per **Language and translation**.
- [ ] If template choice is ambiguous, explain in **chat** (no template/confidence banner in the requirements file).
- [ ] Output path matches `docs/requirements/YYYY-MM-DD-<slug>/YYYY-MM-DD-<slug>-requirements.md` rules and aligns with MCP `suggested_requirements_path` / requirement directory stem.
- [ ] Embedded images (if any) use `./img-*.ext` relative to the requirements file.
- [ ] Language and translation policy respected (verbatim **only** for on-screen copy + identifiers; spec text in authoring language; mixed cells split per skill).
- [ ] File recreation rule respected: rewrite output even if content is unchanged.

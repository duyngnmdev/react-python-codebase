# Requirement document (generic template)

Use when document type is **unclear** or **no dedicated template** matches. If classification is uncertain, discuss document type with the user in **chat** — do not put a “classification” or “TBD template” banner in the requirements file.

## Identifiers and links

Extract identifiers, titles, links, and any IDs from the source **verbatim** in a table or list.

## Scope and goal (authoring language — default English)

What this artifact describes; derived only from source material.

## Structured details

Split content into sections that mirror the source (headings, tables, lists). **Do not** add requirements that are not supported by the source.

## Open points

List **business or content** ambiguities that need stakeholder follow-up (not tool/classifier uncertainty).

## Translation policy reminder

- Translate **specification narrative** (scope, flows, explanations) into default English or user-specified `lang`.
- Keep **verbatim:** stable identifiers, URLs, and **user-visible** strings (labels, messages shown to users). Do not treat every sentence in the source as a literal; analyst or author prose belongs in the authoring language — see **`.agents/skills/synthesize-requirements/SKILL.md`** → **Language and translation**.

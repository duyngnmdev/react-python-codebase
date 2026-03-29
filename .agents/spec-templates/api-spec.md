# API specification (template)

Use when the source describes **HTTP/API** contracts. **Do not invent** endpoints, fields, or codes.

## API information

| Field | Value (from source) |
| --- | --- |
| API name / version | |
| Auth | |

## Endpoint

| Method | Path (literal) |
| --- | --- |

## Request

Headers, query, body — tables or fenced JSON **as in source**; field names unchanged.

## Response

Success shape — tables or fenced JSON **as in source**.

## Errors

| Code / condition | Message (literal) | Notes (authoring language) |
| --- | --- | --- |

## Behavior notes (authoring language)

Clarify semantics without changing literals above.

## Translation policy reminder

- Translate **Behavior notes** and the **Notes** column into the authoring language; they describe semantics, not the wire format.
- Keep **wire-level literals** verbatim: method, path, header/query/body field names, status codes, and **response/error message strings** as defined by the API (those are contract text). For UI copy quoted inside a spreadsheet cell, follow the same **user-visible vs spec** split as in **`.agents/skills/synthesize-requirements/SKILL.md`** → **Language and translation**.

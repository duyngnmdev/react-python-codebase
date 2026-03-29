# Screen specification (template)

Use this structure when the source is a **screen / UI definition** (e.g. 画面定義書). Replace placeholder descriptions with content from the source. **Do not invent** fields or behaviors.

## Screen information

| Field | Value (from source) |
| --- | --- |
| Screen ID | |
| Screen / module name | |
| URL | |
| Design link | |

## Summary (authoring language — default English)

Short description of purpose and main user actions.

## Screenshots / demo images (when available)

Embed images using paths **relative to the requirements `.md` file**; use short captions in the authoring language. Example: `./img-001.png`. If there are no images, omit this section or state that there is no illustrative image in the source document.

## Regions / sections

Repeat for each logical group in the source (e.g. search area, list, dialogs).

### {Region name from source}

#### Fields and controls

| Item ID | Original label / text | Type | Required | Input limits | Visibility | Action / behavior | Navigation | Notes (authoring language) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Other

Free-form notes from source (e.g. その他), still separated from invented content.

## Translation policy reminder

- Write **Action / behavior**, **Required**, **Visibility**, **Notes**, and **Summary** in the **authoring language** when that content is **specification narrative** (what happens, when it shows, analyst shorthand). Do **not** paste whole cells untranslated just because the sheet is in another language.
- Keep **verbatim** only text the **end user sees** in the UI (control labels, button captions, in-UI error/toast copy) plus **stable identifiers** (IDs, URLs, paths). In mixed cells, translate the author’s explanation; keep quoted UI snippets verbatim (often in `[]`).

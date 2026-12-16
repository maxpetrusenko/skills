---
name: google-forms-operations
description: Use when reading or filling a Google Form.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [google-forms, prefill, forms, browser, automation]
    category: productivity
---

# Google Forms: read the schema, then prefill

## When to use

- Any `docs.google.com/forms/d/e/<id>/viewform` or `forms.gle/<id>` link, especially project
  intake / reimbursement / discarded-run forms.
- Filling a form on the user's behalf where blind keystrokes cannot be verified (no screencapture,
  remote host, multi-page form).
- Answering "what fields does this form want, and which are required" before promising to fill it.

## 1. Read the schema first — one unauthenticated GET

```bash
curl -s -L "$URL" -o /tmp/form.html
python3 scripts/form_schema.py /tmp/form.html
```

The whole structure sits in a JS literal `FB_PUBLIC_LOAD_DATA_` inside the HTML:

- `data[1][0]` = form description, `data[1][1]` = ordered list of items.
- item = `[question_id, title, required, type, [[entry_id, options, ...]], ...]`.
- `entry_id = item[4][0][0]`; **options live at `item[4][0][1]` as `[[label,...],...]`**.
- type codes: 0 short text, 1 paragraph, 2 radio, 3 dropdown, 4 checkboxes, 5 linear scale,
  7 grid, 8 section header, 9 date, 10 time.
- Type 8 items are section headers, not questions, and carry no entry id.

Reading options from `item[4][0][2]` returns an int and crashes the parse — the offset differs from
what the question id sits at. Print one choice list and check it before building anything on top.

## 2. Resolve short links to the real form id

`forms.gle/<id>` 302s to `/forms/d/e/<id>/viewform`. Resolve once and read the schema from the long
URL:

```bash
curl -s -o /dev/null -w '%{url_effective}\n' -L "https://forms.gle/<id>"
```

A 401/403 on one form while another loads is almost always the wrong form id, not a permission
problem — related announcements often carry two forms (a reimbursement form and a failure/discard
log) that look interchangeable.

## 3. Fill by prefill URL, not by keystrokes

Build `?usp=pp_url&entry.<id>=<value>` (URL-encoded) and open it in the user's own browser. Values
land exactly on every page, the user reviews and submits, and submission stays theirs.

```bash
python3 scripts/prefill_url.py "$FORM_URL" values.json    # {entry_id or title: value}
```

- Radio / dropdown / checkbox values must be the **exact option label**, not an index.
- Checkboxes repeat `entry.<id>` once per selected option.
- Prefill parameters apply to later pages of a paginated form, but a Cmd+A copy of the page only
  shows the **current** page — verify page one, and label the rest "prefilled, unverified" rather
  than claiming verification.
- Entry ids are stable per form; keep them with the task notes instead of re-deriving them.

## 4. Check which account will submit

Copy the rendered page text (Cmd+A / Cmd+C) and read the `... Switch account` line. A Google Form
records the signed-in identity; submitting professional or paid-work forms from the wrong account
invalidates them. If the account shown is not the one the recipient expects, stop and say so.

## Pitfalls

- **Blind typing into a multi-page form is unverifiable** once screen capture is unavailable — the
  tab advances, fields scroll, a section can be silently skipped. Prefill is the only path that
  self-verifies; use it even when the user says "just type it".
- **Do not POST to `formResponse` for a form a human must sign.** A programmatic submit records no
  accountable identity and removes the user's chance to correct answers.
- **Required-field markers live in two places:** a `*` in the rendered text and the flag at item
  index 2 in the payload. A form can be all-optional — check before assuming fields are blocking.
- **Read the description before classifying the form by its filename or link text.** Discard and
  negative-result logs often state that failed attempts are as valuable as submissions, which
  changes what the user is actually obliged to report.

## Files

- `scripts/form_schema.py` — dump questions, types, entry ids, options, required flags as JSON.
- `scripts/prefill_url.py` — build the prefill URL from a `{entry_id|title: value}` JSON map.
- `references/mercor-discarded-run-log.md` — field map for Mercor's pre-work Discarded Run Log.

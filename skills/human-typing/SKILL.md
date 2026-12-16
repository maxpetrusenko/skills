---
name: human-typing
description: Enter approved text with real keystrokes (CUA focus, no paste, no JS select), enforce Studio approval/typing locks, follow Scale WPM, and verify read-back. Enter/Verify only; use human-typing-v2 to draft.
version: 1.5.0
metadata:
  hermes:
    tags: [typing, keystrokes, cua-driver, mercor-studio, human-cadence]
    related_skills: [writing-studio, human-typing-v2, unslop, browser-interaction-qa]
    notion: 417272b5-6797-8168-8afb-f1258d7b6ab8
---
<!-- GENERATED FROM NOTION 438272b5-6797-8189-92a3-dc5cfc6bc7cc v1.5.0 - edit in Notion only -->

# human-typing (Enter & Verify: Keystrokes & Studio Locks)

**Enter -> Verify** only. Drafting in `human-typing-v2`; prose bans/Rule 1 in `unslop`; routing in `writing-studio`.
Legacy Notion: `https://app.notion.com/p/417272b5679781688afbf1258d7b6ab8`

## 1. Approval and Lock Gate (Hard)

- **Type = approve.** Max saying to type text/fields into Studio IS approval. Parent records via `johto-record-approval --quote "<words>" <sha8...>` (or `johto_studio_approve.py <run-id>`). Worker checks sha256 and types exact text. No approval = stop.
- **One typist at a time.** Wrap uniclaw typing cmds (`fleet-gui-run human-type|field-type`, `johto-lane-type`, tmux literal into `hc*`) in `johto-typing-lock run -- <cmd>` (`johto_typing_lock_guard.py`; Enter/Esc/C-c exempt; `JOHTO_STUDIO_UNAPPROVED_OK=1` for URL nav only).

## 2. Enter and Verify Commands

```bash
fleet-gui-run focus-field-cua --label "Opening Prompt"   # CUA only; AXTextArea inside page
johto-typing-lock run -- fleet-gui-run human-type --driver desktop --profile max-natural --text-file /tmp/approved.txt
```

- **Scale WPM = sole speed source.** `~/.agent-fleet/state/human-type-scale.json` (`typing-scale-sync`). Default 65 WPM (`max-natural`). `--fast` / `HUMAN_TYPE_FAST=1` only if Max says "type fast" (resets per task). Lanes = 2x (`--scale 0.5 --pause-scale 0.45`).
- **Stop.** `pkill -f agent-fleet/bin/human-type` or `touch ~/.agent-fleet/state/human-type.stop`.

## 3. Hard Safety and Edit Rules

- **No shortcuts.** Never paste/Cmd+V, JS focus, or Cmd+A on populated fields. Single CUA click after scroll; pass `pid` + `window_id` to `cua-driver`.
- **Two entry modes.** (1) **Append-only** on empty/strict-prefix fields; (2) **Span edit** (Max-approved) on populated fields: click visible pointer, select wrong span, verify, type forward. Full replace only if empty or Max says redo.
- **Runtime typos ON.** Never `--no-errors` on Studio (non-Studio dry cadence only). Typer self-corrects noise; final text matches target, incl. Max's typos.
- **Studio list editor.** Type `* ` only on first list item; use `johto-type-fields` / `johto-studio-field type` (2-line check); strip trailing `\n`.
- **Live Max-input abort.** Exit 10 = Max touched input; stop, no auto-retry, wait >=10s idle. Exit 9 = tap unarmed; type nothing.
- **Verify and stop.** AXTextArea `value` == target + before/after screenshot; mismatch = stop. Two fails = stop and send Max exact values in chat. Test typing code locally first.

## 4. References

- `references/studio-recipes-and-lessons.md` - Opening Prompt recipe, E43 lessons, list editor, abort internals, sync, plan check
- `references/johto-author-proof-and-logging.md` - `johto-skill-proof`, `johto-notion-value`, lint, AI Detection log
- `references/historical-nov-2026-observations.md` - superseded Nov 13-20 Author rules & data (history)

---
name: writing-studio
description: Umbrella router for writing, voice, anti-detection, Medium V6, TTS, and memory prose. Picks the single owning sub-skill, enforces priority order and global gates, and links house references.
version: 2.0.0
metadata:
  hermes:
    tags: [writing, unslop, voice, human-typing, anti-ai-detection, pangram, medium, tts]
---
<!-- GENERATED FROM NOTION 438272b5-6797-8138-a5c3-c17e275922a0 v2.0.0 - edit in Notion only -->

# writing-studio

Single front door for Max's writing, voice, and anti-detection skills. Routes each task to one owning sub-skill without duplicating its rules.

References: `references/inventory.md` (10 skills, paths, sync), `references/house-rules.md` (conflict table, late-2026 findings), `references/max-voice-profile.md` (N=257 benchmarks, 10 samples).

## 1. Routing Table

| Request | Owner skill | Pre-ship gate / tool |
| --- | --- | --- |
| Docs, replies, posts, commits, PRs | `unslop` | `rules_style_lib.py` (`c_unslop`), manual check |
| Max-voice drafts/rewrites (Johto, Code Preferences, notes) | `human-typing-v2` + `unslop` (1 pass max) | `johto_steps_values_guard.py`, `johto-unslop-check`, `cp-ai-check` |
| Enter approved text via keystrokes | `human-typing` (v1) | `johto-typing-lock`, `focus-field-cua`, AXTextArea + screenshot |
| Mercor Code Preferences end-to-end | `human-typing-v2` (author), `human-typing` (enter) | `cp-ai-check`, `cp-postrun-check`, `code-preferences-task-flow` |
| Medium articles (drafts, edits, titles, review) | `~/Desktop/Projects/medium-automation/FRAMEWORK.md` V6 + `unslop` | `verify-medium-v6.py`, `anti-slop-prose-check`, V6 review |
| TTS scripts and spoken prosody | `natural-voice` (`unslop` first) | F5 / Kokoro prosody rules |
| Memory distillation and notes | `memory-unslop` (`unslop` first) | Concrete factual distillation |
| Legacy (`humanizer`, `no-ai-slop`, `favorite-writers-voice`) | Reference only; never stack | Route via `unslop`, V6, or `human-typing-v2` |

Hermes skills live in `~/.hermes/skills/`. Legacy `human-typing` Notion page: `417272b5-6797-8168-8afb-f1258d7b6ab8`.

## 2. Priority Order and Global Gates

Priority: `Rule 1 > Platform Boundary > Medium V6 > unslop > human-typing-v2 > human-typing`

- **Rule 1 pointer.** Preserve Max's raw or dictated wording, typos, and roughness verbatim (prose law owned by `unslop`).
- **One edit pass max.** Run `unslop` OR `human-typing-v2` Pass 2 strip, never both and never `unslop` + `humanizer`.
- **Two-fail stop.** If prose still trips tells after a fresh draft and one strip pass, rewrite from raw bullets or hand raw facts to Max. Never patchwrite. On false flags of human prose, save original text/timestamp first and follow `human-typing-v2/references/late-2026-detector-evidence.md`.
- **Terse handoff.** Deliver path/link + 2-4 lines (what changed, gate result, unverified links).

## 3. Sync Guardrails

- Never put absolute symlinks in `~/.hermes/skills/` (`hermes_skill_fleet_sync.sh` uses `rsync -az` and breaks pro paths on `maxiclaw` / `contabo-vmi3203669`).
- Keep `unslop/SKILL.md` <= 3,500 chars (`~/.local/bin/johto_df/llm.py` reads only the first 3,500 chars).

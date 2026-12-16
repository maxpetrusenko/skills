---
name: writing-studio
description: Umbrella router for writing, voice, anti-detection, Medium V6, TTS, and memory prose. Picks the single owning sub-skill, enforces priority order and global gates, and links house references.
version: 2.1.0
metadata:
  hermes:
    tags: [writing, unslop, voice, voice-pragmatics, human-typing, anti-ai-detection, pangram, medium, tts]
---
<!-- GENERATED FROM NOTION 438272b5-6797-817e-9446-cb21eb9ff5d1 v2.1.0 - edit in Notion only -->

# writing-studio

Front door for Max's writing, voice, and anti-detection skills. Picks one owning sub-skill without duplicating its rules.

Refs: `references/inventory.md` (skills, sync), `references/house-rules.md` (conflicts, late-2026 findings), `references/max-voice-profile.md` (N=257 benchmarks, 10 samples).

## 1. Mutually Exclusive 4-Way Router

1. **Medium and long-form publications** -> `~/Desktop/Projects/medium-automation/FRAMEWORK.md` (`Medium V6`) + `unslop`. Gate: `verify-medium-v6.py`, `anti-slop-prose-check`, V6 review.
2. **Mercor / Johto Studio evals** -> `human-typing-v2` (Diagnostic Audit or Rule 1 Light Cleanup default; Pass 1 only when Max asks) -> `human-typing` (v1 keystrokes). Gate: `johto_steps_values_guard.py`, `johto-unslop-check`, `cp-ai-check`, `cp-postrun-check`, `johto-typing-lock`, `focus-field-cua`.
3. **General docs, commits, PRs, clean non-persona prose** -> `unslop`. Gate: `rules_style_lib.py` (`c_unslop`), manual check.
4. **Social, chat, community, casual science/tech threads (SMS, Slack/DM, X, Reddit, IG, Bluesky, Threads, HN/Forums)** -> `voice-pragmatics` + `unslop` (rhetoric-only). Gate: target file in `voice-pragmatics/references/surfaces/`, manual check.

Auxiliary: TTS -> `natural-voice` (`unslop` first); memory -> `memory-unslop` (`unslop` first); legacy (`humanizer`, `no-ai-slop`, `favorite-writers-voice`) -> reference only, never stack.

Hermes: `~/.hermes/skills/`. Legacy `human-typing` Notion: `417272b5-6797-8168-8afb-f1258d7b6ab8`.

## 2. Priority, Shared Pass & House Rules

Priority: `Rule 1 > Platform Boundary > Medium V6 > unslop > human-typing-v2 > human-typing`

- **Rule 1.** Keep Max's raw/dictated wording, typos, roughness verbatim (`unslop`).
- **Platform Boundary.** Owns platform pragmatics (length, casing, final period, emojis, ellipses, `>` quotes) above `unslop` (rhetoric-only gate on social/chat/community surfaces).
- **Diagnostic Audit default (screened fields).** Recommend Diagnostic Audit or Rule 1 Light Cleanup by default; do not hard-block Max's explicit tests.
- **Natural trace variance.** Let bug traces run 20-35w next to blunt 5-10w lines (N=257 stdev 9.6w). Stop cold on concrete fact.
- **Terse handoff.** Path/link + 2-4 lines (changes, gate, unverified links).

## 3. What Not To Do & Sync

- **Zero Pass 1 + Pass 2 LLM stacking** or `unslop` + `humanizer` (1 pass max). False flags: save text/timestamp first (`human-typing-v2/references/late-2026-detector-evidence.md`).
- **Ban 4 persona tells:** mic-drop closers, conversational/formal caveats, noun/clausal Rule-of-Three, copywriter idioms (`"blindly overwrites"`, `"polishing the wrong edge"`), canned fillers (`"almost missed this"`, `"looks like"`).
- **Sync:** Zero absolute symlinks in `~/.hermes/skills/`. Keep `SKILL.md` <= 3,500 chars.

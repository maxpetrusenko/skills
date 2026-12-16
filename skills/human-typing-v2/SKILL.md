---
name: human-typing-v2
description: Draft, rewrite, or de-AI prose in Max's voice to avoid Pangram/GPTZero flags (Mercor Studio, replies, notes). Author stage only; use human-typing v1 for keystrokes.
version: 2.1.0
metadata:
  hermes:
    tags: [writing, human-voice, anti-ai-detection, pangram, gptzero, max-voice, mercor-studio, deepseek-v4]
    related_skills: [writing-studio, human-typing, unslop, humanizer, johto-task-flow]
---
<!-- GENERATED FROM NOTION 438272b5-6797-81b8-a9ec-fe513b44d7bb v2.1.0 - edit in Notion only -->

# human-typing-v2 (Author: Max Voice & Anti-Detection)

**Author** only (Mercor Studio, technical notes). Prose bans/Rule 1 in `unslop`; routing/1-pass in `writing-studio`; keystrokes/locks in `human-typing`.

## 1. Seven Evidence-Ranked Voice Habits

Break structural predictability, not casing.

1. **Pre-read notes.** Jot 2-3 raw notes from diffs/traces before reading Model A/B summaries (avoids 17%->61% priming).
2. **Finite verbs + chaining.** Swap `-tion/-ment/-ness/-ity` stacks (2.1x AI) and 3-item lists (1.9x) for finite verbs + `so`/`and`/`but`.
3. **Engineer's chair stance.** Active 1st-person (`"I traced..."`, `"I'd pick..."`), contractions, brief cues (`"almost missed it"`, `"looks like"`), never 3rd-person grader tone.
4. **Asymmetric + bug-grouped.** Spend 60-70% on the main bug; compress minor checks; group by bug; fix literals (`[[1.10]]` -> `[[1,10]]`).
5. **Stop on a fact.** Zero closing caveats (`"a small gap"`).
6. **Clear 150w floor where allowed.** Pangram 4.1 / GPTZero degrade `<150w`; aim ~140-160+ words of real detail (never pad).
7. **Normal casing when drafting.** Raw lowercase is for Max's verbatim input only (Rule 1).

## 2. Studio AutoQC Traps (`references/johto-flagged-bad-examples.md`)

1. **Synthetic-casual mask.** Forced lowercase + `dont`/`cant` + fake typos (71% flagged vs 5% passed, `n=58`).
2. **Zero burstiness.** Flagged averaged 1.1 fragments (<=5w) vs 5.2 passed.
3. **3-beat arc (`v4twl0p5`).** `[setup] -> [2-4 symptoms] -> [ask + guardrail]` in 35-55w trips Pangram solo.
4. **4-field clones (`5yy98c8b`).** GPTZero scores all 4 fields together; `<topic>: weak..., strong...` + `[App] is a self hosted...` sink all 4.
5. **5-slot rubric (`Example B`, 106w).** `Verdict -> Bugs -> Model A -> Model B -> Caveat` failed despite lowercase slips and SD 9.3w. Never use as anchor.

## 3. Author Workflow and Tooling

- **Route.** Raw Max prose -> **Light Cleanup** (Rule 1). Raw bullets -> **Pass 1 (Draft)** -> **Pass 2 (Strip)**. Prompts, 4 anchors, DeepSeek call: `references/author-prompts.md`.
- **DeepSeek V4.** `deepseek-v4-pro` / `deepseek-flash` via Doppler (`DEEPSEEK_API_KEY`), `"thinking": {"type": "disabled"}`, `temp 0.85-0.95`, `freq_penalty 0.25-0.45`, `pres_penalty 0.20-0.35` (never `0.8`). Local: DRY `0.8` + Min-P `0.05-0.10`.
- **Work Trials & disputes.** Avoid STT on Work Trials; no Grammarly/LLM polish. On false flags, save text/timestamp/screenshot first (`references/late-2026-detector-evidence.md`).

## 4. Pre-Handoff Gate

Check `unslop` bans, no backticks/asterisks in plain-text fields, varied 4-field structure, `>=150w` where allowed. Run `johto_steps_values_guard.py <run-id>` or `cp-ai-check`, show Max, hand approved text to `human-typing`.

Refs: `references/author-prompts.md`, `max-voice-samples.md`, `johto-flagged-bad-examples.md`, `late-2026-detector-evidence.md`.

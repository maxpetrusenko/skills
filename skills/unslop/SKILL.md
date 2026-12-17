---
name: unslop
description: Cut AI tells, apply Max's anti-detection prose rules, and route Medium to V6. Must always apply.
version: 2.3.0
author: cursor/plugins (upstream), Max Petrusenko
license: MIT
metadata:
  hermes:
    tags: [writing, anti-slop, voice, medium, text-generation]
    related_skills: [writing-studio, human-typing-v2, human-typing, anti-slop-prose-check, memory-unslop, natural-voice]
    upstream: https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md
---
<!-- GENERATED FROM NOTION 439272b5-6797-8167-ab46-f35a580aea12 v2.3.0 - edit in Notion only -->

# unslop

Universal prose gate. Routing/priority: `writing-studio`.

## Medium V6 Branch

Medium: `~/Desktop/Projects/medium-automation/FRAMEWORK.md` (V6), `references/medium-permanent-bans.md`, `scripts/verify-medium-v6.py` (`--html`). Run `unslop` before `anti-slop-prose-check`; both pass.

## Core Prose Rules (Late-2026)

1. **Rule 1 (Max wins).** Keep Max's wording, typos, roughness verbatim. Fix only broken IDs, wrong facts, explicit asks.
2. **Diagnostic Audit default (Mercor/Johto).** Max drafts from raw diff notes before model summaries + Diagnostic Audit (flag tells, no rewrite) or Rule 1 Light Cleanup. Single-pass draft only if asked. Single-word spellcheck only. Zero LLM stacking or `unslop` + `humanizer`. `temp >= 1.0`; no STT on Mercor Work Trials.
3. **No synthetic-casual mask.** No forced lowercase, dropped apostrophes (`dont`/`cant`), or fake typos over smooth syntax. Normal casing + contractions unless keeping Max raw.
4. **Natural trace variance.** Let bug traces run 20-35w next to blunt 5-10w lines (no choppy 7-15w uniformity). Active 1st-person, contractions, finite verbs (cut `-tion/-ment/-ness/-ity`), asymmetric detail. Allow colloquial engineering passives (`getting dropped`, `getting swallowed`, `getting wedged`, `not getting logged`) and downtoners (`kinda`, `barely`, `pretty much`).
5. **Ban casual-reviewer tells.** Cut mic-drop closers (`"false confidence I'd reject"`, `"fixes X instead of polishing Y"`), caveats (`"...sure, but..."`, `"a small gap"`), noun/clausal Rule-of-Three, copywriter idioms (`"blindly overwrites"`, `"polishing the wrong edge"`). No canned fillers (`"almost missed this"`, `"looks like"`), 3/5-slot arcs, stock verdicts, mirrored A/B blocks. Stop cold on concrete fact.
6. **Concrete facts.** Name files, symbols, commands, numbers. Cut weak adverbs and filler (`"in order to"`).
7. **Parataxis & literal verbs.** Cut chronological `"I'll"` chains and transition glue (`"Once I find X, Then I'll..."`). Let adjacent facts carry implicit cause/contrast. Use literal mechanism verbs over literary metaphors (`pattern-catalog.md`).

## High-Impact Bans & Refs

- **Punctuation.** Zero em/en dashes, straight quotes (`"` `'`), no mid-sentence colons, no bold-colon headers, sentence-case headings, no emojis. Spaced ` - ` only for Max's pause cadence.
- **Buzzwords/patterns.** `delve`, `crucial`, `leverage`, `robust`, `comprehensive`, `foster`, `landscape`, `tapestry`, `testament`, `underscore`, `pivotal`, `showcase`, `additionally`, `furthermore`, `moreover`, `ultimately`, `notably`, `utilize`, `facilitate`, `substrate`, `wedge`, `vector`, `harness`, `bedrock`, `flywheel`, `north star`, `"It's not just X, it's Y"`, `-ing` tails, synonym cycling, academic hedges, chatbot filler.
- **Refs:** `references/pattern-catalog.md`, `references/medium-permanent-bans.md`. Report: link + 2-4 lines.

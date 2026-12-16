---
name: unslop
description: Cut AI tells, apply Max's anti-detection prose rules, and route Medium to V6. Must always apply.
version: 2.1.0
author: cursor/plugins (upstream), Max Petrusenko
license: MIT
metadata:
  hermes:
    tags: [writing, anti-slop, voice, medium, text-generation]
    related_skills: [writing-studio, human-typing-v2, human-typing, anti-slop-prose-check, memory-unslop, natural-voice]
    upstream: https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md
---
<!-- GENERATED FROM NOTION 438272b5-6797-81ed-b2a1-dbc03206031b v2.1.0 - edit in Notion only -->

# unslop

Universal prose gate for all agents. Routing and priority live in `writing-studio`.

## Medium V6 Branch

For Medium drafts, edits, or reviews, switch to `~/Desktop/Projects/medium-automation/FRAMEWORK.md` (V6), follow `references/medium-permanent-bans.md`, and run `~/Desktop/Projects/medium-automation/scripts/verify-medium-v6.py` (`--html` if HTML exists). Run `unslop` before `anti-slop-prose-check`; both must pass.

## Core Prose Rules (Late-2026 Anti-Detection)

1. **Rule 1 (Max's text wins).** Keep Max's wording, typos, and roughness verbatim. Fix only broken IDs, wrong facts, or explicit asks.
2. **No patchwriting or AI polish.** Never tweak LLM prose (20% AI pollutes Pangram 512-token windows; EditLens flags Grammarly/LLM edits 64-80%). Single-word spellcheck only; keep Max raw or draft fresh from raw bullets.
3. **No synthetic-casual mask.** Never force all-lowercase, dropped apostrophes (`dont`/`cant`), or fake typos over smooth syntax. Use normal casing and real contractions unless keeping Max raw.
4. **Active voice, finite verbs, burstiness.** Lead with the failing input/defect (or 1st-person verdict tied to the bug). Use active 1st-person, contractions, finite verbs (cut `-tion/-ment/-ness/-ity` nominalizations), uneven detail, and mixed lengths (2-6w fragments + 15-25w lines; `And`/`But`/`So` ok).
5. **No rubric templates or closing caveats.** Cut 3/5-slot rubric arcs, stock verdicts (`"I prefer Model X."` / `"Model X wins."`), Rule-of-Three, mirrored A/B blocks, rubric echoes, and closing caveats (`"a small gap"`). Stop on a concrete fact.
6. **Concrete facts over feelings.** Name files, symbols, commands, and numbers. Cut weak adverbs, filler (`"in order to"`, `"it is important to note"`), and generic lines.

## High-Impact Bans

- **Punctuation.** Zero em/en dashes, straight quotes (`"` `'`), no mid-sentence colons, no bold-colon headers, sentence-case headings, no decorative emojis. Spaced ` - ` only for Max's pause cadence.
- **Buzzwords and jargon.** `delve`, `crucial`, `leverage`, `robust`, `comprehensive`, `foster`, `landscape`, `tapestry`, `testament`, `underscore`, `pivotal`, `showcase`, `additionally`, `furthermore`, `moreover`, `ultimately`, `notably`, `utilize`, `facilitate`, `substrate`, `wedge`, `vector`, `harness`, `bedrock`, `flywheel`, `north star`.
- **Patterns.** `"It's not just X, it's Y"`, Rule-of-Three, `-ing` tails, nominalizations, synonym cycling (keep technical nouns consistent; vary verbs via concrete inputs), academic hedges (keep cues like `"looks like"`), chatbot filler, neat wrap-ups.

## References and Reporting

- Full 32-pattern catalog: `references/pattern-catalog.md`
- Medium V6 permanent bans: `references/medium-permanent-bans.md`
- **Terse reporting.** Link/path + 2-4 lines (what changed, gate result, unverified links).

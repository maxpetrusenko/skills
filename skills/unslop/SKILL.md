---
name: unslop
description: Cut AI writing tells, apply 2026 anti-detection structural rules, and route long-form essay drafts to strict editorial ban rules. Apply before shipping prose.
version: 2.0.0
author: cursor/plugins (upstream)
license: MIT
metadata:
  hermes:
    tags: [writing, anti-slop, voice, longform, anti-ai-detection, text-generation]
    related_skills: [writing-studio, human-typing-v2, human-typing, anti-slop-prose-check, memory-unslop, natural-voice]
    upstream: https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md
---

> Part of the writing family. Routing, shared house rules, and voice benchmarks live in `writing-studio`; use it first when unsure.

## Long-form essay branch

For long-form essay drafts, follow your editorial framework and `references/longform-permanent-bans.md`. A strict long-form framework overrides general rules below where specified (rhetoric caps, H3 subtitles, literal code blocks, no tables).

## Core rules and anti-detection (2026 classifiers)

1. **Rule 1 (author raw text wins).** Keep author wording, typos, and roughness verbatim. Fix only broken technical IDs, wrong facts, or explicit edit asks.
2. **No patchwriting or pollution.** Never tweak AI text to pass detectors (even ~20% AI phrasing pollutes Pangram's 512-token windows). Keep raw human text or draft fresh from raw bullets.
3. **No synthetic-casual mask.** Never force all-lowercase, dropped apostrophes (`dont`/`cant`), or planted typos over smooth LLM syntax (flagged 71% vs 5% passed, `n=58`). Use normal casing and real contractions unless keeping raw input.
4. **Real burstiness and uneven structure.** Lead with defect, verdict, or number (zero warm-up). Mix 2-6w fragments with 15-25w lines, break uniform 3-sentence runs, allow `And`/`But`/`So` openers.
5. **No symmetry templates or tidy closers.** Cut 3/5-beat rubric arcs, Rule-of-Three, repeated skeletons (`<topic>: weak..., strong...`), trailing apposition (`", a small gap"`), and neat wrap-ups. Stop on a concrete fact.
6. **Tooling and platform realities.** Lower temperature (`0.8` vs `1.0`) is more predictable and cannot fool neural detectors. On strict human-only evaluation forms, speech-to-text and grammar rewriters can trigger un-disputable AI flags; agents never paste or type into them.
7. **One prose pass max.** Never stack `unslop` and `humanizer` in series.

## Core Process

1. Keep the author's raw text if given, else draft fresh from raw bullet facts.
2. Cut AI tells, symmetry templates, and neat summary wrap-ups.
3. Mix 2-6w fragments, real contractions, and exact paths or numbers.
4. Audit structural tells and stop on a concrete fact.

## Adding Soul

- Take clear opinions instead of neutral pros-and-cons lists.
- Mix 2-6w fragments with 15-25w sentences; use "I" when natural.
- Show real trade-offs plainly and let some roughness remain.
- Name exact files, counts, commands, and observable failures.

## High-Impact Ban Summary

- **Punctuation.** Zero em/en dashes, straight quotes only, no mid-sentence colons, no bold-colon header lists.
- **Buzzwords.** `delve`, `crucial`, `leverage`, `robust`, `comprehensive`, `foster`, `landscape`, `tapestry`, `testament`, `underscore`, `pivotal`, `showcase`, `additionally`, `furthermore`, `moreover`, `ultimately`, `notably`.
- **Patterns.** `It's not just X, it's Y`, Rule-of-Three, `-ing` tails, synonym cycling, chatbot filler, neat wrap-ups.

## Full 31-pattern catalog

### Content

1. **Puffery.** "pivotal moment", "testament to", "evolving landscape", "setting the stage for", "indelible mark", "deeply rooted". Cut puffery and state what happened.
2. **Name-dropping.** Listing outlets without context. Pick one and say what was reported.
3. **Superficial -ing phrases.** "highlighting...", "ensuring...", "reflecting...", "showcasing...", "fostering...". Delete or replace with concrete sources.
4. **Promotional language.** "nestled", "vibrant", "breathtaking", "groundbreaking", "renowned", "stunning", "must-visit". Use plain neutral descriptions.
5. **Vague attributions.** "Experts believe", "Industry reports suggest", "Some critics argue". Name the source or cut the claim.
6. **Formulaic challenges.** "Despite challenges... continues to thrive." Replace with specific facts.

### Language

7. **AI vocabulary.** Additionally, crucial, delve, enduring, enhance, fostering, garner, interplay, intricate, landscape (abstract), pivotal, showcase, tapestry (abstract), testament, underscore, vibrant. Swap for plain words.
8. **Fancy ways to say "is".** "serves as", "stands as", "boasts", "features". Write "is" or "has".
9. **"Not just X, but Y."** State the point directly instead.
10. **Rule of three.** Forcing ideas into groups of three. Use the actual count.
11. **Synonym cycling.** Rotating protagonist, main character, central figure, and hero in one paragraph. Pick one term and repeat it.
12. **False ranges.** "from X to Y" where X and Y do not sit on a real scale. List the topics directly.

### Style

13. **Em dash overuse.** Zero em dashes and zero en dashes. Use periods or commas only (avoid parentheses and hyphen-as-dash substitutes; spaced ASCII ` - ` is allowed only for informal pause cadence). End the sentence or use a comma instead.
14. **Colon overuse.** Colons belong before a block list or example, not as mid-sentence connectors. Rewrite `"If you come from traditional schedulers: instead of callbacks, declare rules"` so the sentence stands cleanly on its own.
15. **Boldface overuse.** Do not bold every proper noun or acronym. Keep bolding minimal.
16. **Inline-header lists.** Cut bold labels with colons that restate the sentence (`**Performance:** Performance improved...`). Convert those to prose. A bold lead-in ending in a period that introduces new detail (`**Schema layout.** Tables live in one file.`) is fine.
17. **Title case headings.** Use sentence case.
18. **Decorative emojis.** Strip emojis from headings and bullets.
19. **Curly quotes.** Replace curly quotes with straight quotes (`"` and `'`).

### Communication artifacts

20. **Chatbot phrases.** Remove "I hope this helps!", "Let me know if...", "Of course!", "Certainly!", and "Found the smoking gun!".
21. **Cutoff disclaimers.** Remove "While specific details are limited..." and either find sources or drop the claim.
22. **Sycophantic tone.** Cut "Great question! You're absolutely right!" and answer directly.

### Filler

23. **Filler phrases.** "In order to" becomes "To". "Due to the fact that" becomes "Because". Delete "It is important to note that".
24. **Excessive hedging.** "could potentially possibly be argued that it might" becomes "may".
25. **Generic conclusions.** Cut "The future looks bright." End on concrete plans or observed facts.

### Jargon

26. **Abstract metaphor nouns.** Substrate, wedge, vector, locus, vantage, nexus, primitive (as noun), harness (as metaphor), surface (as in "API surface"), bedrock, scaffolding (as metaphor), modality, paradigm, gold-plating, ratchet (as metaphor), evacuate (for moving code), endgame, north star, flywheel. Pick the concrete word instead: "base", "add", "method", "more than needed", "move out", or "final phase".

### Plain speech

27. **Say what it does, not how it feels.** Replace feel-good phrasing with the mechanism or number (for instance, "`.toSQL()` returns the exact query string" or "a renamed column fails the build"). Cut any sentence that could sit unchanged in another project's docs.
28. **Shorten or split dense sentences.** If a reader must backtrack, split the sentence or drop clauses. One idea per sentence.
29. **Active voice.** Prefer active actors ("the compiler validates queries" over "queries are validated"). Use passive voice only when the actor is unknown or irrelevant.
30. **Cut adverbs, or use a stronger verb.** Replace "significantly improves" with the measured delta.
31. **Prefer the plain word.** "utilize" and "leverage" become "use", "facilitate" becomes "help", "numerous" becomes "many", and "in the event that" becomes "if".

## Terse Reporting Rule

- Apply across all prose tasks (essays, posts, replies, docs, copy).
- On long-form prose, run `unslop` before automated structural metric checks so `unslop` sets voice and the metric script verifies counts.
- **Report tersely.** Deliver the finished link or file path plus a 2-4 line status covering what changed, gate results, and any unverified links. Skip narrating internal reasoning or re-summarizing known context.

## Attribution

- Upstream concept: `https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md`
- Gate pattern reference: `https://github.com/petergyang/no-ai-slop`

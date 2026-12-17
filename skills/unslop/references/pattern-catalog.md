# Full 35-Pattern Anti-Slop Catalog

Companion reference to `unslop/SKILL.md`. Load when running a deep manual prose audit.

## Content

1. **Puffery.** "pivotal moment", "testament to", "evolving landscape", "setting the stage for", "indelible mark", "deeply rooted". Cut puffery, state what happened.
2. **Name-dropping.** Listing media outlets without context. Pick one, say what was said.
3. **Superficial -ing phrases.** "highlighting...", "ensuring...", "reflecting...", "showcasing...", "fostering...". Delete or state the concrete mechanism plainly.
4. **Promotional language and copywriter idioms.** "nestled", "vibrant", "breathtaking", "groundbreaking", "renowned", "stunning", "must-visit", plus punchy reviewer idioms (`"blindly overwrites"`, `"polishing the wrong edge"`). Use neutral, literal descriptions (and avoid noun or clausal Rule-of-Three; see #10, Language #4).
5. **Vague attributions.** "Experts believe", "Industry reports suggest", "Some critics argue". Name the source or delete.
6. **Formulaic challenges.** "Despite challenges... continues to thrive." Replace with specific facts.

## Language

7. **AI vocabulary.** Additionally, crucial, delve, enduring, enhance, fostering, garner, interplay, intricate, landscape (abstract), pivotal, showcase, tapestry (abstract), testament, underscore, vibrant. Replace with plain words.
8. **Fancy ways to say "is".** "serves as", "stands as", "boasts", "features". Just say "is" or "has".
9. **"Not just X, but Y."** Also catches disguised takeaway contrast pivots (`"fixes the actual bug instead of polishing the wrong edge"`). State the point directly instead.
10. **Rule of three (noun or clausal).** Forcing ideas into groups of three, whether noun phrases (`"unsorted input, nested intervals, and non mutation"`) or three parallel clauses in a row. Use the natural number.
11. **Synonym cycling.** Protagonist, main character, central figure, hero all in one paragraph. Pick one technical noun and repeat it consistently (never thesaurus-swap `interval` -> `range` -> `span`), but avoid monotonous boilerplate verb/frame repetition (`Model A fixed... Model B fixed...`) by naming concrete inputs, symbols, and finite verbs (Park et al., EMNLP 2026: lower TTR raises AI scores across all 13 open detector families).
12. **False ranges.** "from X to Y" where X and Y aren't on a meaningful scale. List topics directly.

## Style

13. **Em dash overuse.** Zero em dashes and zero en dashes. Use periods or commas (no hyphen-as-dash substitutes; spaced ASCII ` - ` is allowed only for Max's informal pause cadence). Brief inline parentheses for real clarifications, asides, or fallbacks are allowed (matching `max-voice-profile.md`, no fake inner spacing), but do not use `(parenthetical clauses)` as an em-dash substitute on every sentence. If a thought needs separation, end the sentence or use a comma.
14. **Colon overuse.** Colons are fine before a block list or example, not as mid-sentence connectors. Rewrite a colon connector like `"If you're coming from traditional automation: instead of registering event handlers, you describe conditions"` so the point stands on its own without comparison framing, such as `"Describing when the scheduler should fire works best as plain English."` Same meaning, no crutch punctuation.
15. **Boldface overuse.** Don't bold every proper noun or acronym. Keep bolding minimal and avoid boldface bloat.
16. **Inline-header lists.** The tell is a bold label with a colon that restates the line, such as `**Performance:** Performance improved...`. Convert those to prose. A bold lead-in ending in a period that names the item and introduces genuinely new detail (`**Schema in TypeScript.** Tables live in one file.`) is fine, not a tell.
17. **Title case headings.** Use sentence case.
18. **Decorative emojis.** Remove from headings and bullets.
19. **Curly quotes.** Replace with straight quotes (`"` and `'`).

## Communication artifacts

20. **Chatbot phrases.** "I hope this helps!", "Let me know if...", "Of course!", "Certainly!", "Found the smoking gun!" Remove.
21. **Cutoff disclaimers.** "While specific details are limited..." Find sources or remove.
22. **Sycophantic tone.** "Great question! You're absolutely right!" Respond directly.

## Filler

23. **Filler phrases.** "In order to" becomes "To". "Due to the fact that" becomes "Because". "It is important to note that" gets deleted.
24. **Excessive hedging and canned spoken fillers.** "could potentially possibly be argued that it might" becomes "may". Cut multi-word academic/weasel hedges (`"could potentially be argued"`, `"it is worth noting"`). Never inject canned spoken fillers (`"almost missed this"`, `"looks like"`) via prompts; keep organic stance cues only when Max himself wrote them.
25. **Generic conclusions, caveats, and mic-drop closers.** Cut "The future looks bright.", tidy closing verdicts (`"I'd pick Model B here."`), formal caveats (`"a small gap"`), conversational caveats (`"...sure, but that's not where the real failure was"`), and aphoristic mic-drop closers (`"That's the kind of false confidence I'd reject in review."`). Stop cold on the last concrete technical fact.

## Jargon

26. **Abstract metaphor nouns.** Substrate, wedge, vector, locus, vantage, nexus, primitive (as noun), harness (as metaphor), surface (as in "API surface"), bedrock, scaffolding (as metaphor), modality, paradigm, gold-plating, ratchet (as metaphor), evacuate (for moving code), endgame, north star, flywheel. These read as technical but usually have a plainer concrete word. "Substrate" becomes "base". "Wedge in" becomes "add". "Vector" becomes "way" or "method". "Gold-plating" becomes "more than the job needs". "Ratchet" becomes the mechanism's real name or "a limit that only tightens". "Evacuate" becomes "move out". "Endgame" becomes "the last phase". Pick the concrete word.

## Plain speech

27. **Say what it does, not how it feels.** "the database stays close at hand", "SQL you can read", "types that follow your schema" name a feeling. Name the mechanism or a number instead, such as "`.toSQL()` returns the exact string sent to the database" or "a column rename fails the build". Ask what the sentence tells the reader to do or know, then write that. If you can't restate it as a concrete instruction, fact, or number, cut it. If the sentence could appear unchanged in another project's docs, it says nothing about this one, so cut it.
28. **Shorten or split dense sentences.** If the reader has to backtrack to parse a sentence, break it in two or drop clauses. One idea per sentence.
29. **Active voice.** Prefer it. Catch "is/are/was/were + past participle" and name the actor, turning "queries are validated" into "the compiler validates queries" and "the file is parsed by the loader" into "the loader parses the file". Passive is fine when the actor is unknown or genuinely doesn't matter, and natural colloquial engineering passives (`getting dropped`, `getting swallowed`, `not getting logged`, `gets overwritten`) are explicitly allowed.
30. **Cut adverbs, or use a stronger verb.** "runs quickly" becomes "is fast" or the number. "significantly improves" becomes the measured delta. An adverb propping up a weak verb means the verb is wrong.
31. **Prefer the plain word.** "utilize" becomes "use", "leverage" becomes "use", "facilitate" becomes "help", "numerous" becomes "many", "in the event that" becomes "if". The fancier synonym is rarely clearer.
32. **Nominalizations & dense attributive noun packaging.** Instruction-tuned LLMs overuse `-tion/-ment/-ness/-ity` nominalizations (2.1x human rate) and attributive adjective chains (1.5x, Reinhart et al. *PNAS* 2025). Turn abstract noun stacks (`subdomain validation, case normalization, and non mutation`) back into plain finite verbs showing what the code actually does (`rejects subdomain emails, doesn't lowercase, and mutates the list`).

## Discourse

33. **Prompt or ticket echoing.** Restating the user's prompt, ticket title, or setup back before answering (`"You asked to investigate why..."`, `"In this ticket, we need to..."`). Start directly on the finding, cause, or action.
34. **Chronological step-marching.** Walking through actions as a mechanical `"First I'll... Then I'll... Once I find X, I'll... Finally I'll..."` chain. State the concrete check, result, or plan without narration glue.
35. **Over-signaled cohesion.** Stuffing explicit logical connectors (`"As a result,"`, `"Consequently,"`, `"Therefore,"`, `"In addition,"`, `"Meanwhile,"`, `"Once that completes,"`) between every sentence. Use parataxis and let adjacent facts carry implicit cause and contrast.

## AI literary verb -> literal engineering verb

Replace smooth literary metaphors with what the code or runtime actually does. Colloquial engineering passives (`getting dropped`, `getting wedged`, `not getting logged`) are explicitly allowed here and do not violate Rule #29.

| AI literary verb | Literal engineering verb |
|---|---|
| `disappearing silently` | `getting dropped` / `getting swallowed` |
| `gracefully handles` | `catches and returns 400` / `falls back to X` |
| `properly surfaces` / `reports` | `writes a log row` / `returns 500` |
| `silently fails to propagate` | `drops the error` / `returns 200 on failure` |
| `ensures data integrity` | `blocks duplicate writes` / `enforces the key` |
| `cleanly resolves` | `fixes` / `clears` / `exits 0` |

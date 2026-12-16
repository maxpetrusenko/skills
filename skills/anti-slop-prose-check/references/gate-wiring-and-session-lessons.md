# Gate wiring, load-path, and session lessons (Max 2026-08-24)

## Where the gate actually lives (layers)

- **Writer self-check (this skill):** `~/.hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py` — stdlib Python replica.
- **Generation-time authoritative gate:** `medium-automation/api/src/lib/no-ai-slop.js` (imported by the article-generator + rating jobs; its `NO_AI_SLOP_EDITING_INSTRUCTIONS` string is the editing contract the generator feeds the drafting model).
- **Voice pass (run first):** `unslop` skill — edits the voice.
- **Gate controller:** resolves the load-path so "the installed `no-ai-slop` skill" actually works. It is a symlink-based skill at `~/.hermes/skills/no-ai-slop` → `~/Desktop/Projects/oss/no-ai-slop` (also `~/.agents/skills/no-ai-slop`, registry `~/Desktop/Projects/skills/skills/no-ai-slop`, and the mini copy). It is NOT registered under a category, so `skill_manage` will refuse to write to it — treat it as the reference target, not an editing target.

## The load-path break and fix (why a future session must check)

Historically EVERY skill in the chain (`source-of-truth-article-writer`, `source-of-truth-editorial-orchestrator`, `source-of-truth-adversarial-reviewer`, the `medium-article-from-source` router, and the canonical registry `medium-writing` controller) said "load the installed `no-ai-slop` skill", but that resolved to a DEAD path `~/.codex/skills/no-ai-slop/SKILL.md` (a broken symlink). Result: the gate silently did nothing and articles shipped full of "the interview" framing.

Fix that was applied:
1. Created the real `no-ai-slop` gate-controller skill pointing at `unslop` + `anti-slop-prose-check`.
2. Repointed the registry `medium-writing` controller's "No-AI-Slop Gate" section away from the dead path.
3. Added an "installed gate" pointer in `source-of-truth-article-writer`.
4. Pushed the updated skills to mini.

**Verification:** `skill_view(name='no-ai-slop')` must resolve to ONE skill. If it errors "Ambiguous skill name", two copies exist (a category-nested physical file plus a symlink). Delete the duplicate physical file; keep the symlinked OSS copy so the name collapses to one. Two same-name skills break loading.

## Durable rule set (any violation = FAIL)

- **NO source-artifact framing words as narrative voice:** this interview, the interview, in this interview, in the interview, this transcript, the transcript, in the video, the video, this video, this conversation, the conversation, the source, this source, the podcast, this episode, the episode, the host, the presenter, the creator, the channel, the interviewee, the film, the documentary, Sam Corcos, Chris Williamson, Modern Wisdom. Article is Max's own analysis; source appears only as a neutral inline hyperlink on the claim it supports.
- **Inline sources only** — no bottom `## Sources` block. Keep read-next + `## About the author`.
- **No meta-lines** ("the line worth keeping", "name it the X test").
- **Antithesis is a density cap** (≤6-8, only structural keepers).
- **No word-intensity stacking** (do not stack 3+ tagline lines in one section).
- **0 em dashes in body prose.**
- **Story-mine the full transcript before drafting** — selection rule: "the person closest to the evidence is separated from the authority to act on it." Prefer the concrete scene over abstract explanation; under-used source = a GAP, not optional.

## Attribution & precision lessons

- Keep a vivid firsthand figure/scene, tag it with a light phrase that is NOT a banned source word ("the same account describes...", "one account of the program puts it at..."). Never present a firsthand figure as an independently audited fact.
- Keep distinct source claims distinct (e.g. "~60 noncommunicating systems" vs "~108 competing sources of truth" are separate claims).
- Prefer the concrete mechanism over an extrapolated macro total; heavily compress or drop big unaudited dollar estimates ($30-80B) when you have flesh-and-blood micro-examples.
- Don't over-ornament a strong line ("A project missing an artifact is theater." not "...is a report of theater.").

## Verify links, never fabricate

When an article cites sources, web-search and use real URLs. If a URL can't be verified, flag it to the user ("needs the real link") rather than inventing one. Placeholder/guessed URLs (arXiv id, YouTube id, Medium slug) are a defect in a byline article.

## Reporting to Max

Report tersely. Max corrected over-explaining (2026-08-24): "use less words of explanations, but this lines should be applied." Apply the rules/edits and give the result (file path + gate numbers), do not pad the explanation. Short terminal replies are his standing style.

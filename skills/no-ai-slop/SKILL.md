---
name: no-ai-slop
description: Max's anti-slop edit + gate controller for article prose. Always run unslop (voice edit) then the anti-slop-prose-check gate before returning any article. Replaces the historical dead reference to ~/.codex/skills/no-ai-slop.
version: 1.0.0
author: Hermes curator (Max Petrusenko)
license: MIT
metadata:
  hermes:
    tags: [writing, anti-slop, medium, gate, source-of-truth]
    related_skills: [unslop, anti-slop-prose-check, source-of-truth-article-writer, favorite-writers-voice]
---

## Medium article branch (approved V6, 2026-09-06)

For Medium article drafting, editing, titles, subtitles, or review, read `~/Desktop/Projects/medium-automation/FRAMEWORK.md` in full and execute its editorial and semantic-review contract. Resolve `~` to the current host's home directory. Record the framework hash.

This branch completely replaces the general instructions below for Medium work. Use V6's zero-exception rhetorical rules, preserve attribution, and require H3 subtitles, literal code blocks, and no tables. Do not apply the older density allowances, forced story themes, default writer imitation, word floors, source-framing bans, or score-chasing procedures below. No post-review voice pass may reintroduce a prohibited pattern. Run `~/Desktop/Projects/medium-automation/scripts/verify-medium-v6.py ARTICLE.md --html PREVIEW.html` when an HTML export exists; otherwise run the Markdown check. Perform V6's semantic prose review separately. The checker cannot certify prose quality or Medium paste.

After this Medium branch, return its findings. The remaining instructions apply only to other writing tasks.



# No-AI-Slop (Max's gate controller)

This is the real, installed gate that "the installed `no-ai-slop` skill" references must resolve to. Run it on EVERY article draft and revision before the prose is returned. It is two passes, not one:

1. **`unslop`** (voice edit) — load the `unslop` skill and rewrite the prose to clear its patterns (puffery, AI vocab, em dashes, colons, dense sentences, filler, metaphor nouns, and Max's permanent bans). This edits the VOICE.
2. **`anti-slop-prose-check`** (gate) — then run the gate script and satisfy every hard rule. This COUNTs and FAILS.

The authoritative generation-time gate for the medium-automation pipeline is the repo module `api/src/lib/no-ai-slop.js` (and its `NO_AI_SLOP_EDITING_INSTRUCTIONS` string). The Hermes `anti-slop-prose-check/scripts/anti_slop_check.py` replicates it in stdlib Python for the writer self-check. Both must agree.

## Max's permanent hard rules (2026-08-24) — any violation = FAIL

1. **NO source-artifact framing words as narrative voice.** Never write: this interview, the interview, in this interview, in the interview, this transcript, the transcript, in the video, the video, this video, the conversation, this conversation, the source, this source, the podcast, this episode, the episode, the host, the presenter, the creator, the channel, the interviewee, the film, the documentary, Sam Corcos, Chris Williamson, Modern Wisdom. The article is Max's own analysis and must stand on its own. The source appears ONLY as a neutral inline hyperlink on the claim it supports. Never "the interview says", "in the video", "the host explains".
2. **NO bottom `## Sources` block.** Sources are inline hyperlinks at each claim. Keep the read-next line and `## About the author` bio.
3. **NO meta-commentary about the article, its headline, or the story being told.** No "the line worth keeping", "name it the X test", "the heading already names", and no phrases that comment on the story instead of being it: "The clickable version is obvious:", "The phrase arrives already overconfident,", "The headline is faster than the explanation", "here's the surprising part", "the point of this piece". Open on a concrete scene or the blunt fact, not on a remark about the headline. Manson/Denning voice: story first, never commentary about the story.
4. **Antithesis is a density cap.** Keep at most 6-8 reversal beats, and only the structural ones that carry the argument. Trim decorative ones.
5. **NO word-intensification stacking.** Do not stack 3+ tagline-style quotable lines in one section.
6. **0 em dashes in body prose.** (The pipeline contract; upstream lib allows 2 but Max's is stricter.)
7. **Story mining.** Before drafting, read the FULL source transcript and extract the top concrete scenes. Score each by the selection rule: *"the person closest to the evidence is repeatedly separated from the authority to act on it."* Prefer the concrete scene over abstract explanation. If the source has far more vivid material than the draft uses, that is a GAP, not optional. Max is OK with a longer article when the scenes are genuinely interesting — swap weak abstraction for strong scenes, do not cut to a word cap. (See also `source-of-truth-article-writer` "Story mining (Max 2026-08-24)".)

## Attribution + precision lessons (infer into every draft)

- Keep the vivid firsthand number/scene, but attach a LIGHT attribution phrase that does NOT use a banned source word: "the same account describes...", "one account of the program puts it at...", "per those close to the reform...". Never present a firsthand figure as an independently audited fact.
- Keep distinct source claims distinct. Do not conflate e.g. "~60 noncommunicating systems" with "~108 competing sources of truth" — they are separate claims; preserve each.
- Prefer observable mechanisms over extrapolated macro totals. When you have concrete micro-examples, heavily compress or drop big speculative dollar estimates (e.g. $30-80B) that are not independently audited; they weaken the piece.
- Do not over-ornament a strong line. If a plain version lands ("A project missing an artifact is theater."), use it; the ornamented version ("is a report of theater") is weaker.

## Source / find on GitHub

- Upstream no-AI-slop: `https://github.com/petergyang/no-ai-slop`
- Repo authoritative module: `medium-automation/api/src/lib/no-ai-slop.js`
- Hermes install path: `~/.hermes/skills/no-ai-slop/SKILL.md` (symlink → `~/Desktop/Projects/oss/no-ai-slop`; also `~/.agents/skills/no-ai-slop` and the registry `~/Desktop/Projects/skills/skills/no-ai-slop`). Replaces the historical dead `~/.codex/skills/no-ai-slop/SKILL.md` path.
- Companion skills: `unslop` (`https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md`) and `anti-slop-prose-check` (`~/.hermes/skills/content-publishing/anti-slop-prose-check/SKILL.md`).

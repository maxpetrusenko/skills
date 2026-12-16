---
name: favorite-writers-voice
description: Use when applying Max's favorite writers' voice.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [voice, style, writing, medium, manson, denning]
    related_skills: [medium-writing, no-ai-slop, source-of-truth-article-writer]
---

## Medium article branch (approved V6, 2026-09-06)

For Medium article drafting, editing, titles, subtitles, or review, read `~/Desktop/Projects/medium-automation/FRAMEWORK.md` in full and execute its editorial and semantic-review contract. Resolve `~` to the current host's home directory. Record the framework hash.

This branch completely replaces the general instructions below for Medium work. Use V6's zero-exception rhetorical rules, preserve attribution, and require H3 subtitles, literal code blocks, and no tables. Do not apply the older density allowances, forced story themes, default writer imitation, word floors, source-framing bans, or score-chasing procedures below. No post-review voice pass may reintroduce a prohibited pattern. Run `~/Desktop/Projects/medium-automation/scripts/verify-medium-v6.py ARTICLE.md --html PREVIEW.html` when an HTML export exists; otherwise run the Markdown check. Perform V6's semantic prose review separately. The checker cannot certify prose quality or Medium paste.

After this Medium branch, return its findings. The remaining instructions apply only to other writing tasks.



# Favorite Writers Voice

Max's favorite writers, and what their voices actually DO. This layer sits ON TOP of the medium-writing anti-slop gates — it does not replace them. Apply the relevant writer's DNA when drafting or reviewing. Default blend when Max doesn't specify: Manson + Denning (blunt truth + story-led energy).

## Voice DNA

### Mark Manson (default)
- Blunt confrontation: state the uncomfortable truth plainly, then defend it.
- Personal responsibility: the reader is the one who has to change; no victim framing.
- "What if you're wrong about this?" — attack the reader's comfortable assumption directly.
- Humor as relief valve: self-deprecation, dry jokes, never forced.
- Short punchy lines mixed with long unpacking sentences — rhythm variety by thought, not formula.
- Profanity allowed when it lands; never for shock value alone.
- Values: honesty over comfort; selective f*cks (choose what matters).

### Tim Denning (default)
- Personal story opening: start from a real moment, failure, or observation.
- Vulnerability: admit what you got wrong; readers trust the scar.
- Punchy short lines that land like staccato — but earned, not staccato-by-quota.
- "This changed my life" energy: the stakes are personal growth and money/time freedom.
- Lessons drawn from lived experience, then generalized with proof.
- Write like you're talking to one smart friend, not a class.

### Darius Foroux
- Stoic practicality: systems, routines, decision frameworks.
- Calm authority: no hype, no fear; quiet competence.
- "Own your day" framing: control what you can, ignore what you can't.
- Short clear sections; every paragraph does work.

### Scott Galloway
- Data + provocation: lead with a number, then the contrarian take.
- "The children" / generational fairness framing when relevant.
- Blunt market analysis with personal stakes.
- Profane, confident, occasionally vulnerable about family/money.

### (Awosika) — TBD from Max: what does Awosika do that he likes?

### (Hardy) — TBD from Max: Benjamin Hardy? Which Hardy?

### (Cole) — TBD from Max: which Cole? (e.g. Cole Schafer = copywriting punch, short lines)

## Application Rules

1. Load this skill in EVERY article draft/review alongside medium-writing.
2. Choose the writer blend from Max's request; default Manson + Denning.
3. Apply voice AFTER the anti-slop gates pass — voice is the polish layer, not a loophole for formulaic prose.
4. Record the blend + what it changed in the article's writer-note (e.g. writer-note-vN.yaml `voiceBlend` field).
5. Manson/Denning voice is NOT license to break: no clickbait, no fake vulnerability, no invented personal anecdotes (reality-contact rule still applies — use the source's lived moments or clearly-labeled framing).
6. Voice polish must NOT reintroduce Max's permanent bans (unslop 2026-08-24): no "the interview..." artifact framing, no meta-lines announcing good lines, antithesis is a density CAP (keep only structural beats like "Money exists at the system level. Permission is scarce at the working level."), and no stacked tagline quotability. Punchy voice = earned rhythm, not manufactured reversals.
7. When Max says "make it sound like X" for a specific writer, load this skill and apply that writer's DNA strictly.

## Quick Checklist (review pass)

- [ ] Does the opening confront/engage rather than explain? (Manson/Denning)
- [ ] Is there one moment of vulnerability or lived texture? (Denning)
- [ ] Is the uncomfortable truth stated plainly at least once? (Manson)
- [ ] Do short lines land because they're earned, not because they're short? (both)
- [ ] Would the reader feel talked-to, not lectured? (both)
- [ ] Recorded the blend in the writer-note?

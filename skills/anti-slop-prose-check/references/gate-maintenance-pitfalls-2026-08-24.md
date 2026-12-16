# Gate maintenance notes — Max's permanent bans (2026-08-24)

What the anti-slop gate now counts/enforces, and the pitfalls that bit while wiring it.

## The counters (both `anti_slop_check.py` and `medium-automation/api/src/lib/no-ai-slop.js`)

- `source_framing_refs` — full source-artifact family (this interview, the interview, this transcript, the transcript, in the video, the video, the conversation, the source, the podcast, the episode, the host, the presenter, the creator, the channel, the interviewee, the film, the documentary, Sam Corcos, Chris Williamson, Modern Wisdom). Any hit = FAIL.
- `meta_lines` — broadened from "the line worth keeping" to the whole meta-commentary family: "the clickable version is obvious", "the headline is faster than", "the phrase arrives already overconfident", "here's the surprising part", "the point of this piece". Any hit = FAIL. Articles must not comment on their own story/headline; open scene-first.
- `antithesis_beats` — DENSITY cap. >8 = FAIL. Structural keepers (e.g. "Money exists at the system level. Permission is scarce at the working level.") are allowed; only trim decorative reversal beats.
- `stacked_aphorisms` — DENSITY cap. >=3 = FAIL. Do not stack tagline-style quotable lines.

## Pitfalls that bit while wiring

1. **JS `String.match(/.../i)` without the `/g` flag returns only the FIRST match, not all.** Counting occurrences requires a global flag: `source.match(new RegExp(pattern.source, pattern.flags + 'g'))`. Without it, density counters silently cap at 1 per pattern and never trip the threshold. This broke the antithesis_density and word_intensity tests until fixed.
2. **Antithesis / word-intensity are density caps, never absolute zeros.** The reviewer and Max both want structural keepers to remain. Do not re-encode these as "0". Only interview/meta framing is absolute.
3. **The aphorism regex must NOT include loose `is the` / `is what` markers.** They false-positive on ordinary prose ("is what happened", "is the unglamorous core") and flag clean articles. Use only distinctive aphorism shapes: `version of`, `becomes the product`, `can be (?:[a-z]+ )?(?:faster|stupider|smarter)`, `packet loss`.
4. **The `no-ai-slop` skill must resolve to exactly ONE path.** If a physical duplicate (`~/.hermes/skills/content-publishing/no-ai-slop`) coexists with the symlinked canonical (`~/.hermes/skills/no-ai-slop` → `~/Desktop/Projects/oss/no-ai-slop`, mirrored in `~/.agents/skills/no-ai-slop` and the registry), `skill_view` returns "Ambiguous skill name" and the agent cannot load it. The canonical location is the OSS repo; keep only the symlinks, flag with `hermes curator adopt` if ownership is unclear.
5. **The transient `NameError: name 'INTERVIEW' is not defined`** happens when the gate script is edited while another process is mid-run against it (the new `SOURCE_FRAMING` constant replaces the old `INTERVIEW` name). Re-run after the edit settles; it is a race, not a permanent break. Do not delete the old constant and leave a dangling reference in the same edit.

## Redundancy (keep in sync)

Hermes side: `~/.hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py` (stdlib, for the writer self-check). Repo side: `medium-automation/api/src/lib/no-ai-slop.js` (authoritative at generation time, imported by article-generator + rating). The rule text also lives in the `no-ai-slop` controller skill and `unslop` "Max's permanent bans". Keep the banned-family + meta rules in all of them.

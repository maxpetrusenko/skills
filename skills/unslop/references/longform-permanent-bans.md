# Long-form essay permanent bans and terse reporting rule

For long-form essay drafting, editing, titles, subtitles, or review, follow your editorial framework alongside the structural caps below. These rules supplement the 31 patterns in `unslop` whenever long-form editorial prose is audited.

## Permanent structural bans

These are hard caps, not soft trimming preferences. Automated prose-check counters typically track them as `source_artifact_refs`, `meta_lines`, `antithesis_beats`, and `stacked_aphorisms`.

1. **NO source-artifact framing.** Never use artifact-pointing phrases as narrative voice, case-insensitively: `"this interview"`, `"the interview"`, `"in this interview"`, `"in the interview"`, `"this transcript"`, `"the transcript"`, `"in the video"`, `"the video"`, `"this video"`, `"the conversation"`, `"this conversation"`, `"the source"`, `"this source"`, `"the podcast"`, `"the episode"`, `"this episode"`, `"the host"`, `"the presenter"`, `"the creator"`, `"the channel"`, `"the interviewee"`, `"the film"`, `"the documentary"`, or named shows, podcasts, and hosts as framing crutches. The essay stands on its own. Reframe to your direct argument or neutral present-tense attribution. Cite sources only as neutral inline hyperlinks on the specific claims they support, and omit bottom `## Sources` link dumps.
2. **NO meta-commentary about the essay, its headline, or the story being told.** Cut meta-lines announcing a point or heading (drop `"The line worth keeping is simple."` and write `"The paperwork becomes the product."`; cut `"Name it the modernization test."`). Cut phrases that talk about the piece instead of delivering it: `"The clickable version is obvious:"`, `"The phrase arrives already overconfident"`, `"The headline is faster than the explanation"`, `"here's the surprising part"`, `"the point of this piece"`. Open on a concrete scene or blunt fact, never a remark about the headline. Story first, never commentary on the story.
3. **ANTITHESIS is a density cap, not a count of one or two.** Contrast and reversal beats (`"X at the system level / Y at the working level"`, `"sounds like a technology story / it's an ownership story"`, `"a failure that breaks rules is visible / a failure that follows process hides"`) are the most AI-predictable rhetorical pattern. Keep at most 6-8 total across an entire long-form piece, retaining only structural reversals that carry the argument. If a reader can predict the reversal before finishing the line, cut the beat.
4. **NO word-intensification tagline stacking.** Do not stack 3 or more quotable aphorisms close together. Three standalone punchlines in one section read as manufactured quotability. Keep at most 2 total across a section or article, spaced apart, and only where each earns its place. If a line reads like a decorative tagline, fold it into concrete detail or delete it.

Ask on every retained line: does cutting it lose a factual claim or essential connective tissue? If not, cut it.

## Pipeline integration and terse reporting

- Run `unslop` before running automated prose-metric checks on long-form essays so `unslop` shapes voice and the metric script verifies counts. Both passes should pass cleanly.
- **Report tersely.** Deliver the finished artifact link or file path plus a 2-4 line status covering what changed, check results, and any unverified links flagged. Never narrate internal reasoning or re-summarize context the reader already has.
- Upstream references: `https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md` and `https://github.com/petergyang/no-ai-slop`.

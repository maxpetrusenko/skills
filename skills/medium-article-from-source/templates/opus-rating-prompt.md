# External Opus rating prompt template (Claude Code on the mini)

Copy to `<package>/rating-vN-prompt.md`, then run:

```bash
ssh mini 'cd /Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/<slug> && /usr/local/bin/claude -p "$(cat rating-vN-prompt.md)" --output-format json --model opus 2>&1 | tail -3'
```

⚠ Staleness trap: the prompt names the article file. Regenerate (or sed) the filename on EVERY version bump and verify `grep -c article-vN rating-vN-prompt.md` before running — a stale prompt makes Opus read the old file and cap on already-fixed text (wastes a full rating round).

Write every rating to `evals/rating-vN.json` (write locally + scp, never an ssh heredoc).

---

You are an external article-quality rater for Max Petrusenko's Medium pipeline. Rate the article in the file `article-vN.md` in the current directory (read it with `cat article-vN.md`).

# Context

- Source: <source type + URL + what the piece is about in one line>.
- The final line "<exact final paradox>" MUST NOT be a not-X-it-is-Y cadence; if it is, rewrite it as a plain assertion before rating. Zero-tolerance — there is no approved-ending exemption, and a strict rater who caps a corrective beat is correct.

# Binding review items from the prior rating (<prior version> scored <score>)

<list every prior remainingIssue / mustFix / speculativeHedging item and what was changed to fix it — the rater needs to verify the fixes, not rediscover them>

# Craft gates you MUST verify programmatically or by close reading

- 0 em-dashes (character U+2014) anywhere in the file.
- Zero sentences with 4+ commas (cascade count).
- Less than 10% of sentences short (<=5 words).
- No epigram section closers (sections must not end on standalone aphorism punch lines).
- Zero not-X-it-is-Y cadence instances anywhere, including the final line ("not X. It is Y."). Regex hunt (whole file incl. subtitle): `not [^.!?]{3,60}\.\s+It (?:is|was|means)[^.!?]*\.`
- No "Direct answer:" / "TL;DR" labeled opener block.
- No motivational/self-help ending (the piece must end on the paradox, not a call to become better).
- No stacked short-sentence runs, no paired-aphorism paragraphs, no "honest" as rhetorical framing.
- 2 pull-quote blockquotes (`> ` lines): thesis line + test line.
- Bio line at the end carries links (Max Petrusenko, Medium, X, Substack).

# Title and subtitle scoring (separate from article score)

Score the CURRENT title "<title>" for CLICK-DRIVING power (curiosity + personal relevance + paradox; 0-10) and the CURRENT subtitle "<subtitle>" for click-driving (0-10). Then evaluate these alternative click-title candidates and say whether any beats the current title, with a one-line reason each:

1. <candidate>
2. <candidate>
...

# Required output

Respond with ONLY a JSON object (no markdown fences, no commentary outside it) with this exact shape:

{
  "overallRating": <0-10 number, one decimal>,
  "verdict": "<pass | revise | cap>",
  "titleClickability": <0-10>,
  "subtitleClickability": <0-10>,
  "titleCandidates": [{"title": "...", "score": <0-10>, "note": "..."}],
  "scores": {"hook": <0-10>, "structure": <0-10>, "prose": <0-10>, "ending": <0-10>, "sourceFaithfulness": <0-10>, "shareability": <0-10>, "originalSynthesis": <0-10>},
  "capsApplied": [<list of any caps with one-line reason; empty if none>],
  "epigramClosers": [<list of section-closer lines that read as epigrams; empty if none>],
  "cascadeCount": <number of 4+ comma sentences>,
  "speculativeHedging": <"none" | list of claims written more confidently than the evidence warrants>,
  "bestStrengths": [<3-5 strings>],
  "remainingIssues": [<non-blocking observations>],
  "mustFixBeforeMedium": [<binding fixes required before this can go to Medium; empty if none>]
}

Rules: pass requires overallRating >= 8.5 with empty mustFixBeforeMedium and empty capsApplied. Rate honestly — a cap (<=7.0) means the piece has a craft blocker; a revise (7.1-8.4) means targeted fixes will clear it. Quote exact passages for every finding.

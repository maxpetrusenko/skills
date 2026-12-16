# Adversarial convergence + gate gotchas (2026-09-04, happiness-guide-drugs)

Hard-won from a 3-pass adversarial convergence on the "Six Molecules That Decide Happiness" article. The GPT-5.6 strict-evidence lane and Max's editor both drove the same lesson: **the fix for a scientifically-overclaimed piece is to correct the logic underneath the metaphor, not to add more disclaimers.**

## Adversarial re-rate convergence loop

The `medium-adversarial-gate.py` lane (gpt-5.6-luna, OpenAI Responses API) often needs MULTIPLE passes. Each pass grades a distinct class of problem; do not expect one pass to catch everything. Recurring failure classes and their fixes:

### 1. Universal overclaim
The reviewer flags absolute language even when the piece is framed as a metaphor:
- "every good feeling you have" / "every emotion is a combination of these"
- Fix: hedge to **"most"**, and label the frame as a **MODEL** ("a tidy model reads happiness as six molecules"), not settled neuroscience.

### 2. Mechanistic overclaim (the big one)
The reviewer will NOT accept a metaphor being used to make mechanistic claims the biology does not support:
- "a pill pours into exactly one cup"
- "dinner = dopamine/cannabinoids/opioids + conversation = serotonin + partners = testosterone"
- "two or three cups are only reachable with other people"
- "a person on an SSRI every day for life is short on four other cups"

Adding MORE "in the frame" disclaimers does NOT rescue these. You must change the logic underneath:
- drugs are "narrower than the experiences they imitate" and "can push several signaling systems at once, but it cannot reproduce the relationship, context, meaning, memory, and behavior wrapped around a lived experience"
- the mechanism examples become "different routes into an altered state", each "stops short of the situation the state normally belongs to" (not one-cup mappings)
- the social section becomes RELATIONAL, not molecule-accounting: "some experiences... require another person by definition. No receptor agonist can substitute for the relationship itself."
- the SSRI line becomes "a medication can be genuinely useful and still be only one part of a life" (drop the arithmetic)

Always ATTRIBUTE the model-derived claims to the lens so they read as the model's view, which the reviewer accepts:
- "in the frame, two or three of the six cups..."
- "under the frame, a dinner looks like this..."
- "in the frame's arithmetic, a person on an SSRI..."

This is the difference between a defensible 8.0-8.1 pass and an overclaimed 7.x.

### 3. Editor-suggested text traps
Replacement text from an editor/reviewer TOO often carries:
- em-dashes (`—`) — my anti-slop gate bans them outright (0 allowed)
- the cadence "The point is not X. It is Y" — that is a GLUE PIVOT ("The point is") + a corrective cadence ("not X. It is Y"), both zero-tolerance

Preserve the intended meaning but rewrite anti-slop-clean: use "rather than"/"most" instead of the negation, and commas/colons instead of em-dashes.

## Gate gotchas fixed this session (so a future session knows they're handled, and what to check if a gate surprises you)

### `medium-narrative-gate.py` — bio separator false-fails the ending
`prose_paragraphs` strips blocks starting with `#`/`>`/`!`/`|` and whole-line italics, but the `---`-separated author bio block starts with `---` so the italic-strip regex (`^[*_].*?[*_]$`) never matches, and the bio becomes the last "prose paragraph". It has no terminal `.!?`, so `earned_ending` scores 2/10 (`recap, missing, or unearned ending`) on EVERY article. Fix: strip a leading horizontal rule in `prose_paragraphs` (`s = re.sub(r"^\s*-{3,}\s*\n?", "", s)` before the italic strip).

### `medium-claim-verification-gate.py` — footer links flagged as citations
`body_and_links` cuts the body at `SOURCE_RE`/`BIO_RE` (`## Sources`/`## About the author`), but articles that use the `---` bio separator (the current convention) keep their footer, so the author bio's Medium/X/LinkedIn links get scanned and flagged as unsupported claims. Fix: also cut on a `---` line — add `or line.strip() == "---"` to the body-cut condition.

### `medium-adversarial-gate.py` — "evidence-discipline score missing"
The gate's `extract()` reads the evidence score from keys inside `scores` ("Evidence discipline"/"evidenceDiscipline"/"evidence_discipline"/"Evidence") OR from a `dimensions` list — it does NOT read a top-level `evidence` field. A scorecard with top-level `evidence` only fails with "evidence-discipline score missing", even when verdict=pass. Fix: mirror the evidence value into `scores["evidenceDiscipline"]`.

### Anti-slop — alt text can trip source-framing
A body-image alt text like "an editorial frame from the source" triggers `source_framing` (the word "source"). Keep image alt text source-neutral ("a clock and a lived-in room").

### Consistency gate — BAD_HEDGE near numeric evidence
A hedge sitting right beside the numeric/climactic evidence is flagged: "the average benefit over placebo is real but modest" right after the SSRI mechanism triggered BAD_HEDGE. Move hedges into a clean caveat/counterpoint paragraph (and drop the "but" — "benefit over placebo is modest"), separated from the mechanism sentence.

### Claim-verification — source-unsupported mechanism phrasing
The same source page may not support a specific mechanism phrasing. "Cannabinoids open a channel the body already uses" was flagged as unclear against the NIDA cannabis page; "bind the cannabinoid receptors the body keeps for its own endocannabinoids" was supported. Phrase each mechanism to match what the linked page actually describes.

## Video-frame body-image workflow (video-source pieces)
For a video-source article, body images MUST be real frames from that video (only the hero may be a generated/web image). A generated hero alone, with no body frames, is gate-valid but the build is incomplete for Max (he expects frames). Recipe:
1. `yt-dlp -f "bv*[height<=720]+ba/b[height<=720]" -o videos/<slug>.mp4 --no-playlist <video-url>` (save as `.webm` sometimes — ffprobe/ffmpeg handle it).
2. Sample candidate frames: `ffmpeg -y -ss <t> -i <file> -frames:v 1 -vf "scale=1280:-2" assets/frames/cand_<t>.png` over ~10 timestamps.
3. Build a labeled contact sheet (PIL) and vision-review it; pick FEWEST-face, no-baked-text, no-watermark, on-topic frames (`vision_analyze` returns a table with a "best options" recommendation).
4. Compress the picks (`ffmpeg -q:v 3`) into `assets/body-<n>.jpg`, insert `![alt](assets/body-n.jpg)` at the relevant paragraph, keep alt text source-neutral, and re-run `medium-image-face-gate.py` (must show faces=0 for hero + every body frame).

## Transcript-vs-article fidelity check (how to answer "how close to the transcript?")
When Max asks how close an article is to the source, don't answer from memory. Clean the `.vtt` (strip timestamps/`<c>` tags/duplicate partial lines into `sources/transcript-clean.txt`), split into sentences, and build a beat map: KEEP (verbatim/near) / CORRECTED (kept but re-framed to fix shaky science) / DROPPED (trimmed segments). Report the verdict up front — e.g. "very close on story + conclusion, deliberately corrected on the science, a few segments trimmed" — and give the beat buckets. For a source that the pipeline intentionally anonymizes (no creator/expert named), the DROPPED bucket typically includes the first-person confession and any segment that over-asserts neuroscience.

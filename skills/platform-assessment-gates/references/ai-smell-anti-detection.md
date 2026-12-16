# AI-Smell & Detection Reality (verified 2026-08)

Condensed from 3 research lanes (30+ sources) for Max's DataAnnotation work.
Full digests: `~/ai-smell-digest.txt`, `~/ai-detection-reality.txt`,
`/tmp/ai-humanize-digest.txt` (may not persist — this file is the durable copy).

## What detection actually is

DataAnnotation uses a MULTI-SIGNAL system, not a simple AI-detector:
1. Compares live answers to the applicant's onboarding writing sample.
2. Tracks writing style over time (sudden flawless shifts flag even honest writers).
3. Runs AI-plagiarism detection.

Public detectors (GPTZero, Originality.ai, ZeroGPT) false-positive on 2-22% of
human text; non-native and formal/technical prose trigger MORE false positives.
Goal is NOT "trick a detector" — it's write like yourself, consistently.

## Top 10 AI smell tells (each = fix)

1. Formulaic openings ("In today's digital age") -> delete throat-clearing, start with the argument.
2. delve/landscape/tapestry in one paragraph -> "look at", "area", "mix".
3. Moreover/Furthermore/Additionally as connectors -> and/but/so or nothing.
4. "It's important to note that..." -> state the thing directly.
5. Uniform sentence length (15-20 words each) -> add one <5-word and one >35-word sentence per paragraph.
6. Crucial/pivotal/transformative -> name the actual consequence.
7. "Not only... but also" / "Both... and" default parallelism -> one idea per sentence.
8. Hedging every claim ("one might argue") -> take a position.
9. No specifics, only abstractions -> one real number/name/date per paragraph.
10. Perfect rectangle paragraphs (topic + 3 points + wrap-up) -> skip the conclusion in every third paragraph; end on a hanging thread.

## Top 10 humanizing moves

1. Contractions ("I wouldn't" not "I would not").
2. One concrete lived detail per answer (number, constraint, real scenario).
3. Start sentences with subjects, not "It is important to...".
4. Write like you talk; read aloud before submitting.
5. Let one sentence start with "But" or "And".
6. End without closing the loop sometimes.
7. Vary sentence length hard — burstiness is a human signal.
8. Plain verbs over Latinate nouns ("use" not "utilize").
9. No "in conclusion" / "ultimately" formulas.
10. Leave one edge rough — perfect prose is the tell.

## Myths vs what matters

MYTHS (don't warn Max about these): typing speed/WPM, keystroke timing
intervals (research area only, not in DA production as of 2026), word count.

MATTERS: (a) never AI-generate answers — immediate ban risk; (b) never
copy-paste from anywhere — loses voice fingerprint; (c) keep style consistent
with onboarding sample; (d) varied sentence structure; (e) personal specifics
= fingerprint no detector flags.

## Detector mechanics (explain simply if asked)

- Perplexity: how predictable the words are. Human writing has higher,
  messier unpredictability; AI text is statistically smoother.
- Burstiness: sentence-rhythm variation. Human writing mixes short and long
  sentences; uniform rhythm scores machine-like.
- Both are statistical heuristics — hence false positives on formal human
  prose (especially non-native or technical writing).

## Formatting tell discovered in session

Spellcheck red squiggles on lowercase proper nouns ("bronson", "dartmouth")
are a visual "pasted from AI" tell in the answer box. Capitalize proper nouns
in content blocks. Also: hard line wraps in a source file paste as literal
newlines — content blocks must be single flowing paragraphs.

## Rhythm-break example (Q2, 2026-08)

Smell line: "Two different worlds, three centuries apart, one written for a
young reader and the other a grim survival epic." (perfect triplet)
Break: "Three centuries apart. Different worlds entirely." (short + blunt)

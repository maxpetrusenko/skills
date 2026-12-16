# GPT-5.6 high-reasoning external review lane (verified 2026-08-16)

Max asked for a reviewer that is NOT Claude Opus: "who is reviewer? id like gpt5.6 sol high. in the same way i rated articles before." This is a second-model editorial scorecard lane, parallel to the Opus gate.

## Why it exists
Max wants cross-model honesty: GPT-5.6 high grades EVIDENCE DISCIPLINE much harder than Opus (all 9 articles scored 6.4-8.2 by GPT vs 8.5-9.5 by Opus). It flags unsourced claims, categorical language ("single machine is doing the pricing"), correlation-as-causation, and un-attributed anecdotes. That's the gap to fix before publishing.

## Command (direct API — codex CLI auth was broken)

```python
KEY = os.popen("doppler secrets get OPENAI_API_KEY --plain -p api_keys -c dev 2>/dev/null").read().strip()
# POST https://api.openai.com/v1/responses
payload = {
  "model": "gpt-5.6",
  "reasoning": {"effort": "high"},
  "input": prompt,          # scorecard template + title + body (truncate ~22k chars)
  "max_output_tokens": 6000,
}
```

- Fetch each article: `ssh mini 'cat .../articles/<slug>/article-vN.md'`
- Parse: find first `{` to last `}` in the response text, `json.loads`.
- Batch all 9-13 articles in one script, write `/tmp/gpt56-reviews/<slug>.json`, print a ranked summary.

## Response shape (the output_text gotcha)

The Responses API does NOT return `output_text` for reasoning models — that key is absent and `resp["output_text"]` throws KeyError. The text lives in `resp["output"]`, a list holding a `message` item whose `content[]` has the text parts. Extract with:

```python
text = resp.get("output_text") or ""
if not text:
    for item in resp.get("output", []):
        if item.get("type") == "message":
            for c in item.get("content", []):
                if isinstance(c, dict) and c.get("type") in ("output_text", "text"):
                    text += c.get("text", "")
```

Then find first `{` to last `}` and `json.loads` as below. (The `agent-stack -c prd` Doppler project also carries OPENAI_API_KEY if `api_keys -c dev` is unset.)

## Scorecard (same shape Max's external reviewers use)

Dimensions are 0-10, keyed inside `scores{}`. The adversarial gate REQUIRES these four to be present and above their thresholds:
- `scores.Title` (>=7.0) = clickability AND claim-match; the title must not overclaim what the body proves.
- `scores.Subtitle` (>=6.0) = complements, not restates, the title; adds a second hook; no summary/abstract verb.
- `scores.Image` (>=6.0) = relevance to the hero claim + composition quality; flags generic/stock/AI look.
- `scores.TitleClaimMatch` (>=7.0) = the body's evidence supports the title's claim (the internal-consistency tie-in).

The gate also reads a tolerant alias set (`Title/CTR`→title, `Hero`→image) so a scorecard keyed the old way still parses, but the four canonical keys above must be present for a PASS.

Remaining dimensions 0-10 (same scores{}): Hook, Core idea, Structure, Prose, Original synthesis, Evidence discipline, Practical usefulness/Shareability, Ending. Plus Overall /10, verdict pass|revise|fail, titleSpoilsTwist (boolean), bestStrengths[], remainingIssues[], mustFixBeforeMedium[], titleCandidates[], whatMakes10.

Prompt also demands: compare against Max's best work (Body Knows ~9.3, Seven Dimensions ~9.5); flag overclaiming; do NOT inflate; return ONLY JSON.

## Known traps
- The JSON block inside the prompt template must be a `{json_block}` placeholder replaced AFTER `.format()` — raw braces break `.format()` with KeyError. Use `.replace()` for title/body too.
- File path in the prompt must reference the EXACT version being rated; stale prompts make the rater read the previous version (same trap as the Opus lane).
- GPT is stricter than Opus on titles that spoil the twist — its `titleSpoilsTwist: true` flags are worth acting on (Tap Water, Not Possible both swapped per this flag).

## Title no-spoiler rule (applies to ALL articles)
Max: "make sure titles dont give out the story." If titleSpoilsTwist=true, swap to the rater's top candidate. Examples: Tap Water 'You're Paying 2,000x More for Water You Already Have' → 'Why Are You Paying 2,000x More for This?'; Not Possible 'You Have Never Influenced Anyone' → 'Everyone You Know Is Running a Fake Version of You' (old title pre-stated the closing line — a spoiler even when literary).

## Evidence discipline is the binding constraint (learned 2026-09-04)

A prose/narrative edit pass does NOT raise the GPT-5.6 score past ~6.5. The "collapse of AI" article hit the narrative gate at 9.6/10 (spine 10, cold-open 10, ending 10) and still scored 6.4 "revise" — the ceiling is `Evidence discipline` (3.6-4.8), and that is a SOURCING problem, not a writing problem. Spine/cadence/qualifier edits fix the narrative; they cannot fix evidence.

When Evidence discipline is low, the must-fix items are all claim/evidence work, not line edits:
- a headline figure conflating two things (e.g. $730B big-tech capex treated as a "replace you" labor bet) — caps `TitleClaimMatch` ~5 no matter how the title is worded;
- a market-wide claim generalized from a handful of cherry-picked cases (absence of public evidence is being used as evidence of absence);
- a synthetic "imagine you run a company" opener that reads like a sourced anecdote;
- unverified 2026 citations (UBS/CNBC/EY/OpenAI books/Allbirds/Ford).

Two more things this session surfaced:
- The re-rate can go DOWN (6.6 → 6.4): high-reasoning digs deeper on pass two and flags more, so don't treat a second scorecard as guaranteed improvement.
- Titles that name the measurement/reveal ("…Still Can't Measure") trip `titleSpoilsTwist: true` EVEN when the phrase came from the rater's own `titleCandidates` list. Prefer the rater's no-spoiler candidates when swapping.

Rule of thumb: before re-rating after an edit pass, run the claim-verification gate / audit citations first. A passing narrative gate is not enough to claim "11/10" — the GPT-5.6 evidence score is the real gate.

## Post-edit image verification (MUST after any worker touches article-medium.md)
Workers extract frames but forget to REFERENCE them; version chains drop image refs. Observed 2026-08-17: Hermes video went live with 0 images (3 frames existed as assets, never referenced); Not Possible lost 3 of 4 SVG refs across v2→v6. Verify after export:
1. `grep -c "<img" public/medium/<slug>/index.html` (exported)
2. `grep -cE "!\[" article-medium.md` (markdown refs)
3. Both >= intended image count (3-6 incl. hero). Zero/missing = worker forgot to wire them in — fix before declaring done.
Also spot-check image URLs return 200 live after deploy.

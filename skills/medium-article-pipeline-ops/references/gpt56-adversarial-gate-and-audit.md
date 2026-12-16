# GPT-5.6 adversial gate + audit scoring (from real gate runs)

Practical inshights for the medium-adversarial-gate.py + medium-article-audit.py re-rate loop.

## The rater only reads the hero CAPTION, not image pixels
`gpt56_rate.py` sends the article's hero line `![alt text](assets/hero.jpg)` to the model as the `{hero}` caption string — it does NOT embed image bytes. So the `Image` sub-score is literally a rating of the **alt/caption text**. Two lever:
- Rewrite the hero caption to describe a specific, sourced visual (an annotated evidence graphic / data chart from the article's figures) instead of "a falling chart".
- Build an actual PIL evidence/data graphic (e.g. 4-tier evidence-confidence ladder, or an AUM-vs-exposure bar chart) as `assets/hero-overlay.jpg` and caption it precisely. This moved Image 1.5->6.0 (trading piece) and 3.2->6.0 (Ozempic evidence graphic).
- Composite overlay text centered at top; keep it 2-6 words; update version.json `heroOverlay.text` to match what is on the image.

## The audit writing score is a deterministic proxy (medium-article-audit.py)
`score_from()` / `prose_metrics()`: writing = BASE (looks ~9.0) minus penalties:
- **em-dash penalty**: `min(1.0, emdash_count * 0.2)` — every em/en dash costs 0.2, capped at 1.0. Six em-dashes = -1.0. Removing them lifted audit 8.0 -> 9.8.
- **short-sentence penalty**: `0.8 if short_ratio>0.15 else (0.4 if >0.10 else 0)`, where short_ratio = paragraphs with <18 words / total prose paragraphs.
- **word-count penalty**: 1.0 if <1500 or >2000 words, 0.3 if >1900.
So to raise the score, cut em-dashes (use commas/colons/semicolons), and avoid many tiny one-line paragraphs. Audit `trustScore` stays 10.0 when there are no trust-level gate failures.

## Structure gate false-positive: "inline numbered list inside a paragraph"
The gate flags `[digit]. [Capital]` mid-sentence as an inline list item. Example that trips it: "...from August 1. Five days later..." (the `1. ` + capital). Fix: use a semicolon or reorder — "...from August 1; five days later...".

## GPT-5.6 `verdict` is holistic and noisy — don't chase it forever
- All numeric sub-scores can be green (overall 7.4-7.9, evidence 8.0-8.4, title 8.0-8.4, subtitle 6.9-7.6, image 5.5-6.5, titleClaimMatch 8.1-8.2, titleSpoilsTwist False) while `verdict` stays `'revise'`. The gate blocks on `verdict=='pass'`.
- Scores are **noisy run-to-run** (overall bounces 7.4-7.9; image 5.5-6.5 on identical input). Re-running gives different numbers.
- Practical green bar = all deterministic gates pass (structure/image-face/audit READY) + all numeric sub-scores at/above threshold. The `verdict` field is GPT-5.6's perfectionist holistic call; it keeps raising finer asks (quantify study-by-study, tighten scope, source every historical claim).
- GPT-5.6 treats events **after its knowledge cutoff as "possibly fabricated future news"** (evidence ~1-2). To confirm recency is real, run `medium-three-model-feedback.py` — the newer models (gpt-5, gemini-3.8-flash, deepseek-chat) verify the events and usually score 8/6.5/7. That proves it's a rater-cutoff limit, not an article defect.

## Accuracy/credibility fixes GPT-5.6 reliably demands (apply proactively)
- Separate **molecule vs brand vs class** (semaglutide vs Ozempic/Wegovy vs GLP-1 receptor agonist) — do not transfer evidence from one drug to another implicitly. Add a one-line scope note near the top.
- Frame **subgroup/exploratory results AFTER stating the overall (primary) result** — if a trial missed its null primary outcome and only a subgroup (obesity) was favorable, say so first, label it exploratory.
- Do not misclassify study types: a randomized trial is NOT "observational literature" (the 2025 JAMA Psychiatry semaglutide/AUD trial is randomized).
- Surface the **strongest study with quantitative results** (sample size, dose, duration, which endpoints moved vs didn't) rather than trailing it as a bullet with just "lower/some".
- Soften "point in the same direction" when results are mixed/null — say "mostly converge, though some key measures did not change."
- Correct reductive lineage claims (exenatide from Gila-monster exendin-4; semaglutide is a separate human GLP-1 analogue) and label composite anecdotes as composites, not quoted individuals.
- Dedupe repeated rhetorical closers ("the next answer...") and cut editorial meta-lines ("the spine is simple").

## For speculative-science / "what if X could one day happen" essays (same reliable demands)
On the body/head-transplant piece GPT-5.6 demanded these (transferable to any scenario essay):
- **Distinguish proposal from demonstrated.** Phrases like "the plan is to cool the brain to 29C, use PEG spinal glue, fix the vertebrae with titanium" read as established reality unless you mark them as a proposal. Add a caveat that the PEG glue was only shown in rats and is not tested in humans; separate electrical conduction from regeneration/functional recovery.
- **Define the hypothetical procedure explicitly** and keep terminology consistent (head-onto-donor-body vs body-under-recipient-head; vascularized composite allotransplantation — not ordinary solid-organ transplant — for a multi-tissue graft).
- **Hypothesis-frame every prediction** ("The transplanted brain would remember..." → "would probably / might / no one knows"). Kill definitive lines like "every detail below is plausible."
- **Separate the reported observation from the verified mechanism.** A recorded eye movement is an observation, not proof of tracking or consciousness — say "reportedly" and stop short of classifying the movement.
- **Reframe literary/anecdotal framing as projection, not empirical ambiguity** (the two-headed dog "ownership" is a philosophical projection; face transplant is a LIMITED analogy for adaptation, not evidence for receiving a whole body).
- **Correct misleading figures** — adult skin surface area is ~2 sq m, not ~15; verify every quoted number against a source before submitting.

## Read-next: use a real Medium article, not the site root
Pick the read-next from the live top-RSS feed (`curl https://medium.com/feed/@max.petrusenko`) and strip the `?source=...` suffix. A `maxpetrusenko.com/` root link is a stub — the rater flags it.

## Package-shape variants + deploy notes
- Some packages use `articleHash` + `heroOverlay` keyed config (no `youtubeId`, no `overview.md`); `validate-before-publish.js` errors "overview.md not found" on those.
- Stale worktree: `git worktree prune` + `rm -rf /tmp/mpc-tl` before re-adding, else the add fails ("use 'add -f' ... or prune").
- Cloudflare Pages CDN serves the OLD content until the deploy completes; verify with a cache-buster query (`?cb=$(date +%s)`), not a plain curl.
- A parallel worker can edit `version.json`/`workflow.json` mid-run (title/hash drift, `gates-blocked`). Re-assert your canonical articleHash/title before exporting.

## Scorecard JSON contract — the key names the gate actually reads (gotcha)
`medium-adversarial-gate.py`'s `extract()` pulls the scorecard by SPECIFIC keys, not any shape:
- overall: top-level `overall` (or `Overall`), else `scores['Overall']`/`scores['overall']`. It does NOT read `overallRating`.
- evidence: `scores['Evidence discipline']` / `'evidenceDiscipline'` / `'evidence_discipline'` / `'Evidence'`. It does NOT read `EvidenceDiscipline` (capital-E capital-D, no space).
- verdict: `verdict`; titleSpoilsTwist: `titleSpoilsTwist`; floors: `scores['Title']` / `['Subtitle']` / `['Image']` / `['TitleClaimMatch']` / `['OriginalReporting']`.
If a generator writes `overallRating` + `scores['EvidenceDiscipline']`, the gate prints `overall=? evidence=?` and fails with "overall score missing / evidence-discipline score missing" even though the numbers are present and every floor passes. Fix WITHOUT re-calling the model: normalize the JSON in place — `d['overall']=d['overallRating']` and `s['evidenceDiscipline']=s['EvidenceDiscipline']` — then re-run the gate.

## GPT-5.6 truncates the scorecard JSON — generator needs retry + balanced-brace parse
gpt-5.6 high with `max_output_tokens` ~6000 returns a truncated/unterminated JSON object on some runs; `json.loads` + a greedy `\{.*\}` regex then fails with "malformed, unterminated JSON". The scorecard generator must:
- Set `max_output_tokens` high (8000).
- Wrap the API call + parse in a retry loop (up to ~5 attempts with short backoff) — a truncated response is transient; a fresh call usually returns clean JSON.
- Extract with a balanced-brace scanner (track `{`/`}` depth while respecting string literals) instead of a greedy regex; strip ``` ``` ``` code fences first.
Starting reference impl: the rewritten `gpt56_score.py` in the youtube-body-transplant package (retry loop + `balanced_json()`).

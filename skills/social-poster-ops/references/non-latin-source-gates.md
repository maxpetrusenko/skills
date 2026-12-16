# Liked-autopost: non-Latin (CJK) sources false-positive three gates

Observed 2026-11-24 on source `x.com/lixf888/status/2124388857185804581` (Chinese long post, 823 captured chars, 54% CJK, 1 media). 17 consecutive hourly runs failed 2026-11-23T08:10Z → 11-24T00:10Z, zero publishes, `scheduledCount=0`.

## The three failures share one root cause

1. `writer exceeded source length (1680 vs 823 source chars, max 1235)`
   - `x-liked-autopost-writer.ts` (~line 764): `minAllowedLength = Math.max(sourceText.length * 1.5, 300)`.
   - English drafts translating 823 dense CJK chars land at 1680-1844 chars, i.e. structurally above 1235.
   - The prompt simultaneously says `Hard length budget: 2500 characters`, "Preserve the full length when needed to cover all points. Do not summarize or compress." and "Do NOT exceed the source length much" — the model is told the cap is 2500 while the validator enforces 1235.
2. `writer invented number not in source: 9` / `: 1`
   - Number gate extracts `\b\d+...\b` only. Chinese numerals (九/十, 第一/第二/第三) are invisible, so a faithful English "9 out of 10" looks invented.
3. `writer draft too similar to source (90-100% similarity, max 70%)`
   - `normalizeForComparison` (`src/lib/x-liked-autopost-similarity.ts`) strips `[^\w\s]`, and JS `\w` is ASCII: all 455 CJK chars are deleted.
   - The source normalizes to ~21 Latin/digit tokens (`google`, `ai`, `pro`, `gemini`, `120`, `9999`, ...). Any English draft that names the same products and numbers overlaps most of them, so Jaccard reads 90-100%.

A fourth, unrelated class in the same window: `All writing models failed: ... Chat completions API error: 200` (empty content) and one `Unterminated string in JSON` — model/transport noise, not the wedge.

## Diagnose

- Read `sourceText.length` and CJK ratio first; a high CJK ratio is a reason to probe these validators, not proof that every rejection is a false positive. Check the source's actual numeric values and reproduce the deployed normalizer/length rule without calling a provider.
- If the rejected draft is absent from `steps`, distinguish a reproduced validator defect from the unavailable production wording. Source `一年，十个里有九个` rejecting a test draft `1 year` or `9 out of 10` proves the numeral-conversion defect, but cannot establish every claim in the latest rejected draft.
- Confirm the same candidate id across runs (`steps` → `$[0].output.tweetId`); rotating error text on one id is a wedge, not a new failure mode.
- Check publish recency and `queue.scheduledCount`, never `latestRun.status`.

## Fix direction (do not mutate prod from a monitor run)

- Language-aware length budget: skip the 1.5x char rule when CJK ratio is high, or compute budget from tokens; pass the computed cap into the prompt so prompt and validator agree.
- Canonicalize full-width digits, Han numerals and numeric separators before comparing supported numeric values. Preserve the guard against genuinely unsupported figures; do not bypass it solely because the source is non-Latin. Add fixtures for equivalent values and a genuinely invented value.
- Use `\p{L}\p{N}` in the similarity normalizer, or char n-gram containment for CJK.
- Add a persisted per-candidate failure cap (for example, three failures per 24 hours) with a quarantine/negative-cache TTL; `releaseDedupKey` currently deletes the claim every cycle. A failed candidate is followed by `continue`, not a run-wide abort, so do not claim that it blocks other eligible likes. A single-candidate loop plus zero scheduled posts means the current eligible pool produces no output.

## Confirmed unresolved 2026-11-27

- Same source `x-like:2124388857185804581`: 97 runs, 97 failed, 0 completed from 2026-11-23T08:10Z to 2026-11-27T08:10Z. Zero `dedup_cache` rows. Latest two failures were length then similarity on the identical source, so rotating alert text is gate order, not recovery.
- No x-like publish since 2026-11-23T18:00:19Z: 87 failed runs, zero completed, 86.3h gap. `scheduledCount=0`, `nextScheduledAt=null`. The health `queue.totalCount` of 611 is lifetime x-like post rows, not pending work.
- 72h failure classes: models_failed 21, similarity 16, invented_number 18, length 9, JSON 7, slop 1. The candidate never reaches a stable draft; gate order changes run to run.
- Deployed SHA `cb8c59a4` equals remote main, last writer commit 2026-10-30, open PRs #69/#68/#66/#8 touch no length, similarity, numeric, parse or retry logic. No relevant fix is in flight.
- Do not report the newest error alone. Report the publish gap plus per-candidate attempts. Immediate mitigation is quarantine/cooldown for this candidate or a fresh hand-approved post; root fix is one translation-aware length cap shared by prompt and validator, Unicode-aware similarity/number normalization, deliberate JSON/provider retry, and a persisted 3-failures/24h candidate budget.

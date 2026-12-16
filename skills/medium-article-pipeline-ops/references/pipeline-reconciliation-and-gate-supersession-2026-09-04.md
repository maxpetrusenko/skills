# Pipeline reconciliation + gate supersession (2026-09-04)

Session lesson set: two "frameworks" existed and a reviewer recommended archiving the engine; and a hard gate rule (the not-X-it-is-Y ending exemption) was actively contradicted by stale copies. Both are durable traps.

## Canonical engine — do NOT archive `medium-automation`

- `medium-automation` is the PRODUCTION engine, not a redundant second generation system. It holds the authoritative gate `api/src/lib/no-ai-slop.js`, the real generator/rating/publishing jobs (`api/src/jobs/article-generator.js`, `api/src/jobs/generators/rating.js`, `api/src/articles/*`), and the publishing dashboards.
- The engine loads **`FRAMEWORK.md`**. Proof: `api/src/lib/prompt-pack.js:304-305` (+ `:399` injection) and `api/src/articles/streamlined.js:25` (+ `:210`). Any separate, unwired framework copy is drift and must not be loaded.
- The Hermes skills (`medium-article-from-source`, `medium-article-pipeline-ops`, `no-ai-slop`, `anti-slop-prose-check`) LAYER ON TOP of medium-automation. The compatibility router `medium-article-from-source` reads medium-automation's AGENTS.md/CLAUDE.md/FRAMEWORK.md and loads `skills/medium-writing/SKILL.md` as the canonical controller.
- **Reconcile, never archive.** Whenever you see two "frameworks" or two "generation systems", first prove which one the engine actually loads (grep the code for the file path it `readFileSync`/injects). Then reconcile the drift: mark the loaded file canonical, fold the unwired copy's unique value in, flag the unwired copy SUPERSEDED, and do NOT delete/rename the engine. The reviewer's "deprecate the other" instinct is correct in spirit but must target the DRIFT COPY, not the engine.

## Gate-supersession sweep — the single-instance cadence exemption

- When a hard rule is tightened (e.g. the old "one allowed `not X. It is Y.` in the ending" cap -> ZERO tolerance), grep the ENTIRE skill tree for every copy of the OLD rule: the rule block, the blueprint step list, the rating-prompt/instruction text (e.g. `no more than one not-X-it-is-Y`), AND dated historical application notes ("single-instance ending", "exactly ONE earned instance"). Each of those is a live vector for a future agent to re-introduce the contradiction.
- Fix: state the canonical "now" rule ONCE (zero-tolerance), then mark EVERY old copy `(historical — old rule; zero now)` / `dead` / `banned` so no stale instruction survives. Anchor the regex-hunt on the WHOLE file: body, subtitle, cold open, headings, AND the ending.
- Concrete case: the structure gate and `no-ai-slop` already had zero-tolerance for the `not X. It is Y.` cadence, but `medium-article-from-source/SKILL.md` still carried a live "single-instance cadence exemption" (L76) and "ONE allowed ... instance" (L100), plus the rating-prompt guidance (L198, L201) and dated app notes (L106-108, L211). Fix required sweeping the rule text across all four rule spots AND annotating the historical notes so a future agent doesn't copy the old shape.

## Adversarial-gate new dimensions + producer integration gap

- `medium-adversarial-gate.py` now reads `scores.Title` (>=7.0), `scores.Subtitle` (>=6.0), `scores.Image` (>=6.0), `scores.TitleClaimMatch` (>=7.0), EACH independently blocking. The existing overall>=7.5 / evidence>=7.0 / verdict==pass / titleSpoilsTwist==false checks are preserved.
- The gate reads tolerant aliases (`Title/CTR`->title, `Hero`->image) so a scorecard keyed the OLD way still parses, but a PASS still requires the four canonical keys present.
- **Producer integration gap:** the gpt-5.6 scorecard PRODUCER band (documented in `gpt56-external-review-and-image-verification.md`) originally emitted `scores["Title/CTR"]` and had NO `Image`/`TitleClaimMatch`. The scorecard template was updated to mandate the four keys, and existing scorecards must be re-run through the lane to emit them — otherwise the gate fails every real scorecard. Always align the gate's read keys with the producer's emit keys.

## New LLM-gate env + re-run note

- `medium-consistency-gate.py` and `medium-claim-verification-gate.py` use an OpenAI-compatible `/chat/completions` hook driven by `MEDIUM_LLM_BASE_URL` + `MEDIUM_LLM_KEY` (fallback `OPENAI_API_KEY`) + `MEDIUM_LLM_MODEL`. Without those env vars they run a deterministic scan only and print `BLOCKED_LLM`. NEVER claim an LLM pass on a `BLOCKED_LLM` run.
- Word count is ADVISORY everywhere (Max 2026-09-04: "amount of words is lower priority. the most important thing is to make article interesting"). Log it; never fail on length.

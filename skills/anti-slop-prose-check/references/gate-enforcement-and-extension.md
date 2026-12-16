# Medium Gate: Enforcement Wiring & Extending the Ban List

Session: 2026-08-24 — Max asked whether the anti-slop / prose bans are enforced on every article. Answer: only the repo JS gate enforces; the Hermes script is a pre-flight mirror; advisory skills alone do not enforce.

## Where enforcement actually lives

Authoritative, agent-agnostic gate:

    medium-automation/api/src/lib/no-ai-slop.js

Imported by (so it runs on every generated/rated article):

    api/src/articles/streamlined.js
    api/src/ai/presets/rating.js
    api/src/lib/prompt-pack.js
    api/src/jobs/article-generator.js

Behavior: `findNoAiSlopIssues(content)` returns issue objects `{code, label}`; when it returns any, `applyNoAiSlopGateToRating(rating, content)` sets `noAiSlopReady: false`, `sourceOfTruthReady: false`, and caps `score` at 9.4. So a draft that trips a rule is held below readiness — this is the enforcement loop.

Pre-flight mirror (writer self-check, NOT imported by generation):

    .hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py

Reconcile the two whenever adding a rule: a rule only in the Python script or only in an advisory skill does NOT enforce anything — it must also land in `no-ai-slop.js`.

## Dead skill reference (do not chase)

The source-of-truth orchestrator, writer, and reviewer all say to use "the installed `no-ai-slop` skill". No skill by that name resolves in the Hermes registry, so that preload is a silent no-op. The real gate for those runs is the repo JS module. Never add a rule "to the no-ai-slop skill"; add it to `anti-slop-prose-check` AND `no-ai-slop.js`.

## Why not a git hook / CI

`medium-automation` has `.husky` initialized but zero hooks defined and no `.github/workflows`. Articles are written by the API pipeline into `articles/`, not by git commits, so a pre-commit hook would not fire per generated article. The repo JS gate is the correct enforcement point.

## Recipe: add a new permanent ban to the gate

Add a new ban (e.g. Max's 2026-08-24 four: interview framing, meta-lines, antithesis density, word intensity) in three places, then test:

1. `api/src/lib/no-ai-slop.js` — add the pattern constant(s) near `STOCK_LANGUAGE_PATTERN`.
2. Same file — add a counter in `findNoAiSlopIssues` and push `{code, label}` to `issues` when over threshold.
3. Same file — add the rule to the `NO_AI_SLOP_EDITING_INSTRUCTIONS` string (the generation editing contract that prompt-pack injects into the writing prompt), so the model avoids it preemptively, not only after.
4. `tests/contracts/no-ai-slop-runtime-contract.test.js` — add a test asserting the new code is caught. Keep the existing "preserves a clean evidence-led paragraph" test green (a loose pattern will false-positive on clean prose and break it).
5. Run: `node --test tests/contracts/no-ai-slop-runtime-contract.test.js` then `npm run test:contracts` (full suite currently 20/20 green).

Presence rules (interview, meta-line) are absolute — any hit = issue. Density rules (antithesis, word intensity) are caps, so structural keepers are allowed and the threshold must be above the keeper count.

## JS gotcha that silently breaks density counting

JS `String.match(regex)` WITHOUT the `/g` flag returns only the FIRST match, not all occurrences. So a density count written as `text.match(pattern).length` yields 1 (or 2) and never trips a threshold.

Correct counting helper:

    const countAll = (source, pattern) =>
      (source.match(new RegExp(pattern.source, pattern.flags + 'g')) || []).length;

Use the `i` flag already present for case-insensitivity; just append `g` for global. This bit the 2026-08-24 wiring: `antithesis_density` and `word_intensity` contract tests initially failed precisely because the patterns had no `/g`; the presence checks (interview, meta-line) passed because they only test `> 0`.

Python mirror equivalent: the Hermes script's `count_antithesis` / `count_aphorisms` use `re.findall`, which already returns all matches — Python does not have this gotcha. Keep the two implementations' thresholds in sync.

# Fast route: Medium generation -> target blog handoff

Use when a target's article must go from topic to LIVE in minutes (the user treats a ~45-minute controller run as a defect), or when wiring the weekly schedule to the fast producer instead of the full stage pipeline.

## Where it lives

The fast route is in the `medium-automation` repo (remote name is `medium-automation` -> `github.com/appDevelopment-tech/medium-automation`; there is NO `origin` remote, so `git push origin` fails there). Pieces:

- `scripts/article_rate_loop.py` — writer generates, a DIFFERENT model rates, loop iterates to a passing rating, then `--publish` hands off. `--publish-only` republishes the newest existing article + review (retries a failed POST without paying for regeneration).
- `scripts/publish_article.py` — builds the contract-v4 payload, POSTs it with a browser-like User-Agent, verifies by live read-back. Flags include `--slug`, `--week`, `--dry-run`, `--force-consumed-week`.
- `scripts/article_evidence.py` — Commons hero selection, disclosure injection, controller-side source re-capture, research-manifest assembly.

Every wire field is IMPORTED from the manager repo's contract modules (`weekly_article_publish_contract`, `weekly_article_review`, `weekly_article_framework`, `weekly_article_commons`). Reimplement none of it — a local copy drifts from the receiver and fails at publish.

## Required input it does NOT produce

The loop consumes a prepared package: `<articles_root>/<slug>/topic.yaml` (slug, target, reader, `live_question`) plus `sources/*.md`. Nothing in the repo generates that package. A scheduled fast run therefore needs the topic/evidence producer (the `discover`/research stage described in SKILL.md) wired ahead of it, per target — that is the standing gap between "the loop publishes" and "the weekly schedule runs it".

## Measured (real publish, verified live)

593s generation (3 writer passes, 3 cross-model rate iterations) + 2.1s publish = about 9.9 min generate->live, against ~45 min for the full controller path. A second POST with the same `run_id` + hash replays idempotently and returns the existing article.

## Pitfalls

- A pinned RATER model can be retired underneath you: the provider answers HTTP 404 telling you the replacement name, and the pin burns iterations instead of failing. Keep the rater name configurable (writer `deepseek-v4-flash`/`deepseek`, rater on the Gemini pro preview with provider `gemini`), and FAIL FAST when a rating is unusable rather than continuing the loop.
- The loop's convergence criterion is the reviewer's `outcome=pass`. The deterministic anti-slop/format gate is a SEPARATE check, so a reviewer-passed article the anti-slop script rejects refuses at publish (`format readiness is not admissible`) and needs a manual revision round. Feed checker findings back to the writer.
- The review of record is the pipeline's own rater output; do not let it be "adjusted" to pass. The hash equality check below is what proves it was honest.

## Proving a fast-route publish (all five, in this order)

1. `curl -s -A 'Mozilla/5.0' <publicUrl>` -> HTTP 200, expected `<title>`, exactly one H1, the hero image on a licensed host with attribution, and the target's required disclosure line if any.
2. `shasum -a 256 <local final article>` equals the published row's `article_sha256` — equal hashes prove the published bytes ARE the reviewed bytes.
3. The review artifact's declared hash is that same hash, with `outcome: pass` and no blockers.
4. The blog index's newest card carries `data-week-start` for the week you claimed (the receiver's table is the authority — see SKILL.md Verification).
5. Replay the POST with the same run id: it must be idempotent, not a duplicate card.

## Running it on the weekly runner host

- The runner host's copy of `medium-automation` may not be a git clone at all (just a synced stub with the old loop + a verify script), so `git pull` there fails and the code must be cloned or synced in explicitly.
- Its python environment must supply what the route imports: YAML, an HTTP client and a model client are usually present; a source-capture library and its browser are often NOT, so source re-capture needs either an install or a clearly-warned degrade path — never silent weaker evidence.
- The runner host typically has NO wrangler; the receiver-table checks (D1) run from the control Mac, which is also where the contract modules live in a current checkout. A GitHub Actions run gets a fresh checkout of the manager repo in its workspace, which is enough for the imports even when the host's own clone is stale.
- Confirm the provider keys the route needs exist on the runner BEFORE scheduling it: the controller's stage models and the fast route's rater can use different providers, and a missing rater key only surfaces at run time.

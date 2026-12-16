# Pipeline latency: profile and streamline wall-clock

The user's bar for this pipeline is MINUTES, not the ~45 minutes a full serial run takes. Profile before optimizing; then cut SEQUENTIAL model calls and parallelize independent I/O. Never fire another full pipeline run just to re-test — that is the looping the user calls out.

## Measure first

Per-stage durations: read the run package's artifact mtimes on the runner.

    ssh mini 'd=$(ls -dt ~/Desktop/Projects/social-poster/data/article-approval/<target>/* | head -1); ls -lT "$d" "$d/evals" | grep -E "\.(md|yaml|json)$" | awk "{print \$6,\$7,\$8,\$9,\$NF}" | sort -k4'

Artifacts land in stage order (`run.yaml` -> `research-attempt-N`/`source-manifest.yaml` -> `brief.yaml` -> `article-raw-vN.md` -> `article-vN.md` -> `evals/*`), so consecutive mtimes give each stage's wall-clock. Typical shape of one run:

    intake     ~3 min   (writes run.yaml)
    research   ~7 min   (includes a recovery retry)
    strategy   ~4 min   (small YAML output)
    draft      ~7 min   (writer)
    review     + each revise = another writer call + re-review

Fixed overhead vs model latency: time a TRIVIAL call on the runner.

    hermes -z "Reply with exactly: OK" --ignore-user-config -t ""
    # ~17s for a trivial prompt -> process start + agent init, paid on EVERY stage.
    # Anything above that is model output latency.

The controller makes ~12 `subprocess.run` calls per run: the 6 agent stages plus the deterministic checkers (formatter, anti-slop), the scrapling captures, and every retry/revision. Every stage is a blocking subprocess with no concurrency and no streaming (`capture_output=True`).

## What is serial (and can be improved)

1. Stages run one at a time (`for stage in ARTICLE_STAGES` -> blocking `subprocess.run`). Research->strategy->draft->review genuinely chain, but `intake` and `finalize` gate nothing.
2. Research source captures: `weekly_article_research.py` loops `for url in selected_urls`, one scrapling subprocess per URL — independent fetches, parallelizable.
3. The licensed-hero fetch ran serially AFTER the draft returned — prefetch it in a worker thread while the writer runs and join it in the draft block.
4. Every stage uses the slow default model at default reasoning.
5. Revisions are serial; each costs a full writer call plus re-review. A strict reviewer re-finding one class of issue is the blow-up (see the editorial-convergence rule in SKILL.md).
6. No streaming: the caller waits for the whole response.

## Ranked levers (expected savings per run)

| Lever | Saving | Cost / risk |
|---|---|---|
| Drop `intake` + `finalize` as model calls (controller writes those artifacts deterministically) | -7 to -10 min | the suite pins the stage list; update that assertion in the same change |
| Fold `strategy` into the draft prompt | ~-4 min | draft quality depends on the folded strategy |
| Pin a fast model + low `--reasoning` for the mechanical stages | model-dependent, large | paid-model change: confirm with the user first; probe the candidate model's OUTPUT LENGTH first (see Pitfalls) |
| Gate the quality-correction writer re-run to REAL checker failures | ~-8 min | it is a second full writer pass; skip it when no checker failed |
| Run the prose stages (strategy/draft/review) on the fast model | ~-10 min | draft quality is the risk: try one target first; keep RESEARCH on the strong model (fast returns a blocked/invalid manifest) |
| Parallelize research captures | -1 to -2 min | keep record order (`ThreadPoolExecutor.map` preserves it) |
| Prefetch the hero concurrently | seconds to a minute | none |

Ceiling: N sequential agent calls at 3-7 min each cannot total 5 min. Hitting minutes requires cutting the CALL COUNT and the PER-CALL latency (faster model, shorter article), not I/O parallelism alone. Say that plainly instead of promising a number you cannot hit.

## Where the time goes AFTER the first streamlining pass

Dropping `intake`/`finalize` as model calls and pinning the fast tier for the mechanical stages removes fixed overhead and shortens those stages sharply, but the run does NOT reach minutes: the critical path MOVES to the strong-model prose stages. Measured on one real streamlined run:

    research first attempt    46s    (was ~2.5 min, fast model)
    research validated       ~6 min  (the recovery cycle still adds ~5 min)
    strategy                  65s    (was ~4 min, fast model)
    draft                    ~7 min  (strong model)
    quality correction       ~8.5 min (a SECOND full writer pass, strong model)
    review                   pending

So the next levers, in order: (1) gate the quality-correction writer re-run so it fires ONLY when a deterministic checker actually failed — on a run whose formatter already passes it is pure cost; (2) put the prose stages on the fast model (see tier assignment below); (3) remove the research-recovery cycle by fixing the first-manifest validation gap instead of paying a ~5 min retry.

### Tier assignment: research is STRONG, prose is fast
A flash model is fine for the prose/mechanical stages but NOT for research. Measured on a second-pass run with the fast tier on strategy/draft/review:

    research attempt 1 (strong)   2.5 min
    research validated            7.5 min total (recovery cycle)
    strategy (fast)                43s   (was ~4 min)
    draft (fast)                   68s   (was ~7 min)
    quality correction            ~7.4 min  <-- still strong: see the call-site pitfall
    review (fast)                 ~2 min

Putting research on the fast model FAILED: it returned a manifest with `status: blocked` plus a YAML colon-space parse error, and the run aborted at `research blocked before drafting`. Research is the evidence base; a weak manifest is not recoverable downstream. So: research = strong; strategy/draft/review = fast.

### After pinning EVERY call site, research + its recovery cycle is the bottleneck
With the tier pin passed at every `build_hermes_command` site (main loop, recovery/revision, quality-correction, policy-correction, writer retry, reviewer), the prose stages collapse and the critical path MOVES to research:

    research attempt 1 (strong)   ~3.8 min
    research recovery             +~5 min   <-- dominant remaining cost
    quality correction / revision / review   now fast; no longer multi-minute

Measured on a COMPLETED real publish run (fast prose tier, research on strong), 28.2 min end to end:

    research attempt 1 (strong)     2.5 min
    research validated (+recovery)  7.1 min total   <-- the recovery pass roughly doubles it
    strategy                          42s
    draft                             56s
    review 1                         2.2 min  -> verdict: revise
    review 2 (after revision 1)      8.3 min  -> another revision, then publish
    publish + post-publication tail   ~9 min
    TOTAL                            28.2 min  (3 drafts: v1 -> v2 -> v3)

The tier work landed: strategy 42s, draft 56s, first review 2.2 min — those four used to consume ~15 min alone. The critical path is now STRUCTURAL, not model speed. Levers, re-ranked:

1. The REVISION LOOP is dominant — two revise rounds, each a full writer call plus a full re-review (round 2 alone 8.3 min). Cap the revision count, and make a re-review check only the findings that changed instead of re-reviewing the whole article from scratch.
2. The research-recovery cycle (~5 min) — fix the first-manifest validation gap instead of paying the retry; the recovery pass roughly doubles the stage that is already longest.
3. The post-publication tail (~9 min).

A mid-tier model for research ONLY is still worth probing — a weak manifest is unrecoverable, so never drop research to the flash tier.

Do not report a total you did not measure. If you stop a run early, say where it was; when it completes, report the measured wall-clock and which levers remain.

## Pitfalls

- Grep the test tree for a stage id / instruction substring BEFORE editing a stage or its instruction: the suite asserts the exact stage order (`["intake", "research", "strategy", "draft", "review", "finalize"]`) and matches prompt fragments, so a stage change breaks tests you did not run.
- Pinning the fast tier at ONE call site is not enough. The stage runner builds its own `build_hermes_command(...)` at SEVERAL sites (the main `for stage in ARTICLE_STAGES` loop, the recovery/revision loop, the quality-correction writer pass, and the missing-H1 writer retry). Pinning only the main loop leaves the others on the default (strong) model, so a "streamlined" run still spends minutes in the correction/revision passes — measured ~7.4 min for the quality correction while the same-model draft took 68s. Grep for every `build_hermes_command(` call site and pass the tier pin at each (or centralize the pin so a stage's tier is read at build time).
- When you remove a stage, also fix the state literals keyed to it: the initial `state.json` `status`/`current_stage`, and any `"<status>" if stage_id == "<stage>" else ...` line, silently keep the old stage name or never reach the terminal status.
- Time long commands with a python `time.time()` wrapper, not `timeout`/`gtimeout` — GNU `timeout` is absent on the macOS runner.
- Prefetching does not remove a stage's model latency; it only removes the I/O wait. Do not report a prefetch as a pipeline speedup it cannot deliver.
- Probe a candidate fast model's OUTPUT LENGTH before adopting it: a flash model can return the literal `Response truncated due to output length limit` instead of a multi-KB artifact (the research manifest), which then fails validation as `... must be a mapping`. Test with a long-output request (`-z "Write 40 lines, each starting LINE01..."`) and pick a model that returns the whole thing (`deepseek-v4-flash` handled it where `gemini-3-flash-preview` truncated).
- Removing a stage from `ARTICLE_STAGES` is NOT enough. `finalize` is also re-invoked inside the recovery path via `next(stage for stage in ARTICLE_STAGES if stage["id"] == "finalize")`, which raises `StopIteration` once it is gone. Grep for `stage["id"] == "<stage>"` and `"<stage>"` across the controller BEFORE removing a stage, and replace each call site with the deterministic writer.
- Measure generation WITHOUT publishing with `--prepare-only`: the duplicate guard `find_existing_weekly_article` is only called when `not prepare_only`, so `--prepare-only` skips BOTH the week guard and the publish. That gives a clean pure-generation timing run that adds no article — use it instead of a date hack or a live publish.
- Run a direct measurement from the RUNNER checkout, not the project checkout on the mini: `~/.github-actions/<runner>/_work/<repo>/<repo>` is refreshed by GitHub Actions and holds the latest pushed commit, while the mini's `~/Desktop/Projects/<repo>` is stale and its `git pull` can fail without credentials. Run the controller from the runner checkout, or `scp` the changed file into it.
- A publish run can report `published: true` AND exit non-zero with `status: post_publication_recovery`. The exit code is NOT the publication signal — confirm with the target's live blog index plus a 200/title read-back on the `public_url`.
- The week guard keys on the requested ISO week, so a test fixture published this week permanently blocks a real run for that week. You usually CANNOT delete it: the wrangler OAuth token may carry only `account (read)`, and `wrangler d1 execute --remote` then fails as account-not-authorized. Do not burn the session fighting D1 access — run the real pipeline with `--date <YYYY-MM-DD>` in a FREE ISO week, then tell the user which week you used and that the fixture still occupies the current week (so the next scheduled run for it will short-circuit).

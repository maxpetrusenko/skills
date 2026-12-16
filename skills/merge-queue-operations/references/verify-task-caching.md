# Verify-task caching: what survives a fresh job and what does not

Scope: making `unit / typecheck / lint / build` cheaper inside the landing lane. The sibling
reference `lane-work-deduplication.md` covers the other axis — reusing the compiled ARTIFACT by
tree. This file covers reusing TASK RESULTS, and the benchmark method that decides whether either
one is real.

## The three options, ranked by what they cost

1. **Add nothing; use the identity + proof pair.** Reuse the image by tree identity, and skip the
   verify when a recorded proof says this exact tree was already graded. Cheap, no new key, no new
   trust layer, and it composes with the concurrency semantics in the SKILL's rules 7 and 25.
2. **First-party incremental flags.** `eslint --cache`, `tsc --tsBuildInfoFile`, the bundler's own
   cache directory. Flags only — but they must survive the JOB boundary to be worth anything.
3. **An engine result cache** (Turborepo/Nx wrapped around the four tasks). Rejected in review for
   this repo class; see "Wrap traps" below before proposing it again.

Decision rule: a **>=30% cut ACROSS JOBS**, with the same commands, the same gates and the same
trust boundary. A same-job-only win does not count — every CI job gets a fresh workspace, so the
warm state that produced the win does not exist where the task actually runs.

## Measured on the real builder pool

6 vCPU, load 3.0-10.6 during the bench, so absolute values are upper bounds and the deltas are the
signal.

| task | cold | same job, warm | ACROSS JOBS | verdict |
|---|---|---|---|---|
| eslint 9 (`--cache`) | 56.3-64.7 s | 7.8-10.2 s (84-86%) | 49.8-55.0 s (0-2%) | no |
| tsc 6 (`--noEmit --tsBuildInfoFile`; `incremental: true` already in tsconfig) | 38.1-41.4 s | 11.8-20.0 s (47-71%) | 44.3 s (slower than cold) | no |
| next build (`.next/cache`) | 139-168 s | 112-140 s (9-33%, noise) | n/a — workspace-local | no |

Mechanisms, so the result is not mistaken for a broken cache:

* The caches demonstrably work — the second consecutive run in one job is fast. What fails is the
  job boundary: a fresh checkout plus a fresh install changes the metadata the cache validates
  against, so entries are not transferable.
* tsc's incremental mode pays only for a repeat on an UNCHANGED tree inside one job, and a single
  edit in a widely imported module re-checks enough of the graph to erase the win. The unchanged-tree
  case is exactly the case a proof-based skip already removes end to end.
* `.next/cache` lives in the workspace. Persisting it means copying it out and back — bespoke
  machinery, not a flag, and out of scope for a "first-party cache" brief.

Footprint, for the pruning argument: the whole persistent cache directory was **2.7 MB** (two eslint
caches and one tsbuildinfo), bounded and needing no pruning policy. An engine result cache stores
task OUTPUTS (`.next` archives) and grows without bound.

## Soundness probe for a cached linter — do this before trusting any warm number

Make the edit SAME-SIZE (bytes change, length does not) and read the RETURN CODE, not the timing:
`1` = the file was re-linted (correct), `0` = it was wrongly skipped (unsound).

```
cp lib/nav.ts /tmp/nav.orig; BEFORE=$(wc -c < lib/nav.ts)
sed -i '0,/export/s//exporr/' lib/nav.ts    # same length, now a syntax error
pnpm exec eslint . --cache --cache-location "$C"; echo "rc=$?"   # expect 1
pnpm exec eslint .; echo "rc=$?"                                  # ground truth, expect 1
cp /tmp/nav.orig lib/nav.ts
```

Note the asymmetry: in CI a metadata/mtime-keyed cache is MISSED rather than fooled, because a fresh
checkout always has fresh mtimes. So this probe proves the linter still re-checks changed files,
while only the cross-run measurement proves the cache is used at all. A cache whose key includes
workspace-resolved state (resolved config, installed package metadata) misses cross-run for a reason
that no flag fixes — report that as the mechanism rather than claiming the cache is simply slow.

## Benchmark workflow shape (branch-only; the production workflow untouched)

* `on: push: branches: [<bench branch>]` plus `workflow_dispatch`. A workflow added on a branch runs
  from the pushed ref, so it proves the mechanism without touching the workflow the required check
  depends on — and a `pull_request` run uses the BASE copy of a workflow, so a PR cannot change its
  own checks.
* Cold reference on its own throwaway path (`CACHE_HOME/cold-$$`); the persistent path is never
  deleted by a measurement.
* Label the first run against an already-populated cache distinctly (`XRUN_*` style) so no reader can
  mistake it for same-job warm.
* `set +e`; capture and print `$?` per probe; print versions, `nproc` and load; time with
  `date +%s%3N` deltas and emit machine-greppable lines (`BENCH <label> <ms> load=<n>`), then read
  them back with the job-log API (`grep -a BENCH`) rather than the web UI.
* Keep probes in the repo's own shell (sed/printf). A probe in another runtime can abort the step and
  take the rest of the run's measurements with it.
* Re-run the same workflow to get the cross-run case: the second run's first persistent measurement
  IS the across-jobs number, and that is the number the decision rule uses.

## Wrap traps: why an engine cache over the verify block was rejected

* Replacing the verify job's `run:` lines drops the per-step `if: steps.<proof>.outputs.skip != 'true'`
  conditions the proof-based skip depends on. On a proof hit the wrapped tasks then run
  unconditionally while the job summary still prints `Verify SKIPPED` — the skip stops being
  proof-gated and the summary misreports what ran.
* A CI-contract test that greps the job for literal command strings (`pnpm test:unit`,
  `pnpm typecheck`, `pnpm lint`, `pnpm build`) fails on a wrapped invocation, which turns the required
  check red and stops every candidate verify. Wrapping must therefore happen INSIDE those scripts, or
  the literal invocations must survive.
* An engine key that ignores env vars and framework-inferred inputs cannot express the workflow,
  age and actor gates a proof already enforces. A cache hit is a REPLAY of a verdict; a proof is an
  assertion about the same tree. Do not let one silently stand in for the other.

## Where a persistent first-party cache may live, if one ever measures as a win

One path on the runner's persistent home (the same place the pnpm store already lives), namespaced
per job class so two concurrent jobs cannot write the same file. State the worst case of a
concurrent or partial write honestly — a rebuild, or a lost cache update, never a wrong verdict —
rather than pretending the race does not exist. Prefer the shape that needs no new pruning policy.

## Collector: the numbers a landing-lane report needs

`scripts/collect_landing_metrics.py` implements this table and appends to a JSON store.

| metric | source |
|---|---|
| identical-tree rate | `commits?sha=<trunk>&per_page=100` -> 2-parent merges; for each, fetch the SECOND parent's commit and compare `.commit.tree.sha` with the merge's tree |
| PR-head verify duration | PR verification runs; the verify job's `started_at` -> `completed_at` |
| candidate verify duration | build/push runs whose `head_branch` carries the queue's candidate prefix |
| trunk verify + skip share | build/push runs on trunk; a heavy step with conclusion `skipped` is the proof-skip path |
| step times | each job's `steps[].started_at/completed_at`, filtered to steps that actually ran |
| flake retry rate | `run_attempt > 1` across the class's runs |

Report sample sizes per class, not just medians: the candidate class is usually the smallest because
the lane is young, and the identical-tree rate over trunk merges is what bounds the whole design.
Re-derive the aggregates from the store in code — never from memory or from an earlier report.

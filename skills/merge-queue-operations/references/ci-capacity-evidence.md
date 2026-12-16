# Producing the numbers a landing-lane proposal needs

Measure first, then design. Every recipe here is read-only.

## Queue depth without an authenticated `gh`

`gh` may be unauthenticated or unscopeable in the session; do not let that end the measurement. Every PR ever opened has a `refs/pull/<n>/head` ref, so list them from git and subtract the ones already in trunk:

```sh
git ls-remote origin 'refs/pull/*/head' | awk '{print $2"\t"$1}' | sed 's#refs/pull/##; s#/head##' | sort -n > /tmp/prheads.tsv
wc -l < /tmp/prheads.tsv                       # every PR ref, open and closed
# heads NOT contained in trunk = landing backlog (an UPPER BOUND: closed-unmerged PRs count too)
while read -r n sha; do git merge-base --is-ancestor "$sha" origin/main 2>/dev/null || echo "$n"; done < /tmp/prheads.tsv | wc -l
```

The merge-base test also works for individual branches (`git branch -r --contains <sha>`). Report the result as an upper bound, and say the exact-open count needs a token.

## How far live is behind trunk

Compare the DEPLOYED artifact's commit against trunk rather than trusting a green workflow:

```sh
# the deployed image tag carries the commit sha (docker ps on the app host)
git rev-list --count <deployed-sha>..origin/main          # commits trunk is ahead of production
git log -1 --format='%h %ci %s' origin/main
git show -s --format=%ci <deployed-sha>
```

A handful of commits of lag with no failed run in between is normal coalescing, not a stuck queue — check whether a deploy run is in flight before calling it a backlog.

## Self-hosted runner job history off the runner's own diag logs

No API token needed, and it distinguishes "queued" from "never started": each runner writes `_diag/Runner_*.log` with a line per job start and per completion, including `Canceled`.

```sh
ssh <builder> 'for w in <runner-prefix>-*; do f=$(ls -t /opt/actions-runner/$w/_diag/Runner_*.log 2>/dev/null | head -1); echo "### $w $f"; grep -aE "Running job:|completed with result" "$f" | tail -12; done'
```

Read it for three things: (a) real per-job durations per class — gate, build, deploy and each heavy suite differ by an order of magnitude, and that gap is the whole argument for isolating them; (b) a `Canceled` immediately followed by the same job name on another runner = a superseded run, i.e. discarded work you can quote; (c) a job that never appears in ANY log never reached a runner (capacity, labels, or a dead runner), which is a different fix from a slow job. What a runner log cannot tell you is WHY a job was slow — check whether the box was oversubscribed at that moment (`uptime`, `ps -eo pcpu,pmem,etimes,comm --sort=-pcpu`) before blaming the job.

Also worth reading when the queue feels stuck: `nproc`, `free -m`, `uptime` (load), and which runner units are active — a busy pool with a rising load average is a capacity answer, an idle pool with a deep queue is a scheduling/label answer.

## Parsing the job stream without inventing phantom durations

Pairing each `Running job:` to the NEXT `completed with result:` of the same job name invents multi-hour durations and hands you a spectacular false bottleneck. A runner process runs ONE job at a time, so a start line while a job is already open means the earlier job was abandoned (runner restart, session refresh, lost worker). Encode that invariant:

- one `open_job` per runner; on a start while `open_job` is set, count an abandoned start and REPLACE it — never close it with a later completion;
- accept a completion only when its name matches `open_job`; anything else is an orphan and is discarded;
- report abandoned starts as their own count: they are real waste (a job that died mid-flight produced nothing) but their duration is unknown, so never add them to totals as if they ran.

Then PROVE overlap before believing any long duration: for each suspicious window, list the other jobs on the SAME runner whose intervals fall inside it. If dozens of jobs ran inside a claimed 20-hour job, the claim is a parsing artifact — stop and fix the parser. This is the check a second opinion cannot do for you; an upstream bug report about wedged runners corroborates the mechanism, not your measurement.

## The capacity arithmetic that decides the design

Build a per-class table (n, ok/fail/canceled, red %, median, p90, max) for every job name, then:

- **Lane utilization** `ρ = ready PRs/hour × gate minutes / 60`. Ready-PR arrivals proxy from trunk merges: `git log --first-parent --merges --since="8 days ago" --pretty=%ad --date=short origin/main | sort | uniq -c`. Batching only pays near ρ ≈ 1; at ρ ≈ 0.05 it is pure downside, since `P(batch of N green) = (1 - red_rate)^N` and every red batch pays bisect.
- **P(all runners busy)** from a minute-resolution occupancy sweep across the log window, plus, while all are busy, the time until the first one frees (median/p90/max). That pair is your queue-wait bound with no token needed — quote it instead of guessing at `created_at` timings.
- **Contention inflation**: bucket gate durations by how many heavy suites overlapped in time. If the median barely moves (a minute or two), isolation is a WASTE fix, not a throughput fix, and you must say so rather than selling it as the lever.
- **Idle share**: minutes with zero active jobs. It either kills the "we are capacity-starved" story or confirms it, and it is the cheapest sanity check on every other number.

## Disk and cache audit on a self-hosted CI box

Job minutes are not the only way a pool dies:

```sh
df -h /; docker system df; du -sh /opt/actions-runner/*/_work 2>/dev/null; du -sh /home/*/.cache /home/*/.npm 2>/dev/null
```

BuildKit cache is the usual offender (tens of GB, nearly all reclaimable from image builds that ran days ago); `docker builder prune -af --filter until=168h` is safe to cron weekly. Check the DEPLOY host too: dangling images plus 100%-consumed swap there is how an OOM during a build takes production down. Runner caches (`~/.cache/ms-playwright`, pnpm store, `.npm`) belong to the UNIX USER, not to each runner service — count them once, not once per runner.

## Reading the concurrency design out of a workflow

Grep before claiming a pipeline wastes or preserves work:

```sh
git show origin/main:.github/workflows/<wf>.yml | grep -nE '^  [a-z-]+:|needs:|concurrency:|cancel-in-progress:|runs-on:|timeout-minutes:' -A2
```

Rules of reading: a workflow-level `concurrency:` with `cancel-in-progress: true` cancels the RUN and therefore its jobs, and a job-level group does NOT shield a job from that; a deploy job is safe only when it carries its own group with `cancel-in-progress: false`; `needs:` is what makes a gate a gate, so a green job in the same file proves nothing unless the deploy depends on it; and a header comment can describe a design the steps no longer implement, so confirm every claim against the `run:` blocks.

## Trigger manifests and path lists

When a repo deep-equals one `paths:` list across several workflows (a contract test over a manifest file), any landing-lane workflow you add must join that contract rather than invent its own list — read the contract test to learn the exact parse rules (identical entries, same order, one contiguous block) before editing any trigger. A gap in a path list is a silent deploy gap, not a missing check.

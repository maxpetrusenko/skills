# Periodic gate cadence: change detection, not re-verification

For any timer that re-checks the same set of items on a fixed period: deploy gates, sitemap/SEO
gates, publish lanes, health sweeps. The question it answers is "did the thing I gate change?",
not "is the thing still true?" — re-asking the second every period is what burns the host, the
quota and the user's patience.

## The smell: a skip path that can never fire

The skip condition is usually written as *"skip when the artefact fingerprint is unchanged AND
the item was green at its last run"*. It reads as correct and it is unsatisfiable whenever the
gate's own rule is freshness-dated — e.g. step 2 asserts the **deployed** sitemap carries
**today's** `lastmod`. An item that has not shipped today can never be green today, so the
conjunction is false on every tick: the sweep re-runs the full chain (checkout, build, live
crawl, GSC/IndexNow writes) for the whole estate every period forever. Symptoms: a five-minute
timer occupying minutes of CPU, load average climbing on the host, an alert unit firing on every
run, and a user asking "why is this running when we deployed nothing?".

## The fix: fingerprint the artefact, skip unless it moved

State per item — this is the gate's memory, and it lives outside git:

    {
      "fingerprint":   "<hash of the DEPLOYED artefact's bytes>",
      "last_run_utc":  "...",
      "last_outcome":  "green" | "red",
      "clears_on":     "deploy" | "retry",
      "retry_after_utc": "..."        # set only when clears_on == retry
    }

Hash the artefact the gate actually reads (the served `sitemap.xml`, the published bundle),
never the local git tree: "deployed" is the question being asked.

Decision, in order, per item:

1. no state → RUN (first sight).
2. current fingerprint ≠ recorded → RUN (something shipped).
3. `clears_on == deploy` → SKIP, always. Only a deploy clears it, and (2) will catch that deploy.
4. `clears_on == retry` and now ≥ `retry_after_utc` → RUN.
5. otherwise → SKIP.

Log one reason line per item on every run, skipped or not ("deployed sitemap unchanged since the
12:05 deploy — skip"). A sweep that prints nothing when it does nothing is indistinguishable
from a dead timer.

## Verification recipe

1. **Offline decision table.** Import the script as a module (`importlib.util.spec_from_file_location`)
   and monkeypatch its fetch / state-load / run-item functions; then one case per row: no state;
   unchanged + green; fingerprint changed; unchanged + deploy-clearable red; unchanged + retryable
   red inside the window; outside the window; two items with different rows; all-skip. No network,
   deterministic, runs in a second.
2. **Hash both copies** of the script (repo vs host) before and after the transfer.
3. **Quiet-path run.** Run the script directly, not through the unit — `sudo /srv/<lane>/bin/<script> --auto` —
   so the unit's `OnFailure=` alert cannot fire while you are testing. Expect all-skip, seconds, exit 0.
4. **Trigger proof.** Snapshot the state file, poison ONE item's recorded fingerprint, run again:
   expect exactly that item to run and everything else to skip. Restore the snapshot immediately —
   the state feeds the alert dedupe key, so a left-behind test value shifts the key and either
   fires a spurious alert or silences the next real one.
5. **Real path once.** `systemctl start <lane>.service`, then read the journal for the unit's exit
   status and for any line from the `OnFailure=` alert unit. Exit 0 with no alert-unit line is the
   proof the quiet path is quiet.
6. **Report the cost.** Elapsed time for the all-skip run and for the worst case (everything red).
   "A full-estate sweep takes as long as the timer's whole period" is a finding the user needs,
   not something to let them discover by watching load.

## Pitfalls

- **Resetting or deleting the state file makes every item look new** — one full sweep and one round
  of alerts per item. If the schema changes, migrate it; do not "clean" it.
- **Single-item flags do not protect a sweep.** Flags like `--no-gsc --no-indexnow` typically only
  exist for the single-item path; in sweep mode the only thing protecting external writes is the
  chain's own fail-closed ordering (assert the artefact before pinging anything outward).
- **A deploy-clearable red is not "broken" and must not be reported as a defect.** Say which of the
  two you have — a periodic re-check of a real red state, or a wiring bug — before changing
  anything, and quote the gate's own rule from its source rather than inferring it from the alert text.

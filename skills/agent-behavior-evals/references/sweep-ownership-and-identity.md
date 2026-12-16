# Sweep ownership and record identity

Depth for two rules in SKILL.md: own the evidence, and compute the live identity with the writer's own
call. Everything here is about the harness being unable to lie about what it measured.

## The three ways a sweep leaks evidence

1. **Stale chain.** A parent is killed; its children keep running with their own PIDs alive, and their
   records land in the results directory attributed to nothing. "Is my process alive?" answers yes.
2. **Superseded sweep.** A second sweep starts while the first is still writing. Both emit records for
   the same eval/arm/run index, and the run index alone cannot tell them apart.
3. **Orphaned child.** A child survives long enough to start work AFTER ownership moved, so it begins a
   run against a fixture or grader the current sweep no longer owns.

## Lease design

Two files, both outside the results directory:

- `evals/SWEEP-LEASE.json` — `{sweep_id, owner_pid, owner_host, started_at, commit, code_fingerprint,
  plan}`. Names the sweep that owns results right now.
- `evals/.sweep.lock` — held open with `fcntl.flock(fd, LOCK_EX | LOCK_NB)` for the whole life of the
  owning process.

The flock is the ownership primitive, and the reason is kernel semantics: the lock is released when the
holder dies, SIGKILL included. So one probe answers the only question that matters:

```python
def verify(sweep_id):
    lease = current()                       # read SWEEP-LEASE.json
    if not lease:               return False, "no lease: this run did not come from a live sweep"
    if lease["sweep_id"] != sweep_id:
        return False, f"lease is held by {lease['sweep_id']}, not {sweep_id} (superseded)"
    fd = os.open(LOCK, os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return True, f"owned by live sweep {sweep_id}"   # cannot take it: owner alive
    else:
        fcntl.flock(fd, fcntl.LOCK_UN)
        return False, "the lease lock is unheld: this run no longer owns the evidence"
    finally:
        os.close(fd)
```

Both halves are load-bearing. The lease id alone misses the orphan whose parent died; the flock alone
cannot tell which of two sweeps the live owner is.

## Placement and invalidation

- **Re-check before every side effect, separately.** Once before invoking the runtime, once again
  before writing the record. A single check at startup passes the stale-chain test for free and catches
  nothing in production.
- **Refuse without side effects.** On failure: print why, exit non-zero, discard the finished run's
  result rather than attributing it, and write no record. Do not drain telemetry either — draining is
  an effect on shared state.
- **One launcher, no shell chains.** A `for ... ; do runner; done` chain in a shell cannot be killed
  cleanly and cannot carry a lease. A Python launcher that takes the lease, runs children serially,
  heartbeats nothing (the flock is the liveness signal) and releases on exit is the shape. Follow the
  launcher with `notify`/background, never a foreground wait.
- **Replacing a sweep invalidates the previous one** because the new sweep rewrites the lease with a new
  id. Killing is then optional: a superseded or orphaned child refuses on its own before it acts.
- **Lease fields are not identity.** The lease names who may run now; the record's own identity fields
  say what it measured. Keep them separate so a legal handover does not rewrite history.

## Record fields that make a record attributable

`sweep_id`, `commit`, `code_fingerprint`, plus the measurement identity the filter checks: fixture hash,
grader digest, prompt hash, treatment hash, runtime, arm, run index, part. A record missing any of
these cannot be pooled with one that has them.

**Treatment hash for the vanilla arm is the hash of NOTHING** (e.g. `e3b0c44298fc1c14`, sha256 of the
empty string). That is a feature: an arm-A record can never share a treatment hash with an arm-B record,
and a tool that sees the two arms' treatment hashes intersect should flag the treatment as not
installed.

## What the fingerprint should cover

`code_fingerprint` answers "is this record from the same evidence-relevant code state as its siblings",
so include only files that can change a RESULT: the runner, the lease/launcher tools, the treatment
compiler, the graders, the fixtures, the prompts, and the lesson/skill/principle sources the treatment
is projected from.

- Do **not** include reporting tools (summarizers, index builders, verdict classifiers). Editing them
  cannot change a grade, and including them means a mid-sweep documentation fix shows up as mixed
  fingerprints — noise that looks exactly like contamination. If it happens anyway, do not merge the
  records silently: name the changed files, show that the enforced identity (fixture, grader, prompt,
  treatment, sweep, commit) is uniform across all records, and say the change is confined to non-grading
  code.
- Do **not** enforce raw commit equality on the filter. Enforced literally, any doc commit voids every
  record; record the commit for traceability, enforce the measurement identity, and report the commit set
  so a reader can see it is one state.

## Self-tests: the three leak scenarios

Use a test-only runtime whose invocation writes a sentinel file, so the proof costs no model tokens.
Then assert THREE things per case, because an exit code alone cannot prove the model was never called:

| Case | Assertion |
| --- | --- |
| A superseded sweep | runner exits non-zero, sentinel ABSENT, records snapshot unchanged |
| B child of a SIGKILLed parent | same three, after killing the holder with SIGKILL |
| C second sweep while one is live | second launch refused; a child of the superseded sweep refused; the child of the live sweep accepted AND its record carries the live sweep id |

Two traps in the tests themselves:

- **Compare snapshots, not set differences.** Record filenames are deterministic (`<runtime>-<arm>-
<part>-<n>.json`), so a re-run overwrites the file it wrote last time and a set difference reports "no
new record" even though the run happened. Snapshot path → (mtime, identity fields) before and after.
- **Eval ids are not directory names.** `E03` may live in `evals/E03_task_decomposition`, so a records
  glob keyed on the id finds nothing and every assertion based on it is vacuous. Resolve id → directory
  and assert the directory exists first.

## Operating notes

- **Check the locks, not the process list.** "Who owns this right now?" is answered by the lease file and
  a non-blocking flock attempt, which is also what the runner itself uses.
- **Finding leftovers by grepping a process list can kill the shell asking the question.** A command
  whose own argv contains the search terms (a script named `run_eval.py`, a pattern listing
  `sweep_lease.py`) matches ITSELF, and `ps | grep ... | xargs kill` takes down the very shell running it.
  Build the pattern at runtime so it cannot match your own command line
  (`PAT=$(printf 'run_e%s' 'val.py')`), or key on the locks instead. Symptom: the command returns exit
  -9 with no output.

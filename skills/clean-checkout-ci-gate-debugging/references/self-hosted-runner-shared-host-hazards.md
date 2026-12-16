# Self-hosted runner fleets: shared-host hazards and gate drift

Applies when CI runs on SELF-HOSTED runners, especially several runner instances on one
machine. Two failure classes both present as "passes locally, fails in CI", and both are
invisible if you only read the job conclusion.

## 1. Several runner instances on one host share `/tmp`

Multiple runner registrations on a single machine (e.g. `/opt/actions-runner/<name-1..N>/`)
are separate working directories but ONE filesystem. Anything written to a fixed `/tmp/...`
path is shared state between concurrent jobs.

Failing shape: a test builds a scratch tree at a hardcoded path and clears it at startup:

```python
SCRATCH = Path(os.environ.get("PROOF_DIR", "/tmp/<name>-proof"))
if SCRATCH.exists():
    shutil.rmtree(SCRATCH)          # run B deletes run A's tree here
SCRATCH.mkdir(parents=True)
```

Two runs overlap (a branch push and the merge that follows it seconds later is enough),
run B wipes run A's tree mid-test, and run A dies with `FileNotFoundError` on a file it
created seconds earlier.

Fix — unique per process, with the env override preserved so a human can still pin a path:

```python
SCRATCH = Path(os.environ.get("PROOF_DIR") or tempfile.mkdtemp(prefix="<name>-proof-"))
```

Cleanup via `shutil.rmtree(SCRATCH, ignore_errors=True)` still works and leaves nothing behind.

Same class, lower blast radius: workflow steps writing reports to fixed paths
(`--json /tmp/<step>-report.json`, `REPORT_PATH=/tmp/<name>.json`). Two overlapping runs of the
same workflow cross-contaminate their artifacts. Pin them to `$RUNNER_TEMP` — it is per runner
instance, so concurrent jobs cannot collide:

```yaml
run: python3 tool.py --json "$RUNNER_TEMP/report.json"     # shell steps
env:
  REPORT_PATH: ${{ runner.temp }}/report.json              # env blocks
with:
  path: ${{ runner.temp }}/report.json                     # upload-artifact
```

Grep for leftovers when auditing: `grep -rn -E '/tmp/[A-Za-z0-9_.-]+' .github/workflows/`.

## 2. Prove the fix by reproducing the race, not by reasoning about it

Run two instances concurrently against a SHARED scratch dir, then against unique dirs, and
compare exit codes. Any process runner works; keep both alive at once:

```python
pA = subprocess.Popen(["python3", TEST], env={**os.environ, "PROOF_DIR": "/tmp/proof"})
pB = subprocess.Popen(["python3", TEST], env={**os.environ, "PROOF_DIR": "/tmp/proof"})
```

Report it as a controlled before/after: pre-fix both non-zero, post-fix both zero, and no
leftover scratch dirs. That is the evidence that the change fixed a mechanism rather than
coinciding with a green run.

## 3. Gate drift: one rule, two hand-maintained exemption lists

When a rule is enforced twice — a static checker and a rendered/browser test — each copy of
the exemption list drifts independently. The day one side exempts a new case, the other side
starts failing on it.

The damage is not the one failing case. The suite goes red and stays red, so every OTHER test
in it stops reporting. Quantify that before calling it cosmetic: a single unmirrored route hid
hundreds of passing tests, including an entire site-wide regression sweep.

Fix both halves:

1. **One shared source.** Move the list into a module both sides import, so a test file can
   read it without re-registering its own test cases.
2. **A guard that runs the other gate's real code.** Add a flag to the authoritative gate
   (`--print-exemptions`) that emits the list as JSON, and have a test compare against that
   output rather than a copy. The failure message must NAME the unmirrored case, so the fix is
   obvious from the CI log alone.
3. **Negative-control the guard.** Re-introduce the drift, confirm the guard fails by name,
   then restore. A guard you have never watched go red is not yet a guard.
4. **Compare like with like.** Subtract the cases the second gate never walks (a directory the
   browser walker deliberately skips, a private/noindex page) or the guard fails on cases that
   are correct by design.

## 4. Two suites on one host cannot share a hardcoded port

A shared builder runs several jobs at once — a deploy e2e job and a browser job, or two concurrent
runs of the same workflow — so one suite gets the port the other already bound and dies before
running a single assertion:

    Error: http://127.0.0.1:3311/api/status is already used

That is infrastructure, not a failing test: zero assertions ran, so nothing that suite covers was
exercised. Keep the two apart when reporting — "suite did not start" and "suite failed" have
different owners.

Fix — ask the OS for a free port in a step and hand it to the suite through `$GITHUB_ENV`:

```yaml
- name: Choose a port for this suite
  run: |
    P=$(node -e "const s=require('net').createServer();s.listen(0,()=>{console.log(s.address().port);s.close()})")
    echo "PLAYWRIGHT_PORT=$P" >> "$GITHUB_ENV"
```

- **Never compute that port with a GitHub expression.** `env: PLAYWRIGHT_PORT: ${{ 5000 + (github.run_id % 90) }}`
  made the workflow stop loading — GitHub rejected the file and the run appeared named after the file
  PATH with **zero jobs**. An OS-assigned free port cannot collide with a running server by
  construction; an arithmetic guess can.
- **Assert the workflow LOADED after every workflow edit**, before reading anything into its result:
  `gh run view <id> --json jobs --jq '.jobs | length'` must be > 0, and a run whose name is a file path
  means the YAML is invalid. A job that never loads looks exactly like a job that is still queued.
- **A `run:` value that STARTS with a quote is a YAML syntax error, not a shell problem.** Writing
  `run: "$PYBIN" -c "import tomllib..."` makes YAML read `"$PYBIN"` as a finished double-quoted scalar and choke on
  the remainder, so the file is rejected and the run is named after the file path with zero jobs — the shape above.
  Every command that begins with an interpolated variable goes in a block scalar (`run: |` with the line indented
  under it) or in a single-quoted scalar. Validate before pushing, with the YAML parser itself rather than a grep:
  `ruby -ryaml -e 'd=YAML.load_file(ARGV[0]); d["jobs"].each{|k,j| puts "#{k} #{j["runs-on"].inspect}"}' <file>`,
  plus `bash -n` on each `run:` body you extracted.
- **Audit for hosted runners when the account's Actions minutes are blocked.**
  `grep -rn -E '(ubuntu|macos|windows)-latest' .github/workflows/` — every such job dies in seconds with
  a billing message, so a pipeline can be dead for weeks without a single red anyone notices: a release
  and a rollback workflow had never run at all. Move them onto the fleet's own label set
  (`runs-on: [self-hosted, linux, x86_64, <builder>]`) and confirm the job actually starts.
  - **Prove it on `origin/main`, not in your working tree.** A local checkout can sit hundreds of commits behind
    while its workflows still look authoritative: `git grep -n 'runs-on:' origin/main -- .github/workflows`
    shows every committed job's labels, and a tree whose only remaining `ubuntu-latest` hits are comments is
    fleet-only. Then name the machine that ran each job rather than asserting the fleet was used:
    `gh api /repos/<owner>/<repo>/actions/runs/<id>/jobs --jq '.jobs[] | "\(.name) | \(.status)/\(.conclusion) | \(.runner_name)"'`,
    and list the fleet with `gh api /repos/<owner>/<repo>/actions/runners --jq '.runners[] | "\(.name) | \(.status) | busy=\(.busy)"'`.
    A run queued while several runners report `busy=true` is itself the evidence that work executes on the
    fleet: the same fact answers "are we really using our own builders" and "why is this deploy waiting".
- **A CI-only push that triggers a full production deploy churns the surface the gates grade.**
  Overlapping deploys are the common cause of a live gate that goes red once and green on re-run.

## 5. A deploy on one host takes the co-tenant runner down mid-suite

Signals, not assertions — the log ends with

    ##[error]The runner has received a shutdown signal. This can happen when the runner service
    is stopped, or a manually started runner is stopping ...
    ##[error]The operation was canceled.

after either a long stretch of passing cases (`✓ 119 ...`) or a clean compile, and there is no assertion error
and no type error anywhere. The job is marked `failure`/`cancelled` although nothing it tested failed.

Where the deploy and the long suites share a host — an image build, a Coolify swap, a container replacement
on the machine that also runs the runner service — this is a normal way for a suite to die, and it lands
precisely in the jobs declared report-only. The symptom is therefore "the reports keep failing" while the code
is fine, and the wrong fix (chasing a test) costs hours.

Diagnose: read the job's own log with `gh api /repos/<owner>/<repo>/actions/jobs/<id>/logs` (the `--log-failed`
view can come back empty), and check the host's container uptime for a swap inside that window
(`ssh <host> "sudo docker ps --format '{{.Image}} {{.Status}}'"`). Then re-run to get a real verdict.

Structural fixes, both cheap: give the deploy and the long suites different runner registrations (or different
hosts), and make the deploy wait for suites already in flight instead of stopping the service under them.
Until that exists, never report a shutdown-cancelled job as a test failure, and never change code for it.

## 6. Routing jobs onto the fleet: persistent workspace, the missing Python, and the only runner

When jobs move from hosted runners to the fleet (the audit in section 4), three things hosted runners hid
become the failure. Read this before the first dispatch, not after the first red.

- **The workspace persists between runs, so anything not git-cleaned is the PREVIOUS run's state.**
  `actions/checkout` at the repo root cleans it; a job that checks out only into SUBDIRECTORIES
  (`path: manager`, `path: consumers/<repo>`) never cleans the root, so an earlier run's report file is still
  sitting there. With an `if: always()` upload step and `if-no-files-found: error`, a run that dies before
  writing its report publishes the old file as this run's evidence — an artifact that looks like proof and
  proves nothing. `rm -f <report>` as the FIRST step, before any step that can fail. Onboarding a job onto a
  fleet means asking "what does this job assume about the workspace" as well as "what does it assume about
  the toolchain".
- **`actions/setup-python` cannot run as a fleet runner's user, and PATH `python3` is a stub.** On a macOS
  fleet runner it dies with `mkdir: /Users/runner: Permission denied`, while `python3` on PATH is the 3.9 system
  build — short of the `tomllib` (3.11+) that gate scripts import. Resolve the interpreter by ABSOLUTE PATH into
  `$GITHUB_ENV` once, then call it in every later step:
  ```yaml
  - name: Resolve a Python >= 3.11
    run: |
      set -euo pipefail
      for cand in /opt/homebrew/bin/python3.14 /opt/homebrew/bin/python3.13 \
                  /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.11 \
                  "$(command -v python3.12 || true)" "$(command -v python3.11 || true)"; do
        if [ -n "$cand" ] && [ -x "$cand" ]; then
          ver=$("$cand" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null) || continue
          [ "${ver##*.}" -ge 11 ] && { echo "PYBIN=$cand" >> "$GITHUB_ENV"; exit 0; }
        fi
      done
      echo "::error title=No Python >= 3.11 on this runner::"; exit 1
  ```
  `|| continue` is load-bearing: under `set -e` an executable-but-broken candidate (a stale symlink) aborts the
  step instead of falling through. Do NOT let `$(command -v python3)` into the candidate list — on macOS it
  resolves to the stub that shadows every real interpreter. Keep the job's own version assertion (it fails by
  name) and point it at `$PYBIN` too, and reuse the SAME step text in every workflow you move so one repair
  covers the repo.
- **A single runner makes the queue serial, and the default timeout is 360 minutes.** Set `timeout-minutes` on
  every job so one wedged gate cannot hold the fleet for the rest of the day, and set a value that fits the
  MEASURED runtime — a cap below the real runtime kills legitimate work and the red then reads as a gate failure
  rather than a timeout. Measure cheaply: most gates take a budget input (a `max_per_property`-style count), so
  dispatch with the smallest useful value, time it, extrapolate per unit, then choose the cap and match whatever
  precedent already exists in the repo instead of inventing a number. If a run is mid-flight and holding the only
  runner while other jobs queue behind it, cancelling it is a legitimate call — say that you cancelled it.
- **Order of operations:** dispatched jobs queue FIFO behind whatever is already running, so a full-budget
  push-triggered run can starve the dispatch you actually wanted to observe. Prefer the smallest budget that
  proves the path, and read the queue before concluding a job is slow.
- **A red run says nothing about the runner until you have excluded a timeout.**
  `grep -ciE 'exceeded the maximum execution time|timed out|cancelled'` over the run log, then read the gate's OWN
  verdict lines: a gate that prints its counts and exits 1 is working, and the red belongs to whatever it flagged
  (a real drift or coverage finding), not to the move. Report those two outcomes as different things — "the job
  now runs and is failing on findings" is a success for a migration; "the job never started" is not.

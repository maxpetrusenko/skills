# External CLI agent lanes (backgrounded agent CLIs)

For research/build lanes driven by external agent CLIs - each one a background shell job writing to its
own log - instead of `delegate_task` children. Arrange terminal `notify=true` completion delivery and an exit receipt; neither is supplied by an arbitrary shell background job. Read completed output before accepting the work.

## Dispatch pattern

```bash
cd "$WORK" && nohup bash -c 'agent-cli --full-auto "$(cat briefs/lane_01.md)" > logs/lane_01.log 2>&1; echo "EXIT $?" >> logs/lane_01.log' &
```

One brief file per lane, one log per lane, exit code appended into the same log. The brief file is what
makes the lane re-dispatchable to a fallback agent without a rewrite, and the log + exit code is what
makes a dead lane visible at a glance.

## Bounded Hermes worker procedure

1. Write one complete brief and select supported limits from the installed `hermes chat --help`. Keep scope read-only or enumerate allowed files and publication permissions. Do not turn a review-only lane into a builder.
2. Use the supported `--query-file`, `--in`, `--run-budget`, `--max-turns`, `--provider`, `--model`, `--reasoning` and `--toolsets` options. Choose values by workload. A run budget provides cooperative wrap-up and bounds some provider waits; it does not prove interruption of every tool or retry.
3. Where a strict elapsed bound is necessary, run the CLI inside a verified foreground process-group envelope. A GNU `timeout --signal=TERM --kill-after=...` invocation can bound the managed command when installed; confirm group and descendant cleanup rather than assuming the binary or its behavior. Do not describe an inactivity timeout as this deadline.
4. Launch the bounded command with `terminal(background=true, notify=true)`. Preserve the lane log and original exit status, including nonzero timeout/failure. Continue only independent parent work, then yield so notifications can arrive; do not poll its transcript or duplicate its investigation.
5. On completion, read the report and artifact, not just the exit code. Capture the exact session ID and enumerate all matching provider calls and fallback errors. A successful process can still have incomplete work or off-route output. Read selected settings/metadata only; never log auth files.
6. Reuse the native task/owner ledger. A wrapper's local receipt is not a new canonical task database. Introduce no automatic retry until existing effects are reconciled, the prior attempt is contained, and the remaining aggregate deadline permits another attempt.
7. Test any reusable envelope before activation: normal/nonzero exit, stalled and continuously active timeout, retained partial output, cancellation and descendant cleanup. Treat untested wrappers as candidates, not deployed controls. Do not alter a dirty runtime tree to install one; use an isolated worktree and a separately reviewed activation step.

## Smoke-test before the real brief

Run each CLI once with a trivial prompt and the real invocation's flags, then confirm it produced any
output at all. Entitlement, quota and auth failures all land on the first call; discovering them with
the real brief wastes the whole batch.

```bash
agent-cli -p 'reply with OK' > /tmp/smoke_$(date +%s).log 2>&1; echo "EXIT $?"
```

Treat the smoke test as a per-run step, not a one-time setup: quotas and entitlements reset and lapse
between sessions, so "it worked last time" is not evidence.

## Reading lane state

| Signal | Means |
|---|---|
| Log has an `EXIT 0` and no body | Lane ran, produced nothing - read the CLI's own stderr conventions |
| Log has a non-zero `EXIT` | Inspect the concrete cause and existing effects before retry; auth, entitlement, quota, task failure and timeout are different outcomes |
| Log 0 bytes, no `EXIT` line | Unknown from size alone; use the process handle/completion receipt rather than restarting the lane |
| No log file at all | The wrapper never started - check the path and the shell quoting |
| Artifact files on disk | Real progress. Judge the lane by these plus process state, never by log size |

Before re-dispatching anything, list the live processes for the lane command. A re-dispatched lane
duplicating a running one pays for the same work twice and can interleave writes to the same artifacts.

## Fallback matrix

- Name the fallback agent in the batch plan BEFORE dispatch, not after a lane dies.
- Different lanes may need different fallbacks (one CLI may be fine for code lanes and useless for long
  research lanes); record the mapping with the briefs.
- The fallback receives the identical brief file. Only the worktree/log paths change.
- If every lane dies the same way, the fault is shared infrastructure (credentials, quota, network), not
  the briefs - fix that, and do the work inline while it is broken rather than idling.

## Reporting a batch

```text
Lane 1 <name>: <status / one-clause cause>
Lane 2 <name>: <status / one-clause cause>
Running instead: <lane(s) re-dispatched, to which agent>
Results: <the actionable findings, with paths and numbers>
Spend: <zero, or the summed figure from the call logs>
```

Failures first or failures named, never omitted. The user plans on the batch's outcome, so a dead lane
left out of the summary is a plan built on nothing.

# Lanes whose completion depends on a deploy, a build, or CI

Symptom: a lane runs its entire budget and returns nothing useful, or returns "still waiting". The cause is
nearly always the same — the lane's completion condition is owned by a system it does not control.

## Rules

- **A lane's terminal state is commit + push + "awaiting deploy", never "verified live".** Keep a queued CI
  run, a platform deploy, or a third-party job OFF the critical path: the lane either blocks until it times
  out (returning nothing) or returns a half-finished narrative. Deployed-result verification is a separate,
  later pass.
- **Ban polling and unbounded waits in the brief.** Give the deadline in the brief and permit at most ONE
  bounded re-check if a result is genuinely required; that check must be able to conclude "not yet
  deployed" and stop.
- **One repo/site per lane when the work includes a build.** Builds are the cost center: a lane handed three
  sites spends its whole budget on the first two and reports the third as untouched. Split by repo, and give
  estate-wide work to a lane whose surface is statically verifiable (static HTML, already-built artifacts).
- **Cap the call budget and require incremental writes.** Append findings to a workspace file as they are
  found and hand back the path, so a hard timeout costs elapsed time rather than the work.
- **Name the measured surface** (host, branch, commit, built vs deployed) in both the brief and the report.
  A lane measuring production and a parent measuring a preview are both right, and the disagreement costs a
  re-run plus a false finding in the deliverable.
- **Ask for discriminating output, not prose**: `curl -o /dev/null -w '%{http_code}'`, exit codes,
  `git ls-remote` sha, timestamps, the gate's own red/green. A lane reporting "looks correct" without probe
  output has verified nothing.
- **A lane's summary is a self-report.** Verify every external side effect (push, upload, platform write)
  yourself with a read-back before repeating it as fact.
- **Prefer a lane that already has the credentials** over one that will discover it needs a hidden one
  mid-run (a root-owned token file, a registry login, TCC-gated paths): the discovery half costs the budget,
  and the lane reports a blocker where an earlier brief would have produced work.

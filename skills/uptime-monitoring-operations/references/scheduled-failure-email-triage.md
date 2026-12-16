# "We deployed nothing — why did this job run and email me?"

Applies to any scheduled CI or cron lane that alerts on failure. The answer is almost always a
cron, and the work is to prove *which* cron, in the user's own timezone, and whether the redness
is the cron's fault or a real standing defect.

## 1. Enumerate the triggers — from origin, not from the working tree

A local checkout drifts; a workflow's `on:` block often runs to forty or more lines (a long
`push: paths:` list) with `schedule:` sitting below the first screen, so a screen-scoped read
misses it entirely. Fetch first, then read the whole block:

    git fetch --quiet origin main
    for f in $(git ls-tree --name-only origin/main .github/workflows/); do
      git show origin/main:.github/workflows/$f \
        | grep -nE "^name:|^on:|^  (schedule|push|pull_request|workflow_dispatch|workflow_call):|cron:"
    done

Also grep for the reverse direction: a spec-only workflow with no `schedule:` of its own is often
invoked by another file (a release entrypoint), which is where the cron really lives.

## 2. Separate schedule runs from push runs

    gh run list -R <owner>/<repo> -w <workflow>.yml -L 30 \
      --json event,conclusion,createdAt -q '.[] | "\(.createdAt) \(.event) \(.conclusion)"'

`event=schedule` at `0 3 * * *` means 03:00 UTC daily — convert to the user's timezone before
telling them "that is your morning email". The same list of 30 answers a second question in one
call: if every run is red (push and schedule alike), the cron is NOT the cause of the redness, it
only guarantees the user hears about it on a day they shipped nothing.

## 3. Read the failing step, not the log's tail

    gh run view <run-id> --json jobs -q '.jobs[] | .name, (.steps[] | "\(.conclusion) \(.name)")'
    gh run view <run-id> --log-failed > /tmp/f.log   # then GREP it

The last lines of `--log-failed` are post-job cleanup, so a plain `tail` shows nothing useful and
reads like an empty failure. Grep for the assertion instead:

    grep -aE "✘|Error:|Timed out|expect\(|›" /tmp/f.log | head -25

Then quote the first failure as an assertion + `file:line` (the spec's own line numbers are in the
log), and check the selector/attribute the assertion uses against `origin/main` before calling it
stale: `git grep -n "<selector>" origin/main`. A selector that still exists in the component but
never matches means the product regressed, not the spec.

## 4. Classify before recommending

- Red on every run (push and schedule) → a real standing defect; the cron is only the messenger.
  Fix the defect. A suite that is red on every run has no signal value left; muting the cron
  merely hides the detector.
- Red only on schedule runs, green on push → environment or harness difference between the paths.
- Green runs but the user still gets mail → the notification is from a different lane (a different
  host's timer, a deploy tool, a monitoring service); find the sender before touching the workflow.

Say explicitly whether the run needs a deploy (it does not) — that is the user's actual question.

## Pitfalls

- **A `cron` on the default branch fires whether or not anyone deployed.** GitHub mails "Run
  failed" for scheduled runs to the repo owner, so the email is not evidence that anything shipped.
- **A suite described as "report-only" can still email.** Report-only governs whether it blocks a
  PR, not whether it notifies; check the trigger, not the comment.
- **If `gh` fails with a TLS/certificate handshake error, an exported proxy in the shell is the
  usual cause** on this machine: re-run the same command as
  `env -u HTTP_PROXY -u HTTPS_PROXY gh ...` before concluding anything about the network or the token.

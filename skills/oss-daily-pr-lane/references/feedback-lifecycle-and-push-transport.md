# Feedback lifecycle, loop breaker, and fork push transport

Deployed in `~/.agent-fleet/bin/` on mini next to `hermes-oss-pr-daily.mjs`:
`hermes-oss-pr-feedback.mjs` (pure logic), `hermes-oss-pr-lifecycle.mjs` (GitHub + ledger glue),
`oss-pr-lifecycle-audit.mjs` (read-only audit + benchmark), `test-feedback-lifecycle.mjs`,
`test-policy-authority.mjs`.

## Value vs authority (never gate on association alone)
Every human/bot event carries two independent fields: `actionable` (technical merit) and `authority`
(`technical_advice` | `maintainer_request` | `repo_policy` | `automated_check`). A CONTRIBUTOR's
technical change request triggers REVISE; a CONTRIBUTOR's close/merge directive is recorded
(`WAITING_ON_MAINTAINER`) and never drives CLOSE/MERGE. GitHub association `NONE` (no relationship)=
recorded, never a repair trigger. `humanSuggestionPending` in `hermes-oss-pr-policy.mjs` implements this;
keep it in sync with the feedback module or repairs silently stop firing.

## Feedback lifecycle
Terminal statuses: RESOLVED, NOT_ACTIONABLE, SUPERSEDED, EXTERNAL_CONSTRAINT, WAITING_ON_MAINTAINER,
CLOSE_REQUIRED. Ledger `~/.agent-fleet/oss-pr-daily/feedback-lifecycle.jsonl` is append-only and deduped by
feedbackId|status|occurrences, so recurrence accrues across runs while repeats append 0 rows.

## Loop breaker
fingerprint = repo + pr + category + path/symbol + normalized message. occurrence 1 -> repair; 2 ->
root-cause repair + strong semantic review; 3+ -> STOP and classify ESCALATE/CLOSE/WAIT/EXTERNAL_CONSTRAINT.
Agent-owned repos always ESCALATE, never auto-close. Enforcement is at the dispatch: the fix lane calls
`loopBreakerGate` before launching a repair, so a stopped finding cannot consume another worker run.
Recurrence math inflates fast if you count receipt repair attempts per finding - that is intended (real prior
attempts), but never treat a *new* fingerprint as recurrence: check the fingerprint, not the category.

## Zero checks is absence of evidence
GitHub will not run a repo's workflows on a fork PR until a maintainer approves the runs, so `checks.total === 0`
must be reported as `ci_never_ran=fork_workflow_approval_pending` (WAIT), never as "CI green". READY_FOR_MAINTAINER_MERGE
requires CI evidence unless `ciNotRequired` is explicitly set. gstack PRs do run checks; ollama fork PRs do not.

## Fork push transport (workflow-scope block)
The agent OAuth token has scopes `gist, read:org, repo` and CANNOT write `.github/workflows/*`
("refusing to allow an OAuth App to create or update workflow ... without workflow scope"). Do not grant more scopes
and do not retry the same method - use the agent-owned SSH deploy key instead.

Setup (idempotent, one key per repo):
```bash
KEYDIR="$HOME/.config/hermes-access/oss-push"; mkdir -p "$KEYDIR"; chmod 700 "$KEYDIR"
ssh-keygen -t ed25519 -N "" -C "hermes-oss-push:<owner>/<repo>" -f "$KEYDIR/<repo>_ed25519"
gh api -X POST repos/<owner>/<repo>/keys -f title="hermes-oss-push" -f key="$(cat "$KEYDIR/<repo>_ed25519.pub")" -F read_only=false
```
Push with `git -c core.sshCommand='ssh -i <key> -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o BatchMode=yes' push git@github.com:<owner>/<repo>.git HEAD:refs/heads/<branch>`.
`gitAuthPushArgs` / `gitPushCommand` in `hermes-oss-pr-daily.mjs` pick this transport by URL owner, so the credential
stays in a file git reads and never enters model context. Only ever push to agent-owned fork branches.

## Audit + proof commands
```bash
node ~/.agent-fleet/bin/test-feedback-lifecycle.mjs
node ~/.agent-fleet/bin/test-policy-authority.mjs
for t in comment-policy quality-gates recovery-gate format-summary receipts hermes-session; do node ~/.agent-fleet/bin/hermes-oss-pr-daily.mjs --self-test-$t; done
node ~/.agent-fleet/bin/oss-pr-lifecycle-audit.mjs   # read-only; writes lifecycle-audit-<date>.{jsonl,md} + metrics, appends the ledger
```
Artifacts in `~/.agent-fleet/oss-pr-daily/`: `lifecycle-audit-<date>.jsonl|.md`, `lifecycle-metrics.json`,
`run-receipts.jsonl`. Receipt rows use `transition` + `detail.action` + `detail.prUrl` - read the action from
`detail.action` and the PR number from `detail.prUrl`, not from top-level fields.

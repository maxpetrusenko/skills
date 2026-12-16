---
name: adversarial-review-fix-lanes
description: "Use when a second model reviews, then fixes, a change."
version: 1.0.0
metadata:
  hermes:
    tags: [Code-Review, Verification, Claude-CLI, Delegation]
    related_skills: [claude-code, verifying-delegated-work, review-handoff-and-runtime-proof]
---

# Adversarial review → fix lanes

When Max says "verify this with <strong model> and fix it" (or when nontrivial local code/ops work
needs independent scrutiny before shipping), run two lanes with **two different models**. Never let
the model that wrote the change review it, and never let the reviewer be the one that fixes it.

## 1. Reviewer lane

```bash
cd <repo> && env -u HTTP_PROXY -u HTTPS_PROXY claude -p "$(cat $S/review-prompt.txt)" \
  --model opus --allowedTools "Read,Grep,Glob,Bash(git diff:*),Bash(git status:*),Bash(python3:*),Bash(bash -n:*)" \
  --max-turns 40 --output-format json > $S/review.json 2>$S/review.err
```

- Read-only tools only. A reviewer holding Edit/Write starts fixing instead of reporting.
- Prompt shape that produces real findings: list your own claims as numbered claims, tell it to
  falsify each, and require for every finding: severity, exact file:line, the mechanism, the
  minimal fix, and the test that should have caught it. Close with "if the work is sound, say so
  instead of inventing findings" — otherwise a strong model pads the report.
- Require it to separate **verified by reading the code** from **inferred**, and to name findings
  that are currently **masked** by another bug (§4).

## 2. Run mechanics (these bit us)

- Write the prompt to the Hermes scratch dir (`$BH_AGENT_WORKSPACE`, else
  `~/.hermes/cache/scratch`), never `/tmp`. `/tmp` is pruned between turns and the failure mode is
  a background run dying with `cat: /tmp/....txt: No such file or directory` after you believed you
  had launched it.
- `--output-format json` buffers the whole result and writes it only at exit, so a foreground call
  that hits the terminal timeout loses everything (no partial file). Launch it as a background
  process (`background=true, notify=true`) and read the JSON `result` field when notified.
  `process_manage` wait is clamped (~180s) and each poll costs a turn — do useful read-only
  verification while it runs instead.
- Cost reality: ~$1.7 (sonnet, 38 turns) and ~$3.4 (opus, 26 turns) for two independent reviews of
  the same ~10-file tree. Worth it — the second reviewer found four items the first fix spec missed.

## 3. Fix lane

```bash
cp <files> $S/pre-fix-*            # snapshot FIRST so you can diff/revert exactly
cd <repo> && env -u HTTP_PROXY -u HTTPS_PROXY claude -p "$(cat $S/fix-spec.md)" \
  --model sonnet --allowedTools "Read,Edit,Write,Grep,Glob,Bash(python3:*),Bash(bash:*),Bash(git diff:*),Bash(git status:*)" \
  --permission-mode acceptEdits --max-turns 120 --output-format json > $S/fix.json 2>$S/fix.err
```

- `--permission-mode acceptEdits` is what makes non-interactive edits land; without it Edit/Write
  stay denied in `-p` mode.
- Keep the snapshot outside the repo so the fix agent cannot touch or revert it.
- **One fix agent per batch.** Two lanes whose file sets overlap clobber each other (a "fix the
  wrapper" lane and a "fix the gate" lane both need the same gateway script) — split only when the
  file sets are genuinely disjoint.
- In `-p` mode stdin is ignored, so a running fix agent **cannot be steered**. Anything discovered
  mid-run becomes a second batch spec, not a mid-flight message.
- **Budget the batch, because the lane usually dies mid-spec.** ~120 turns bought about 70% of a
  20-item spec — one file's findings done, the installer items never reached — and `--max-turns`
  exhaustion returns `{"subtype":"error_max_turns","is_error":true,"result":null}`: no report, no
  per-item status, nothing to accept or dispute. Keep a batch to roughly 8 findings, always read
  `subtype`/`is_error` from the result JSON before assuming you were handed a report, and have the
  agent APPEND a per-item report file (one block per item as it lands) rather than write one summary
  at the end, so a dead agent still leaves evidence of what it actually did.
- Spec rules that worked: one block per finding (id, severity, file:line, mechanism, exact intended
  behaviour); state the decision yourself on ambiguous points and say "do not reinterpret this";
  require tests at the level the bug lives at instead of tests that assert the implementation back
  to itself; forbid git commit/push; require a per-item DONE/NOT DONE report with file:line plus an
  explicit "say so if I am wrong" escape.

## 4. Two reviewers disagreeing is expected — reconcile with code, not with trust

Real example: the fast reviewer called a date-comparison path sound "under direct testing" while the
strong reviewer flagged the same line as an unparsed string compare. Both were right: the comparison
was genuinely broken but unreachable, because a *different* bug left its input empty — so the fast
reviewer's test could never exercise it.

- On conflict: read the code path, work out which bug masks which, and fix the enabling bug and the
  masked bug **in the same batch**, with a test that pins the pair.
- Ask a reviewer explicitly "what does this mask, and what does fixing this unblock?" A pass that
  fixes only the visible half ships a landmine.
- Two reviewers agreeing is the normal case (both found the same skip-path and coercion blockers);
  treat agreement as confidence, disagreement as a mandatory code read.

## 5. Verification after the fix lane (never take the agent's word)

- Diff the tree against the `pre-fix-*` snapshots and read every hunk.
- Run the suite, `python3 -m py_compile` on touched files, `bash -n` on touched shell scripts.
- **Walk the spec item by item and grep for the artifact that proves each one.** A partial batch
  leaves silently-unfinished items while the suite stays green: the review's `curl -sk` clauses were
  still in the alert script, the units were still un-checksummed, a computed mismatch flag was still
  printed and ignored. Name the token, line or behaviour that exists ONLY if an item is done
  (`grep -c 'curl -sk'` reads 0, `grep -n PrivateTmp` hits, the checksum loop is present in the
  installer) and run those checks — a passing suite is not coverage of a written spec, because the
  spec's items are precisely the ones nothing tested yet.
- **A dead batch is not a lost batch: its diff is the report.** With `result: null` there are no
  claims to trust or dispute, so review every hunk against the snapshots as if you had written it,
  then re-scope what remains as the next batch spec.
- Re-prove the top findings live on the real host, including the negative case — the
  formerly-fake-green path must now fail, not merely "not crash".
- Re-check the items the fix agent reported NOT DONE or "already fine": that is where it pushed
  back, and it is sometimes right.

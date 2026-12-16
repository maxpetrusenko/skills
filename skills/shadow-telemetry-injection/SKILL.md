---
name: shadow-telemetry-injection
description: Use when wiring a telemetry-only sidecar/model (Jev, classifier, scorer) into an existing agent decision point without changing the decision itself — shadow/observer mode where the existing policy is the ground truth and the new model's output is recorded for later benchmarking, never read back.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [telemetry, shadow, sidecar, observer, instrumentation, agent-evaluation, jev, oss-pr-daily, eval]
---

# Shadow Telemetry Injection

## When to use

Use when Max says to "wire Jev in shadow mode", "add telemetry only", "don't change the decision", "let me see what the new model would have done", "benchmark the sidecar", or any equivalent ask to attach a second model/classifier to an existing decision point while the existing policy keeps full authority and the new model's output is recorded (not consumed) for later analysis.

Two concrete instances that fit this class:
- Adding a "good_to_attempt" classifier (Jev) behind the OSS PR daily create decision.
- Any future "would a second model have agreed" telemetry tap on a queued, gated, or already-running lane.

NOT for: cases where the new model replaces the existing policy, cases where the new model blocks the lane, or cases where the user asks to read the new model's result back into the workflow before acting. Those are different classes; this skill is strictly the read-only observer.

## The hard rule

**The tap NEVER reads back into the policy.** If the sidecar returns a value, the value is written to a JSONL row and discarded. The control flow does not branch on the sidecar's output, does not log differently, does not set a flag. The proof that this holds is mechanical: a dryRun run AFTER the tap is wired produces a summary that is byte-identical (modulo the sidecar's own latency, which the user accepts) to the summary from a pre-tap run. If the summaries differ in any way, the tap is leaking.

## Procedure

### 1. Probe the sidecar FIRST

Before patching the agent script, send a synthetic call to the sidecar from a sandbox and record:
- The exact request schema (field names, types, required fields).
- The exact response schema (what is in `value`, where do `probs` go, where does the `decision_id` come from).
- A cold-start latency floor and a warm latency floor.
- The sidecar's own error shape (does it 500 on missing fields, does it return a partial response, does it time out cleanly).

This sets three things at once:
- The patch design (the tap payload knows what it can/can't send).
- The timeout to wire into the call (1.5–2× the warm latency is the budget).
- The proof you'll need later: "the sidecar answered in N ms" is meaningless without a baseline.

### 2. Pick the tap point

Two acceptable sites, often both needed:

- **Primary tap (selected path):** immediately after the existing decision is made and the existing transition/state change is recorded, but BEFORE the builder is launched. The sidecar is asked the same question the policy just answered, with the policy's answer attached as `policyDecision` so the row carries the ground truth.

- **Fallback tap (gated/empty path):** inside the `if (!selected)` block, on the TOP candidate the existing policy evaluated (not a re-ranked one). The sidecar is asked the same question with `policyDecision: "GATED"` and the gating reason. This is what lets the benchmark measure "builds avoided hypothetically" — the user's most-cited metric for shadow taps.

Don't re-rank, re-weight, re-filter, or re-score candidates before the tap. The tap is the policy's actual question, asked of the sidecar, with the policy's own verdict attached.

### 3. Wire with the lowest-cost primitive

The tap is a sidecar call. Use the smallest possible surface:

- `execFileSync('curl', [...args])` with a hard `--max-time` and a `TYPESAFE_API_KEY_FILE` / `Bearer` token from a key file, not an env var. Sync means the tap completes (or times out) before the process exits — critical for `--dry-run` exits, which the script treats as fire-and-forget.
- Wrap the WHOLE call in a `try { ... } catch (_) { /* swallow */ }`. The tap must never throw to the policy path, never `process.exit(1)`, never write to the wrong place.
- A 1.1–1.5s timeout is the right default for a local sidecar on a warm model; budget 2× the warm latency you measured in step 1.

Do NOT add a new npm dep, a new client, a new db write, a new file watcher, a new scheduler, or a new subagent. The user will reject any of these on the next review.

### 4. Encode join key in the row, not in the file

`runId` may not be in scope at the tap point (TDZ trap — a `let runId` declared later in the same function isn't visible in an earlier `if` block). Pass `runId: null` and encode the join key as `(date, repo, issueNumber, policyDecision, policyBlockers)`. Write the join script (`scripts/jev-benchmark-join.mjs` is the prototype) to read three files and key on that tuple. The receipts ledger, the state ledger, and the shadow JSONL all have to be joined by this key — `runId` alone is not enough because the shadow tap fires on gated candidates that never get a receipt.

### 5. Make the row carry the proof of no-leak

Every JSONL row must carry:
- The policy's own decision (`policyDecision`, `policyBlockers`).
- The sidecar's decision (`value`, `probs`, `backend`, `model`, `decision_id`).
- A `shadow: true` flag for the query layer.
- The latency in ms and (if available) the cost.
- A `runId: null` or `runId: <id>` for the join.

If the row is missing any of these fields, the benchmark hook can't compute "builds avoided hypothetically" without a second-pass reconciliation against the source code. That pass will get the join key wrong at least once. Encode everything in the row.

### 6. Write the benchmark hook at the same time

The user will ask for a join script the day after the tap is wired — build it on the same commit, in the same shape. The hook reads three files (`<shadow>.jsonl`, `<receipts>.jsonl`, `<state>.json`), joins on the tuple, and emits a rollup with the four quadrants the user asks for: `ALLOWED+CONTINUE`, `ALLOWED+BLOCK`, `GATED+CONTINUE`, `GATED+BLOCK`. The single most-cited number is "buildsAvoidedHypothetical" = count of `GATED+CONTINUE` rows where the sidecar said build and the policy said no.

### 7. Prove the leak in both directions

After the tap is wired, the proof the user wants is symmetric:
- "The summary output is byte-identical to a pre-tap dryRun." Capture the dryRun stdout, save the side, re-run, diff. No diff = no leak.
- "The JSONL row was written with the expected shape." Read the row back, print it, confirm every field.

Without the byte-identical diff, the tap is unproven. With it, the user trusts the wiring and the answer to "did Jev affect the decision" is mechanically yes (it ran) and behaviourally no (the policy did not consume its output).

## Reference and scripts

- `references/sidecar-probe-recipe.md` — deterministic shell probe for the sidecar's schema, cold/warm latency, and error shape. Use before writing the tap; the probe output is the patch design input.
- `scripts/jev-benchmark-join.mjs` — joins `<shadow>.jsonl` × `<receipts>.jsonl` × `<state>.json` on `(date, repo, issueNumber)`, emits the four-quadrant rollup. Drop into the same commit as the tap.

## Pitfalls

1. **Patching with bare `+` blank lines confuses `patch -p1`.** Use `+ ` (a literal `+ ` with a trailing space) or `awk`/`sed` for line-specific insertions. A bare `+` in a hunk is interpreted as a literal "no-op" line and the surrounding context goes missing.
2. **A `let runId` set later in the same function is in the temporal dead zone at an earlier `if` block.** Pass `null` for the tap and use a `(date, repo, issueNumber)` join key downstream. The receipts ledger will not have a row for gated candidates anyway, so `runId` was never the right key.
3. **The sidecar's request schema is fixed — domain context goes in the `state` field, not as top-level keys.** If the sidecar is a multi-purpose model that's used by other callers, top-level custom fields break its parser. Encode (repo, issueNumber, policyDecision, policyBlockers) under `state` or a similarly-namespaced sub-object.
4. **Sync tap with a hard timeout is the right primitive for `--dry-run`.** An async/fire-and-forget tap loses rows when the process exits; a tap that awaits a Promise loses rows when the process is killed before microtasks drain. `execFileSync('curl', [...])` is the boring answer that survives both.
5. **The mini's `gh` CLI auth is in a flat `oauth_token:` top-level key, NOT nested under `users:`** — gh 2.95 on macOS rejects the nested form even though it parses, then complains "The token in default is invalid". When restoring gh auth, write the flat shape:
   ```yaml
   github.com:
     user: maxpetrusenkoagent
     oauth_token: "<token>"
     git_protocol: https
   ```
6. **A patch tool's "the edit appears to be already applied" message is not always right.** It fires when the target text exists anywhere in the file, not when your specific lines were removed. Re-`grep` the marker you expected to delete; if it's still there, the patch never landed.
7. **Debug `console.error` lines in the tap helper ship to production if you forget them.** Strip every `[JEV-TAP-…]` tracer before scp'ing to the deployed binary. The clean version is functionally identical but the prod logs become unreadable if you leave 3 noisy lines per row.
8. **`grep` on the mini is sometimes 60+ seconds for `grep -c` on a 277KB file.** When the mini's `grep` is slow, work from a local copy and `scp` the file back; don't wait on a single `grep` over ssh.
9. **The dryRun summary is the proof the tap did not leak.** Capture the pre-tap summary into a `before.txt`, capture the post-tap summary into `after.txt`, `diff` them. If they differ, the tap is consuming the sidecar's output somewhere — most often through a `console.error` line that gets re-formatted into a Telegram message, or through a metric that gets counted in the summary.
10. **The benchmark hook should read THREE files, not just one.** The shadow JSONL alone tells you what the sidecar said. The receipts ledger tells you what the builder actually did. The state ledger tells you which PR landed and whether it merged. A hook that reads only the shadow JSONL can't tell `GATED+CONTINUE` apart from `ALLOWED+CONTINUE → PR created → PR merged`, which is the whole point of the benchmark.

## Verification checklist

- [ ] Sidecar probed with a synthetic call BEFORE the patch is written. Latency, schema, error shape recorded.
- [ ] Tap is inside a `try { ... } catch (_) {}` that swallows everything.
- [ ] Tap NEVER returns a value, sets a flag, or branches the control flow. The `if (selected) { ... } else { ... }` structure is byte-identical pre and post.
- [ ] Tap fires for BOTH the `selected` path AND the `!selected` (gated) path, with the gating reason attached.
- [ ] JSONL row carries: `ts`, `runId` (null OK), `repo`, `issueNumber`, `issueUrl`, `policyDecision`, `policyBlockers`, `jevValue`, `jevBackend`, `jevModel`, `jevDecisionId`, `jevLatencyMs`, `jevError`, `shadow: true`.
- [ ] DryRun summary is byte-identical to a pre-tap baseline (after stripping the sidecar's own `console.error` lines, which are an implementation detail).
- [ ] Existing self-tests still pass: do not regress what already worked.
- [ ] Benchmark hook reads shadow + receipts + state, joins on the tuple, emits the four-quadrant rollup.
- [ ] Source-of-truth, deployed binary, and any local debug copy have matching md5 after final cleanup.
- [ ] gh auth, sidecar key, and `TYPESAFE_API_KEY_FILE` are in their known-good form on the host that actually runs the script.

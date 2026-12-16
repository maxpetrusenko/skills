---
name: oss-daily-pr-lane
description: "Workflow for running a daily OSS issue-to-PR lane."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [OSS, GitHub, PR, Maintenance, Automation]
    related_skills: [github-pr-workflow, test-driven-development, systematic-debugging]
---

# OSS Daily PR Lane Workflow

Follow this procedure to create high-quality PRs for Open Source repositories.

## 1. Environment Preflight

Always create a project-specific virtual environment to avoid dependency mismatches between the sandbox and the project.

1. **Verify project structure**: Check for `pyproject.toml` or `setup.py`.
2. **Create venv**:
   ```bash
   uv venv .venv
   ```
3. **Install dependencies**:
   ```bash
   uv pip install -e '.[mcp,dev,test]'
   ```
   *If an extra fails, retry without it.*

## 2. Issue Triage and Reproduction

1. **Check for duplicates**: Before editing, search for open PRs addressing the same issue.
2. **Red-Green-Refactor**:
   - Write a regression test first.
   - Run it to watch it fail.
   - **Mocking Pitfall**: `MagicMock` is not JSON serializable. If testing code that serializes results (like MCP tool handlers), mock return values as primitive types (dicts, strings) instead of objects.

## 3. Implementation and Verification

1. **Root-cause fix**: Implement the smallest possible fix.
2. **Local verification**:
   ```bash
   uv run pytest tests/
   ```
3. **Draft PR creation**:
   - Push the branch to your **fork**, not origin.
   - **Body-file rule**: Large multiline PR bodies are mangled by shell escaping. Write the body to a file (`pr_body.md`) and use `gh pr create --body-file pr_body.md`.
   - **Draft status**: Always open as a draft initially.

## 4. Second-Agent Review

Before finalizing, run an agentic review on the diff:
```bash
git diff origin/main...HEAD > /tmp/review.diff
hermes chat -Q -q "Review /tmp/review.diff for correctness and maintainer fit. Return CLEAN or findings."
```

## Repairing an existing stale PR

1. **Classify the blocker before rewriting anything.** A branch that conflicts only because it must carry upstream `main` is a *push* problem, not a conflict problem.
2. **Workflow-scope push gate**: if any `.github/workflows/*` file differs across the push range (inevitable when you push `main` into an old branch), a fork push is refused with `refusing to allow an OAuth App to create or update workflow` when the agent token holds only `repo`, `gist`, `read:org`. Two ways out: grant the token the `workflow` scope, or land the repair *without* carrying `main` — reset the conflicting file(s) to the upstream version and move the reconciliation into a NEW file, then confirm `git merge-tree --write-tree refs/remotes/upstream-main HEAD` exits 0 and push only those paths. Do not retry the same blocked push twice; classify and move on.
3. **Mutating one file can make the PR mergeable**: when the ONLY conflicting file is the one you are rewriting, setting it byte-identical to upstream removes the conflict, so `mergeable: false` becomes `true`.
4. **Push proof is the API, not git**: `gh api repos/<o>/<r>/pulls/<n> --jq '{head_sha,mergeable,mergeable_state}'` must show the new SHA. A local `git push` that reports success with an unchanged remote head is a silent no-op.
5. **Validate at the merge ref, not the branch tip**: for `pull_request` events CI checks out the merge commit, so a doc/contract test can pass at `refs/pull/<n>/merge` and fail on the branch head (files added to `main` after the PR's base do not exist on the branch). Check with `git merge-tree` or a merged worktree.
6. **Close the loop in the ledger**: append `ACTION_EXECUTED` (action, prUrl, branch, previousHeadSha, headSha, changedFiles, mergeableBefore/After) then `RUN_COMPLETE` to the run's receipt, and re-run the loop's `--reconcile-receipts` until it reports `runs: []`. A repair whose receipt stays `BLOCKED` re-blocks the next run's create gate.

## Final-reviewer verdict taxonomy: REVISE / WAIT / CLOSE exist, MERGE does not

The lane's decision contract is NOT a four-word enum. It is `verification.status` (`verified` | `pass-or-pending` |
`blocked`) plus `repairAction {action, owner}` (owner `us` | `maintainer` | `repo-policy`) in
`classifyBlockedRepairAction` (`hermes-oss-pr-daily.mjs`), plus the close decisions in `hermes-oss-pr-policy.mjs`
(`salvageCloseDecision`, `staleCloseDecision`, duplicate/superseded). Map questions onto that, not onto invented words:

- **REVISE** = `owner: us` actions: `conflict-repair`, `check-fix`, `reviewer-fix` (also the semantic code-finding
  repair), `complete-cla-browser`, `draft-review`, `human-suggestion`.
- **WAIT** = `owner: maintainer|repo-policy` actions: `maintainer-review-wait`, `repo-policy-wait`, `watch-checks`,
  `watch` (also the non-code semantic gate and `REPEATED_ISSUE_LOOP` escalation).
- **CLOSE** = salvage (needs a maintainer closure notice: author_association in OWNER/MEMBER/COLLABORATOR + a landing-ref +
  credit/closing wording, no negation, no question mark), stale (age > `HERMES_OSS_PR_STALE_CLOSE_DAYS` + zero non-bot
  human comments/reviews; `HERMES_OSS_PR_STALE_CLOSE=1` enables it), duplicate, superseded.
- **MERGE has no member anywhere**: `grep -E 'pr", "merge|pr merge|enablePullRequestAutoMerge|mergeMethod'` over
  `~/.agent-fleet/bin` is 0 hits, no receipt action is `merge`, and the agent account has `push:false` on every upstream
  repo it files PRs against (`gh api repos/<o>/<r> --jq .permissions`) while its own forks are `push:true`. So for
  third-party repos MERGE is an external constraint by construction, not an unfinished code path.

### Running the classifier / mutation paths by hand

- **Stale-close decisions only exist in the review lane.** `closeStaleAgentPullRequests` is called from the
  `--review-open-prs` block, never from `--fix-open-prs`; running the fix lane and seeing `staleCloses: []` proves nothing.
  Dry runs: `--review-open-prs` (no `--run`) + `HERMES_OSS_PR_STALE_CLOSE=1` prints `would-close reason=stale_<n>d_no_human_activity`.
- **Point dry runs at a COPY of the state file** (`cp ~/.config/hermes-access/oss-pr-daily-state.json /tmp/...` then
  `HERMES_OSS_PR_STATE_FILE=...`) so an exploratory pass cannot perturb the scheduled lane.
- **The maintainer-comment repair trigger only reads OWNER/MEMBER/COLLABORATOR comments** (`MAINTAINER_ASSOCIATIONS`). An
  explicit `Please close this` from a `CONTRIBUTOR` is ignored by design and never becomes `human-suggestion` — do not
  report it as a missed repair.
- **Launch repairs detached.** One conflict-repair costs 9-15 min of a real agent run (gopls/go test inside the worktree);
  a foreground ssh call dies with SIGHUP or the tool timeout and leaves the run half-reported. `nohup node ... &` on the
  host, then poll `pgrep -f hermes-oss-pr-daily` and parse the stdout JSON only after it exits.
- **Ledger**: the real file is `oss-pr-daily/run-receipts.jsonl` (one JSON per transition: RUN_STARTED, CANDIDATE_SELECTED,
  BUILD_COMPLETE, REVIEW_COMPLETE, ACTION_EXECUTED, RUN_COMPLETE, RUN_FAILED, CLASSIFIED); `receipts.jsonl` does not exist.
  Observed ACTION_EXECUTED actions: `pr_created`, `repair-attempt`, `repair-pushed`, `repair-abandoned` — no close and no
  merge action was ever recorded, even though a silent close did happen (`gh api .../issues/<n>/events` shows the agent as
  the closing actor with 0 agent comments) — so treat close/merge receipt coverage as unproven.
- **Two close flavors, only one needs comment permission**: salvage (`gh pr close <n> -R <repo>`) posts nothing; stale
  (`gh pr close <n> -R <repo> --comment <policy text>`) needs `addComment`. On a repo/org that blocked the account
  (`GraphQL: User is blocked (addComment)`) the stale close fails outright and the no-comment path still works — prefer the
  silent close when the PR is its own and the reason is mechanical.

## Cheap first-line model routing (T0 -> T1 -> T2)

The loop routes simple, bounded questions through `~/.agent-fleet/bin/model-router.mjs`
(`routeModelTask(taskType, input, options)`), telemetry in `~/.agent-fleet/oss-pr-daily/model-routing.jsonl`.
Tiers are fixed: T0 deterministic code > T1 the decide-sidecar (`POST 127.0.0.1:8788/decide`) > T2 the strong model.
The in-loop call site is `runTransition()` in `hermes-oss-pr-daily.mjs`, which labels every terminal receipt with
`detail.routerOutcome` (additive, never read back into policy, never authoritative).

- **Name the ENGINE, never the tier. "Jev" is only TypeSafe's hosted System One.** The sidecar has two engines and every
  row carries the evidence: `backend: "local"` / `backendIdentity: local_qwen` + `model: "qwen3:8b"` (local, emulates the
  interface, probabilities NOT calibrated) vs `backend: "jev"` / `backendIdentity: typesafe_jev` + `model: "jev-1.13.0"`
  (real hosted Jev). `node model-router.mjs --signals --task-type <t> --input-file <f>` prints both. The model string in
  the receipt is the arbiter, not the arm or the tier label.
- **The old single-question lanes (`OssPrAction`, `OssFindingTriage`, `OssRunOutcome`) always answer locally.** Their lane
  policy binds them to qwen3:8b, so they answered qwen3:8b in 14/17 calls and `fallback_reason: backend_down` in the other 3
  **even when the request carried a registered public source id** (the arm that is supposed to reach the hosted backend); the
  two arms reported identical work (1,308.1 mean input tokens, same 5 wrong answers). Any historical "Jev" conclusion drawn
  from those lanes is a statement about local qwen. Real Jev is only reachable through the typed-question SET lanes below.
- **Historical rows stay interpretable through one map**: `tier/selectedTier "jev"` -> `"t1_sidecar"`; `jevValue` ->
  `candidateValue`; `jevConfidence` -> `candidateConfidence`; `jevLatencyMs` -> `decideLatencyMs`; `jevDecisionId` ->
  `decisionId`; `jevWarm*` -> `probe*`; `jevBackend: "local"` -> `backendIdentity: "local_qwen"`; `HERMES_OSS_JEV_*` env
  vars are still honoured, `HERMES_OSS_DECIDE_*` wins.

- **A fallback is not an answer.** A sidecar response carrying `fallback_reason` (`deadline`, `backend_down`,
  `breaker_open`, ...) carries `model: null` and `probs: null` and its `value` is the lane's minimal fallback.
  Count it as an escalation, never as a model answer; a ~230 ms response is a fallback, a real local answer takes
  ~3-12 s (real hosted Jev answers in ~0.35 s). Never drop `fallback_reason` from telemetry — it is the difference between
  "the sidecar decided" and "the sidecar never ran", and pair it with `backendIdentity`/`model` so the engine is named.
- **Probe once per process, then retry once — that is the whole fix.** The router does one bounded probe
  (`HERMES_OSS_JEV_PROBE_TIMEOUT_MS`, default 12 s) in front of the first routed local call of a process and records the
  outcome in a cross-process warm marker (`~/.agent-fleet/oss-pr-daily/.jev-warm.json`, TTL
  `HERMES_OSS_JEV_WARM_TTL_MS`, default 90 s) so the next per-task process skips the probe. Only a `backend_down`-shaped
  result is retried, exactly once, after `HERMES_OSS_JEV_RETRY_DELAY_MS` (default 1.5 s); timeouts and deadlines are not
  retried. No loop, no daemon, no scheduler. Measured on the unchanged 19-task corpus: 6 of 21 local calls had no model
  answer before, 0 after; probe cost inside the corpus 0 ms (`ttl_hit`), 2 live probes cost 28.6 ms total. Prove the retry
  with a stub sidecar that returns the `backend_down` shape on attempt 1 (attempts=2, `retryRecovered: true`), not by
  hoping for a cold backend.
- **A version-lockstep guard failure on a stale PR is fixed by syncing the guard's own file list, not by rebasing.**
  Read the guard workflow, take each path it compares, and `git checkout <upstream-main> -- <path>` so the head blob is
  byte-identical to upstream (prove it with `git rev-parse HEAD:<path>` == `git rev-parse <upstream-main>:<path>`).
  Rebase is the wrong tool: pushing upstream into an old branch carries every `.github/workflows/*` change in the range
  and an OAuth-app token without `workflow` scope is refused. A byte-identical sync leaves the branch behind upstream but
  the merge is clean and adds nothing to the merge result — say that plainly instead of pretending the diff is small.
  If the guard also demands a changelog fragment because the synced path is a `skills/` file, add
  `changelog.d/<pr>.<type>.md`; the `skip-changelog` label route needs triage permission the agent token may lack
  (it is often absent — do not retry it).
- **A wholesale file sync can blow the semantic-review packet.** Reviewing head-vs-base with a 900-line synced file
  returns `verdict: INCOMPLETE, reason: prompt_too_large`. Review the commit that carries the only new prose instead
  (`node semantic_local.mjs <repo> <that-commit> <out.json>`), and cover the synced files with the blob-identity proof —
  content identical to upstream introduces no reviewable change.
- **A draft whose base moved months ahead is an external constraint, not a repair task.** When rebuilding the intended
  change onto current upstream both conflicts in rewritten files AND the push range carries upstream workflow changes,
  the branch is unlandable with this token: rerun the tests and the review to show the repair itself is sound, then
  classify it as a GitHub permission constraint plus a stale-draft close candidate. Do not widen the agent token's scope
  or chase a new PR to rescue one old one.
- **Verify before accepting.** Every lane needs a deterministic verifier that rejects a structurally valid but
  contradictory answer (a `COMPLETE_NO_MUTATION` for a chain with a recorded mutation or an external constraint, a
  `DOC_ONLY` for a source file, a `REPAIR` when the input already records an external blocker). A sidecar's own
  confidence is not evidence: on the old lane (local_qwen) it answered with confidence 0.95 on two of the three cases it
  got wrong.
- **Read the terminal transition, in order.** A receipt chain can contain `RUN_COMPLETE` and then `RUN_FAILED`; the
  label comes from the LAST terminal row. When the router is called from inside the transition writer the pending row
  is not in the ledger yet — pass it explicitly or every in-loop label is computed from an unfinished chain.
- **Gate classes by measured agreement, per engine.** Measured live on the 17-task corpus (state text identical across
  engines, `oss-decide-compare.py` + `compare-full.py`): `pr_action` belongs to T0 (4/5 answered, 0 wrong) with the signal
  lane agreeing 4/4 on those same cases and escalating the same case — corroboration, not authority. `receipt_summary` is
  T0-only (T0 5/5, both model engines wrong on the same row). `finding_triage` is the only class where real Jev beats the
  alternatives, and only as a shadow GATE: 6/9 correct, 3 escalated, 0 accepted-wrong vs 5 accepted-wrong on the old lane.
- **Never `scp` a file fragment over an existing config.** Appending source classes to `sources.yaml` by copying the
  fragment onto the file silently destroyed the tracked entries; append with a marker check and confirm the file's
  entry count before restarting the sidecar.
- **Do not claim a repair is done because `mergeable` is true.** Check `mergeStateStatus` and the check runs on the
  pushed head SHA: a branch based on an old `main` can be `mergeable` yet `BLOCKED` with a failing guard
  (version-lockstep / changelog rules) that only shows on the new head.

## Real TypeSafe Jev: the typed-question SET lanes (`noulset`)

Jev owns EVALUATION; code owns workflow. Never ask a model to generate code, plan multi-step repairs, resolve conflicts or
predict state that is absent from the input.

- **Shape**: `schemas/OssPrSignals.v1.yaml`, `OssFindingSignals.v1.yaml`, `OssRunSignals.v1.yaml` are `noulset` schemas — one
  `state` string plus N independent typed yes/no/score questions with per-question criteria; the model returns one probability
  per question and the vector is never collapsed. `may_act_alone: false`, lane state SHADOW: probabilities are evidence, the
  deterministic policy stays authoritative, no new publish gate.
- **Ask only what the state can settle.** The state text is all the model sees.
- **Decomposition beats one shot, measurably.** `finding_triage` as one collapsed choice scored 2 correct / 5 accepted-wrong;
  as independent questions (behaviour change? docs-confined? executable/test mention? source file named?) combined in code it
  scored 6 correct / 3 escalated / 0 accepted-wrong in 354 ms at ~$0.0001 per call. Combine with the deterministic rules in
  `model-router.mjs combineSignals` (docs-first: a code change needs a behaviour change AND a named source file; docs-only
  needs docs-confined with no behaviour/executable evidence; else escalate). `security_sensitive` is RECORDED but not a rule:
  as a rule it escalated 5 of 7 docs-only findings whose subject merely mentioned security.
- **A missing question is a defect you can see in the vectors.** Jev answered `REPAIR` on a CLOSED pull request because the
  set had no `pr_already_closed` question; one added question plus one rule made the class match T0 exactly.
- **Never feed a single-question lane's `probs` to the set combiner.** Those are option probabilities, not question
  probabilities; doing it silently overwrites every answer with combiner output. Only `lane == "new"` rows carry question
  probabilities.
- **Local qwen saturates: 98.2% of its probability values are exactly 0 or 1** (hosted Jev: 0.0%, mean distance from 0.5 =
  0.333 vs 0.495). It cannot say "unsure", so a high score on a docs-heavy corpus is an artefact, not accuracy, and its
  latency is 43x Jev's (15.3 s vs 0.35 s p50). Retire it for evaluation shapes.
- **Cost/latency, measured**: hosted Jev $0.0000365-$0.000115 per call ($0.0000787 mean), 1,874 input / 128 output tokens;
  local_qwen $0 but 15.3 s p50; T0 in-process. The strong model's per-triage-call cost is NOT in the ledger — report it as
  unknown instead of estimating a ratio.
- **Measure with the harnesses, not by hand**: `~/.agent-fleet/bin/oss-decide-compare.py` (resumable, skips rows already in
  the ledger, `--only/--lanes/--arms`) writes `oss-pr-daily/decide-compare.jsonl`; `~/.agent-fleet/bin/compare-full.py`
  recombines every frozen vector with the CURRENT rules (so one implementation produces the reported answers), joins
  provider cost by `decision_id` from the receipts and writes `compare-table.md` / `compare-full.json`.

### Live wiring: the finding-signals tap (evidence-only)

- **`finding_triage` has no live caller inside `hermes-oss-pr-daily.mjs`** - the collapsed lane is reached only by replays. The
  real live finding events are the runner-side semantic gate (`oss-pr-semantic-enforce.mjs`), so the tap belongs there: after
  the gate record is appended, `tapFindingSignals()` (new `oss-pr-finding-signals.mjs`) asks hosted Jev the typed set for each
  finding and appends to `oss-pr-daily/finding-signals.jsonl`. The returned rows are DISCARDED: `status`, `verdict`, `findings`,
  `reason`, `drafted` and the function's return value are untouched, and a tap failure is swallowed.
- **Prove decision-neutrality by running the live gate function twice, tap on and off** (stub `exec`/`run`; `--gate-replay`) and
  asserting the returned record AND the recorded `gh` call list are byte-identical. The OFF arm must write 0 rows and the ON arm
  exactly one per finding - otherwise the control is not a control.
- **Read the kill switch at CALL time, not import time.** `const ENABLED = process.env...` evaluated at import makes an env
  toggle useless inside a long-running process and silently disables the ON/OFF control arm (symptom: both arms wrote rows).
- **The `/decide` response carries no spend.** Join `cost_usd`/`input_tokens`/`output_tokens` from the sidecar receipt by
  `decision_id` (`~/.hermes/logs/decide/<date>.jsonl`), or the tap row's provider cost is silently null.
- **Prove no mutation with a read-only before/after snapshot** of the real PRs (`state`, `isDraft`, `headRefOid`, `updatedAt`,
  review/comment counts) around the run; the tap must never appear in the `gh` call list.
- **Keep the prospective sample separate from replays.** `--report` aggregates by origin and excludes `gate-replay`/`self-test`/
  `from-file`; only `create-pr`/`review-fix`/`worker`/`live-open-prs` count toward the promotion bar, which needs
  accepted-wrong = 0 over a real sample. Never tune finding_triage from the 9-row corpus.

## Semantic gate failures: classify before you act (code vs context vs infra)

Full detail: `references/semantic-gate-lifecycle.md` (classes, bounded expansion, repair loop, loop breaker, proof).

The runner-side gate (`oss-pr-semantic-enforce.mjs`) classifies every non-PASS verdict as
`CODE_FINDING | CONTEXT_INCOMPLETE | POLICY_FAILURE | EXTERNAL_CONSTRAINT` (`classifySemanticFailure` in
`oss-pr-semantic-review.mjs`). **Only `CODE_FINDING` is evidence about the code.**

- `required omission` / body-cap / missing symbol-or-range / truncation / NEED_CONTEXT / `expand_failed` -> CONTEXT_INCOMPLETE
- reviewer crash, malformed reviewer output, nonce mismatch, review cap, provider violation -> POLICY_FAILURE
- head moved, PR closed/merged, fetch/network/git failure -> EXTERNAL_CONSTRAINT

Rules that keep this from stranding good PRs:

- **Never draft (`gh pr ready --undo`) and never repair for anything but `CODE_FINDING`** (sole exception: a genuine
  `provider_violation`). A packet that omitted required context means the reviewer never saw the code, so its
  "findings" are `deferredFindings` evidence, not findings. Ledger rows say so: `status: context_incomplete` /
  `policy_failure` / `external_constraint` plus `draftSkipped`.
- **Exactly one bounded expansion round, then escalate.** The runner fetches the packet's bounded `path:line-range`
  omissions before the first review, or honours a reviewer NEED_CONTEXT request; either way a FRESH reviewer process
  sees the expanded packet and the first pass is discarded. `expandPacket` refuses a second round (`expand_failed`),
  and an unbounded/malformed request stays `unresolved` -> CONTEXT_INCOMPLETE (escalate, never guess).
- **An existing PR is not a reason to stop.** `recoveryDecision launched=false` is only correct when the reviewer
  supplied no actionable defect; `runSemanticRepairPass()` repairs the SAME branch, pushes, verifies the remote head,
  then re-gates fresh.
- **Loop breaker, class-separated**: `semantic_code_finding` vs `semantic_context_omission`; occurrence 1 repair,
  2 root-cause repair, 3+ `REPEATED_ISSUE_LOOP` (`watch`, owner repo-policy).
- **Legacy class-less ledger rows are non-code** (`semantic_gate=context_incomplete` -> `watch`), never a code finding.
- **Proof**: `node test-semantic-lifecycle.mjs` + `hermes-oss-pr-daily.mjs --self-test-semantic-lifecycle` (60
  assertions, both arms, includes the recorded A2 fixture).

## Pitfalls

- **Never declare lane config consts below the top-level flow.** The lane's create/fix/watch blocks execute at their
  source position, so a `const` declared ~2000 lines below a helper that the flow calls throws
  `Cannot access 'ossPushRepoOwner' before initialization` (TDZ). That crash silently killed lane-side pushes and fix
  prompt builds. Keep push-transport config (`ossPushKeyDir`, `ossPushRepoOwner`) in the early config block, and after
  moving anything prove it with a real `--dry-run --watch-pr <url>` run, not just `node --check`.
- **Interactive ssh is not the cron env.** Running the lane by hand without the cron env falls back to the `claude`
  engine (cron sets `HERMES_OSS_PR_ENGINE=hermes`) and produces `claude_auth` failures production never sees. Set the
  engine explicitly (or copy the cron env) before calling a hand-run lane pass "live proof".
- **`--dry-run --watch-pr <url>` still launches fix cycles**; only the `run`-gated `attemptConflictRepair`/fix path
  respects dry-run. Do not use watch mode as a read-only probe against a live PR you do not intend to touch.
- **`browser_exec` context**: `terminal` and `hermes_tools` are NOT available inside `browser_exec`. Use `execute_code` for shell commands.
- **Git Push Failure**: PR creation will fail if the head branch is not pushed to a remote accessible to GitHub. Push to `fork` and use `--head fork_user:branch`.

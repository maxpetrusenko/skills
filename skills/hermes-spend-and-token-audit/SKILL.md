---
name: hermes-spend-and-token-audit
description: Use when auditing agent token spend or a provider bill, or when checking that a token-saving change is really live and working. Ranks every AI line item (Hermes state.db, coding-agent CLI transcripts) and separates cash from quota.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, cost, tokens, spend, state-db, deepseek, budget, audit]
    related_skills: [hermes-agent-operations, hermes-config-provider-diagnostics, multi-host-hermes-orchestration]
---

# Hermes Spend & Token Audit

## Overview

Use this whenever the question is about money or token volume: "did we really cut our
spend", "why is the balance draining", "which lane/machine burns the most", "what is
this config change actually saving", "can we save tokens in <agent CLI> too".

The scope is every agent line item, not just Hermes. Coding-agent CLIs (Claude Code,
Codex) keep their own per-call usage on disk and bill through their own credential, so a
Hermes-only audit measures whichever line item you happened to look at first. Rank the
line items before optimizing any of them: the coding-agent line is typically an order of
magnitude above the Hermes provider line, and a session that tunes the small one has
answered the wrong question.

Hermes reports two token-based numbers of its own (total tokens, `estimated_cost_usd`).
Both can move in the opposite direction of the wallet, so the whole job is to answer
from the provider balance and then explain the movement with token CLASSES. A session
that reports "tokens down 56%" while the balance is flat has not answered the question —
it has restated the artifact Max is already skeptical about.

Companion skills: config edits and their liveness live in `hermes-agent-operations` /
`hermes-config-provider-diagnostics`; cross-host layout in
`multi-host-hermes-orchestration`. This skill owns the numbers.

## Procedure

1. **Get the wallet series first — from the sampler, then history.** Read
   `~/.hermes/data/spend_samples.jsonl` (15-min samples: balance + cumulative per-host
   counters for this Mac and the mini) and run `~/.hermes/scripts/hermes_spend_report.py`
   for interval burn with top-up detection. Only fall back to mining `total_balance` out of
   session history (`scripts/spend_windows.py --balance`) for windows the sampler does not
   cover: that source stamps a message's timestamp onto whatever balance the message QUOTED,
   so it manufactures readings. Drop repeated values and any interval under ~0.125h.
2. **Pick top-up-free windows to compare.** The series must decline monotonically between
   the two readings — a top-up inside the window destroys the delta. Compare equal-length
   windows on both sides of the change and normalize: `delta / hours * 24` = `$/day`.
   Quote the two readings, their timestamps, and the resulting `$/day` for each side.
   Re-probe the live balance when the audit ENDS (`curl -s <provider>/user/balance`, no auth
   header when a vault proxy injects the key): a top-up can land mid-audit and silently
   reverse a runway conclusion.
3. **Split the same windows by token class and lane** (`scripts/spend_windows.py --window A B`):
   fresh input, output, cache reads, split by `sessions.source` (`cli` / `subagent` / `cron`)
   and by model/provider. Then the per-call view that actually answers "are we more
   efficient": fresh input per call, cache reads per call, output per call, cache hit rate,
   and indexed `$/1k calls` from real prices. Quote the call COUNT beside them, as calls/day
   calls/day rather than a window total — a volume drop reads as an efficiency gain in every other
   column, and an unequal-window total can be made to read as either a gain or a loss.

   Then decompose the per-call number into STRUCTURAL and addressable parts before pricing any
   context lever: the system prompt from `system_prompts` (hash join on
   `sessions.system_prompt_hash`), plus `protected_tail_tokens` from the telemetry, against the
   per-call class. The structural part is what no pruning or compaction setting can reach, and it
   is routinely the majority on a large-window model. Run `~/.hermes/scripts/ctx_audit.py
   attribution` and `... prefix` for the per-tool split and the floor; see
   `references/compaction-and-threshold-cost-model.md`.
4. **Explain the delta with classes, not totals.** State plainly which class fell and
   whether that class carries the bill. Then name the mechanism (see the pitfall list)
   or say the movement is volume, not efficiency.
5. **Check every host on the same key before concluding** (rules 3 and 12).
6. **Reconcile against the provider's own usage page** when the ask quotes one — Max often
   pastes the dashboard screenshot. Sum the fleet's `session_model_usage` for that provider
   over the same window and state the percentage it accounts for: >90% means the page IS the
   fleet bill and needs no second source, a big remainder means another consumer shares the
   key. That page's single window is a price sanity check, not a trend — it holds no
   before/after.
7. **Rank the next levers by class touched**, with the expected effect on the classes that
   carry the cash, and say which levers are not worth the time.
8. **When the ask includes a second-model review, hand it RATES, CLASSES and the raw
   readings — never window totals alone.** A reviewer fed totals will "correct" you with an
   artifact of your own framing (a volume increase that exists only because the windows are
   unequal), and a reviewer with no source access cannot check the compression floor or which
   provider bills the aux calls. Verify every correction it returns against the data and tell
   Max which were right, which were wrong, and the mechanism — an undispositioned review is
   just a second opinion. Run it read-only against a context-pack file it can Read, from a
   scratch cwd, so it cannot roam the home directory for secrets.

## Rules (always on)

1. **Convert every class to cash with the provider's own price vector; never pre-label a
   class free.** A cache read is ~10% of a cache-miss input token on DeepSeek, but this
   fleet's cache:fresh ratio runs ~70-90:1, so the cached class is 97%+ of TOKENS — which is
   NOT its share of DOLLARS. Derive the dollar share only as the sum of (per-call class ×
   price) over classes; measured that way the cached class is ~70-80% of modelled spend,
   with fresh input and output splitting the rest. Never infer composition from
   `dashboard cost ÷ dashboard tokens` equalling a single published price: that quotient is
   a blend of all three classes and can land on the off-peak cache-hit rate by coincidence,
   which is how a token share gets misquoted as a dollar share. Price fresh / cache-read / output per host, peak vs off-peak, and say
   which class carries the money. A fall in TOTAL tokens or cache reads is still not money
   saved by itself — but do not invert the error either: on a large-context fleet the cached
   class is the largest single line the lever table must price, at whatever share the
   per-class arithmetic gives it.
2. **Same-length windows, normalized per day, and label the day type.** A 28h window against
   a 24h one, or a partial day against a full day, manufactures improvements. The same rule
   governs VOLUME: compare calls/day and sessions/day, never raw totals drawn from unequal
   windows — a raw "sessions 552 vs 141" pair reads as a collapse when the rates are 38/day
   vs 31/day. And when $/day is the headline, state which windows are weekday and which are
   weekend before comparing: a weekend-inclusive average can halve the number and hide a
   weekday burn that is flat or rising.
3. **A provider key shared between hosts invalidates a single-host ledger.** Fingerprint the
   credential on each host before attributing spend — hash only, never print the value:
   `grep -h '^<PROVIDER>_API_KEY' ~/.hermes/.env | sha256sum | cut -c1-16` (run locally and
   over `ssh mini`) and query each host's own `state.db`. Matching fingerprints mean the
   machine you are sitting on is only part of the bill, so any "we saved X" measured on one
   host is structurally wrong. Note the host's own non-shared providers too (its Gemini /
   MiniMax rows bill elsewhere and must not be added to the shared-key delta).
4. **`estimated_cost_usd` is a model, not a payment.** It uses Hermes' price vector and
   can sit tens of percent off the wallet in either direction. Quote it only as an
   annotation next to the cash number, and when they disagree say which is which.
5. **Context-shrinking config edits are not automatically savings.** Lowering
   `compression.threshold` compacts far more often, each compaction rewrites context and
   invalidates the prompt cache, so fresh input per call rises while total tokens fall.
   Always report compaction events/day alongside the total — a jump from single digits to
   dozens per day is churn, not efficiency. Note the config diff direction: a
   `config.yaml.bak-<name>-<stamp>` file holds the state that was REPLACED, so diff the
   backup against the current file to learn what the change did, not the reverse. To DATE a
   setting's change, grep it across every `config.yaml.bak-*` in mtime order: the newest
   backup still holding the old value and the oldest holding the new one bracket the edit. Two more things must be checked
 before pricing the churn: which provider bills the summaries (`task='compression'` rows
 carry their own `billing_provider`, usually an `auxiliary.compression` model rather than
 the wallet under audit), and what each event costs in wall-clock (`total_duration_ms` in
 the `agent.log` compression telemetry). Churn is a time cost and a re-prefill cost, not
 necessarily a line on this bill. See
 `references/compaction-and-threshold-cost-model.md`.
6. **Do not sum or compare cron's `usage_audit.jsonl` with `state.db`.** They are different
   accounting shapes; `usage_audit` `prompt_tokens` is an order of magnitude above what
   state.db attributes to the same runs. Use each within its own series only.
7. **Reconcile before reporting.** Re-sum the breakdown and assert it equals the aggregate
   query. A mismatch means the queries used different WHERE clauses (integer epoch column
   compared against a `strftime()` string, or a UTC vs `localtime` day boundary) — fix and
   re-run rather than reporting the first number that looked right.
8. **Rank levers by the class they touch, and let the measured split name the class.**
   Shrinking per-call context is a real cash lever when the cache:fresh ratio is huge
   (rule 1); on a small-context workload output and fresh input lead instead. Never carry a
   prior about cron — MEASURE it per host. On this fleet the mini's cron lane has ranked
   FIRST by `$/day` (roughly three quarters of that host's estimated spend, one job on top
   of the ranking) while the Mac's cron was cents, so a "cron is never where the money is"
   assumption sends Max to optimize the wrong host, and on the mini the answer he wants is a
   JOB NAME, not a lane. Settle it per host: per-source, per-task and per-billing-provider
   classes over the window, then the cron sessions ranked by the job id embedded in the
   session id against that host's own `cron/jobs.json`.
9. **Rank the line items before optimizing one of them.** Total agent spend = Hermes
   provider bill(s) + coding-agent CLI bills + any hosted lane. Use the same wall-clock
   window for every line item and quote them side by side; a lever that halves the smallest
   line is not the finding, and the biggest line is usually invisible in `state.db`.
10. **Credential precedence decides whether identical work is cash or quota.** An API key
    present in a process's environment silently outranks a subscription login, so the same
    workload bills per token from one shell and is absorbed by the plan from another. Probe
    the CLI's own auth surface with and without the key (`env -u <KEY> <cli> auth status`)
    before attributing dollars, and check what every harness exports into child processes —
    a key living in a shared env file bill-izes every lane that inherits it.
11. **Per-call usage in a local transcript beats any model.** When the agent CLI records
    usage per API response (cache writes split by TTL, cache reads, output incl. thinking,
    sidechain flag), read it and calibrate your own arithmetic against the CLI's reported
    cost before quoting a number. See `references/claude-code-transcript-forensics.md`.
12. **Price a context lever against its ceiling, and against the cache break it causes.** A
    pruning / micro-compaction / threshold change can only reach the share of the per-call class
    that is NOT structural (system prompt + tool schemas + protected tail), so state that ceiling
    as a percentage before proposing it — "pruning saves tokens" is not a claim; "pruning can
    reach at most ~27% of 93K cache reads/call, and only by breaking the prefix" is. Every one of
    these mechanisms rewrites sent history, and the compressor's own code says a commit breaks
    the prompt cache, so a reclaim smaller than the cached prefix it invalidates is a LOSS even
    though context got smaller. Rank them by what they answer: stalls and event count for
    latency, the addressable share for cash — and say which levers are cents a day.
13. **Prove a mechanism is REACHABLE at its call site before spending days on its experiment.**
    A knob that is parsed, wired and documented can still be unreachable in the path that matters:
    the proactive tool-result prune is called only from the `elif agent.compression_enabled:` leg of
    the preflight compression decision (`agent/turn_preflight.py`), so it runs on turns where
    compression does NOT run — below the compaction threshold, which is exactly where a prune is
    wanted, but a config that assumed "prune always runs first" would be wrong. Grep the single
    caller, read the branch condition, and state the reachability in the plan. Do the same for a
    gate: a `min_reclaim`-style floor must be able to pay for the cache break the commit causes.
14. **When a shipped posture path exists, price it before adopting it — the cost may be in a
    different leverage.** `agent.coding_context: focus` is the intended way to compact the skills
    index, but it also collapses the platform toolset to the coding set, and the measured index
    saving was 2.2K tokens/call against a tool surface the workflow depends on. Read the gated
    resolver (`agent/coding_context.py`) to see what else the same flag controls, then measure the
    saving with the real renderer (`build_skills_system_prompt(compact_categories=...)`) instead of
    assuming the all-names-only figure is what the path delivers. Preferring an existing path is
    right only after its second-order effects are priced.

15. **"Is it switched on" is three separate questions — loaded, executed, effect — and never let one
    stand for the next.** LOADED = the value the running agent actually resolves, not the file text:
    `~/.hermes/hermes-agent/venv/bin/python -c "from hermes_cli.config import load_config; print(load_config()['compression'])"`.
    EXECUTED = evidence a commit really happened (for the proactive prune: sessions carrying the persisted
    `_proactive_prune_rearm_tokens` mark, zero `prune:*` no-op reasons, zero failed DB commits — all of it in
    `ctx_audit.py prune`). EFFECT = the metric the lever was bought for, normalized per 100 calls and quoted
    next to the lever's own cost (compactions/100 calls, blocked minutes/day) — never the absolute event count
    of a single day whose volume moved. An armed, committing lever whose target metric is flat while its stall
    time is up is a real and common state; report it in exactly those terms and hand over the revert command
    (`hermes config set compression.proactive_prune_tokens 0`) and the date the verdict gate runs. Never answer
    "yes, we're doing it" from the executed column alone.
16. **To audit a saving claimed inside an agent you do not control, read the executed artifact, not the intent.**
    Which model actually did the work comes from the transcripts (`message.model` cross-tabbed with
    `isSidechain`), not from a plan, a config value, or a binary on `PATH`: `ccr` on PATH with no
    `~/.claude-code-router/` directory is not wired, and a routing setting that is absent means the subagent
    lane simply ran the expensive model too — so the half of the claim that is about the provider can fail
    while the half about a cheaper model passes. Apply the same test to instruction and rule levers: they have
    effect only at the runtime's own discovery path (`~/.claude/CLAUDE.md`, the AGENTS.md chain); a compiled
    `generated/` tree that a proof-gated installer refuses to install has zero effect, and "we built it" is the
    wrong sentence for it. Grade the claim in halves and name which half held.

17. **Report the runway beside the burn, and treat a near-empty wallet as the FIRST finding.**
    The series that gives `$/day` also gives the runway (`balance / $/day`, in hours). When it
    is single-digit hours, lead with it: at that point the fleet's cron jobs start dying
    mid-task, and a top-up outranks every efficiency lever in the report — presenting levers
    without the runway is what lets a spend "cut" land on a wallet that is already empty.

## Answer shape

Lead with the verdict and the cash number, then the class table for both windows, then the
one mechanism that explains it, then ranked levers. Name the specific readings and
commands behind each number so Max can re-run them. Do not pad with methodology — he asked
whether the spend went down, so that answer comes first.

## Support files

- `scripts/spend_windows.py` — per-day and per-window token classes by source/model, cache
  hit rate, fresh input per call, compaction churn, balance series with `$/day` between
  consecutive readings. `--home` to point at another Hermes home (e.g. the mini's).
- `~/.hermes/scripts/ctx_audit.py` (installed, not shipped here) — `baseline` (per-lane classes
  and caller-normalized rates), `lanes`, `attribution` (`--days`; tokens entering history by
  tool, with the share compaction already retired), `compaction` (events, duration, blocked
  minutes/day, summarized-window size), `prefix` (per-lane system-prompt size and hash churn
  from `system_prompts`), `prune` (proactive-prune commits via the persisted
  `_proactive_prune_rearm_tokens` mark in `sessions.model_config`, `prune:*` no-op reasons from the
  log, and the soft-archived row trail), `gates --since --until [--base-since --base-until]`
  (per-lane PASS/FAIL against a frozen baseline: compactions, blocked minutes, cr/call, fresh/call,
  $/1k, calls/session, quality counters; prints INSUFFICIENT instead of PASS on thin volume).
  Every window is explicit timestamps — never "last N days".
- `references/state-db-and-balance-recipes.md` — schema, copy-paste SQL, the sampler-driven
  balance series, provider-dashboard reconciliation and change-dating recipes, accounting
  traps, and the lever table with which class each one touches.
- `references/compaction-and-threshold-cost-model.md` — what `compression.threshold` really
  does (per-window percentage, the 512K raise-only floor, the 64K token floor), the
  `agent.log` compression telemetry that proves which trigger fired and prices the churn in
  wall-clock, which provider bills the summaries, the pruning knobs that reclaim context
  without an LLM call, and whether lowering the threshold is a cash win.
- `references/claude-code-transcript-forensics.md` — costing a coding-agent CLI from its own
  transcripts: usage fields, price/cache-write table, cash-vs-quota billing markers, the
  knobs that exist (`--max-budget-usd`, `CLAUDE_CODE_SUBAGENT_MODEL`, effort/thinking), and
  and the daily ledger cron. Installed runners: `~/.hermes/scripts/claude_code_spend_report.py`
  (`--by day|hour|model|project|session`, `--billing`, `--calibrate`) and
  `~/.hermes/scripts/claude_code_daily_rollup.py`.

  Installed on this Mac and used first every time: `~/.hermes/scripts/hermes_spend_sample.py`
  (15-min sampler → `~/.hermes/data/spend_samples.jsonl`; balance + cumulative local AND mini
  counters by source and task) and `~/.hermes/scripts/hermes_spend_report.py` (interval burn
  with top-up detection, `SEAM_MIN_HOURS` artifact guard, per-day rollup).

## Pitfalls

1. Answering from `hermes insights` / `estimated_cost_usd` because it is one command away.
   It is the artifact that disagreed with the wallet in the first place.
2. Comparing windows that contain a top-up, or a top-up that is not labeled as one. Scan
   the series for a rise before computing deltas.
3. Treating a fall in total tokens (or cache reads) as money saved.
4. Missing that another host spends the same key — always fingerprint before concluding.
5. Reporting a per-model breakdown without re-summing it against the day aggregate; the two
   disagreed in practice because of a date-boundary difference.
6. Blaming cron/`usage_audit` volume for a bill it does not own. The accounting-shape half is
   real (`usage_audit` is not summable with state.db), but the "small share" half is
   host-dependent and was wrong for the mini: on a host that exists to run a cron fleet, cron
   is the dominant line. Rank it per host by `$/day` before dismissing it, and rank the jobs
   inside it by id, so the answer names a job rather than a lane.
7. Quoting the credential's value instead of its hash when proving key sharing.
8. Answering "did we save money" from the provider you were already looking at. Enumerate
   the other agent line items first; the biggest one (a coding-agent CLI) does not appear in
   `state.db` at all.
9. Reading a subscription session's API-equivalent cost as a bill. It is the counterfactual
   that sizes what the plan absorbed; only sessions that recorded a real per-request cost
   were billed in cash.
10. Assuming which credential a lane used because a key exists in an env file. What matters
    is whether the key is in THAT process's environment; probe the CLI's auth output.
11. Believing a balance series mined from session history. A message reciting an older
    balance creates a reading at a NEW timestamp, and the interval around it shows an
    impossible drop (repeated `10.22`/`20.18`-style values are the tell). Cross-check every
    mined interval against the sampler before quoting it.
12. Calling a single-host improvement fleet-level. Grep the setting under test on EVERY
    host's own `config.yaml` first — an audited change was live on the Mac while the mini
    still ran the old value, so the fleet delta was a Mac win plus a remote regression.
13. Reading a dollar share off a token share, or off the provider page's blended $/M. Cache
    reads are ~97% of tokens and ~70-80% of dollars; only per-class × price gives dollars.
14. Treating `session_model_usage` as per-call data. It is a (session, model) AGGREGATE —
    `MIN/MAX(cache_read_tokens)` per session returns per-model sums, not a per-call floor or
    ceiling; only `SUM(class)/SUM(api_call_count)` over a window is a per-call mean.
15. Assuming the configured compression threshold is the one in force. Below a 512K window
    the effective value is raised to 0.75, so a carefully chosen low value can be inert;
    confirm with `effective_threshold` in the log telemetry, never from the config file.
16. Assuming compaction cost lands on the provider being audited. The summaries bill to
    whatever `auxiliary.compression` names; the audited wallet pays only the post-rewrite
    re-prefill (fresh input per call up, cache reads per call down).
17. Truncating a content-addressed key before reusing it. A stored `system_prompt_hash` printed
    short and then queried as if it were the key returns zero rows and looks like "this prompt
    does not exist" — carry the full hash, or match it with `LIKE '<prefix>%'`.
18. Quoting a prefix/floor measurement taken in a different skills regime. The rendered system
    prompt is a function of what is installed: a bulk skill pack can take it from ~73K to ~211K
    chars, so after it is removed the old number is planning fiction. Re-measure on a current
    session and check how many SKILL.md files are on disk before believing a floor.
20. Assuming a "demote / disable / archive" knob is equivalent to the others. Demotion keeps the
    entry discoverable and loadable; `skills.disabled` / `skills.platform_disabled` REMOVE the
    skill — `skill_view` refuses it and `skills_list` hides it. Never trade reachable capability
    for a cents-a-day prefix saving, and check which one a knob actually does before proposing it.
21. Quoting the all-categories names-only index figure as the saving a gated path delivers. The
    shipped deny-list reaches only the non-coding categories it names; on a broad index that is a
    fraction of the theoretical number. Measure the actual flag, not the maximal one.
22. Judging an experiment window by eyeball. Run `ctx_audit.py gates` against the frozen baseline
    arm: a window with too little volume must read INSUFFICIENT, never PASS, and the baseline must
    be the arm immediately preceding the change (after an accepted change, freeze the new one).
23. Assuming a high-volume lane is "overhead-bound" before decomposing it by calls per session.
    On this fleet the subagent lane looked like it might be full of 1-3 call throwaways; the actual
    distribution was median 35 calls/session with 86% of all calls in sessions of 26+, so the lever
    was round-trips per session (a handful of tools, mostly terminal, repeated), not culling spawns.
    Run the calls-per-session histogram and the tool mix before proposing a cut, and price each
    removed call at the lane's full per-call cost (prefix + protected tail), not at zero.
19. Reporting a compaction/pruning change's token effect without the time it buys. "Compacted
    more often" is only a verdict once it is priced in blocked seconds/day (events × duration)
    beside the call-based rework proxy (calls per user turn, per session) — falling calls-per-turn
    means the churn is not causing thrash even when events/day is high.

## Verification checklist

- [ ] Cash answer comes from a provider balance delta over a top-up-free window, quoted with
      both readings, their timestamps, and `$/day` for each side.
- [ ] Both windows are the same length and normalized per day.
- [ ] Classes reported: fresh input, output, cache reads — with the billable sum explicit.
- [ ] Cache hit rate and fresh input per API call reported next to the token totals.
- [ ] Compaction events/day reported when a compression/context setting changed.
- [ ] Key fingerprint compared across every host that might spend the same key.
- [ ] Per-model breakdown re-summed against the aggregate (reconciled, or the mismatch
      explained and fixed).
- [ ] Levers ranked by class touched, with the ones that do not touch the bill named as such.
- [ ] Every agent line item in the same window is ranked next to the provider bill, coding
      agents included.
- [ ] Coding-agent dollars are split into cash (per-token billing) and quota (subscription),
      with the auth probe quoted for each surface.
- [ ] Any cost arithmetic is calibrated against the CLI's own reported cost for at least two
      sessions, and the residual explained.
- [ ] A pasted provider usage page is reconciled against the fleet ledger filtered by
      `billing_provider` across hosts, with the % accounted for stated.
- [ ] Per-call classes (fresh, cache reads, output per call) and the call count are quoted
      for both windows, plus the per-day spread inside each window — not just the average.
- [ ] The setting under test was grepped on every host's own config before the result was
      called fleet-level.
- [ ] Live balance re-probed at the end of the audit, so a top-up that landed mid-audit is
      named rather than discovered later.
- [ ] Dollar shares derived from per-call class × price, never from token shares or a
      blended $/M.
- [ ] Compaction accounting names the provider that bills the summaries, the events/day, and
      the wall-clock cost per event (events/day × duration), not the event count alone.
- [ ] Volumes compared as rates (calls/day, sessions/day) with weekday/weekend labeled on
      every $/day figure.
- [ ] Any second-model review's corrections are each verified and explicitly adopted or
      rejected in the answer.
- [ ] The per-call class is split into structural (system prompt + protected tail) and
      addressable tokens, with the structural share stated as a percentage.
- [ ] Every context lever is priced against that addressable share AND against the prompt-cache
      break it causes, not just against the tokens it removes.
- [ ] History growth is attributed by tool (messages.token_count grouped by tool_name) with the
      median/p95 shape quoted, not only the class total.
- [ ] Config values under test were confirmed loaded for the measured window (compression
      settings are read at agent init, so a reload is required for a new value to be live).
- [ ] The mechanism under test was traced to its single call site and its reachability stated
      from the branch condition, not from the config surface alone.
- [ ] A lever under test was verified in all three states — loaded (value the running agent resolves),
      executed (commit evidence), effect (target metric per 100 calls plus the lever's own stall/cache cost) —
      with the revert command and the verdict gate named.
- [ ] Cross-agent savings claims were graded from executed artifacts (the model stamped on the messages, the
      file present at the runtime's discovery path), not from intent, a repo artifact, or an installed binary.
- [ ] The experiment's verdict comes from `ctx_audit.py gates` against the immediately preceding
      arm, with quality counters and blocked minutes beside the token classes.

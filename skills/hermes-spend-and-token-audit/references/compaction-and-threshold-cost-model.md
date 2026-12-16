# Compaction & Threshold Cost Model

Depth for the question "is our compression/context config saving money or just burning time".
Read the source before theorising: `~/.hermes/hermes-agent/agent/context_compressor.py` (and
`agent/model_metadata.py` for the window table) is the only authority on what a configured
value does. Import agent modules with the shipped interpreter,
`~/.hermes/hermes-agent/venv/bin/python` — the system `python3` cannot import them (`No module
named 'yaml'`), and importing the real builder is how you measure a prompt tier offline instead
of estimating it (e.g. rebuild the skills index and compare the shipped size against the
names-only rendering before proposing a prefix trim).

## What the threshold actually does

- The trigger is a PERCENTAGE OF THE MODEL'S WINDOW, not an absolute token count:
  `_compute_threshold_tokens(context_length, pct, max_tokens)` =
  `(context_length - max_tokens) * pct`, floored at `MINIMUM_CONTEXT_LENGTH` (64,000) and
  capped at 85% of the effective window when that floor is the binding term.
- `_effective_threshold_percent(context_length, pct)` is raise-only: below
  `_SMALL_CTX_WINDOW_LIMIT` (512,000) it returns `max(pct, 0.75)`. A deliberately low value
  is therefore INERT on any model registered under 512K — the session compacts at 75% of the
  window, the opposite of the intent. A raise-only floor exists because at small windows the
  incompressible floor eats the reclaimed headroom and compaction re-fires every turn or two.
- `agent/model_metadata.py` holds the window table, longest-key-first, so a bare `deepseek`
  catch-all (128K) does not shadow `deepseek-flash` / `deepseek-chat` / `deepseek-reasoner` /
  `deepseek-v4-*` (1M). On a 1M window a percentage becomes a very small absolute trigger:
  0.15 → 150K, 0.4 → 400K. Changing 0.4 → 0.15 on such a model moves the trigger 2.7x, which
  is why per-call classes shift hard and the setting looks dramatic.
- Consequence to state to the user: the same configured number means different context sizes
  per model. On a huge window, lower = smaller per-call context but heavy churn; on a small
  window the setting does nothing at all.

## Prove which trigger is live, and price the churn, from the log

`~/.hermes/logs/agent.log*` writes one JSON line per compression attempt:

    grep -h 'context compression attempt telemetry' ~/.hermes/logs/agent.log* | tail -5

Fields that answer the audit:

| field | use |
| `effective_threshold` | the trigger that ACTUALLY fired — proves whether the config value or the 0.75 floor is in force |
| `current_estimated_tokens` | context size at the moment of trigger |
| `main_context_limit` | the window Hermes resolved for that model |
| `middle_window_tokens` | how much conversation was summarized; falls as churn rises (a 5x drop means each event is doing far less work) |
| `protected_tail_tokens` | the verbatim tail every call re-pays; the part of the fixed floor the telemetry exposes directly |
| `aux_provider` / `aux_model` / `aux_prompt_tokens` | WHO BILLS THE SUMMARY and how big it was |
| `summary_generation_ms`, `total_duration_ms` | the wall-clock the session is BLOCKED; summary generation is ~96-99% of the total |
| `commit_status`, `trigger_source` | committed vs skipped, auto vs manual |

One-liner for the churn cost:

    grep -h 'context compression attempt telemetry' ~/.hermes/logs/agent.log* \
      | python3 -c "import sys,json;d=[json.loads(l.split('telemetry:',1)[1]) for l in sys.stdin];\
print(len(d),'events','avg_ms',sum(x['total_duration_ms'] for x in d)//len(d))"

Wall-clock price of churn = events/day × `total_duration_ms`. "We spend time compacting
instead of working" is answered with serialized stall minutes per day AND per session (a
dozens-per-day event count spread across many sessions is minutes per session, and that
distinction decides whether the complaint is real). Pair it with a rework proxy computed per
session over equal windows — calls per user turn, calls per session — because a falling
calls-per-user-turn means the churn is not causing thrash even when the event count is high.

## Who pays for the summaries

`task='compression'` rows carry their own `billing_provider`, which is whatever
`auxiliary.compression` points at — usually not the wallet under audit. Check first:

    sqlite3 -header -column ~/.hermes/state.db "SELECT task, billing_provider, model,
      SUM(api_call_count) calls, SUM(input_tokens) fin, SUM(output_tokens) out
      FROM session_model_usage WHERE task='compression' GROUP BY 1,2,3 ORDER BY calls DESC;"

On the audited wallet a compaction therefore costs only the re-prefill: the rewritten context
is a cache miss, so fresh input per call rises and cache reads per call fall. Report those two
movements together — quoting the fresh-input rise alone reads as a regression, and quoting
neither leaves the churn unpriced.

## Is lowering the threshold a cash win?

Do the per-class arithmetic, not the intuition:

- lowering the threshold → cache reads/call fall toward the new trigger, fresh input/call
  rises, events/day rise
- cache reads are ~1/10 the price of a fresh token and 70-90x the volume, so on a
  large-context fleet LOWERING is usually the cash win and raising it back is the expensive
  move: a higher trigger lets context grow all the way up, and the extra cache-read tokens are
  the dominant class (150K → 400K of cached context is roughly +$4 per 1k calls at the
  off-peak cache-hit rate).
- raising the trigger buys back only the stall minutes. So when the complaint is TIME, the
  lever is pruning (below), not the trigger — say that instead of moving the threshold back.

## Knobs that exist

| key | default | effect |
| --- | --- | --- |
| `compression.threshold` | 0.5 | trigger as a fraction of the window (subject to the 512K floor and the 64K token floor) |
| `compression.target_ratio` | 0.2 | how far the summary shrinks the middle window; too low and the next compaction arrives almost immediately |
| `compression.protect_last_n` / `protect_first_n` | 20 / 3 | verbatim tail/head preserved across a rewrite — a bigger tail is a bigger floor every call pays |
| `compression.tail_mode` | `lean` | lean = clamped 2.5%-of-window tail (10K floor / 25K cap); legacy = 0.20 × window |
| `compression.proactive_prune_tokens` | 0 (off) | opt-in DETERMINISTIC, no-LLM tool-result pruning at this token count; pair with `proactive_prune_min_result_chars` (8000) and `proactive_prune_min_reclaim_tokens` (4096). No summary call — but NOT cache-free: see "What the prune actually does" below before enabling it |
| `compression.threshold_tokens` | 256_000 | absolute cap on the trigger; compression fires at the LOWER of ratio×window and this value, clamped to the model's context length. This is the knob that binds on a small window where the raise-only floor makes a ratio inert |
| `compression.micro_compact` | false | fold the oldest un-absorbed exchange into a rolling summary once per turn (`micro_compact_every_n_turns`, `micro_compact_defrag_threshold_tokens` 2000). Ships off, and the defaults file says why: every pass rewrites sent history and breaks the prompt-cache prefix EVERY turn. Only a cadence > 1 is worth pricing |
| `compression.threshold_tokens_cap`, `compression.model_thresholds` | unset / `{}` | per-model overrides for when one percentage across models is wrong |
| `auxiliary.compression.{provider,model}` (+ its `fallback_providers`) | — | who bills the summaries, and how slow: a slow aux model is stall time, not wallet cash. Fallbacks can silently move this lane onto the audited provider |
| `prompt_caching.cache_ttl` | 5m | how long a prefix stays cheap between calls; idle gaps beyond it turn the next call into a cache miss |

## What the prune actually does, and when it is worth enabling

`prune_tool_results_only()` is not "truncate old tool results". It is four deterministic passes:
(1) dedup byte-identical tool results, newest kept, older ones replaced by a back-reference —
this one edits the protected tail too, because it is lossless; (2) summarize non-tail tool
results larger than `proactive_prune_min_result_chars`; (3) truncate oversized `tool_call`
arguments on non-tail assistant messages; (3.5) retire image payloads on all but the newest few.

Gate semantics, all of them load-bearing:

- trigger: `proactive_prune_tokens > 0` AND billed current tokens >= it. A BILLED reading over
  `threshold` bypasses the rearm runway but never the reclaim gate.
- tail protection is by MESSAGE COUNT (`protect_last_n`), not tokens, so one huge result inside
  the tail is protected.
- reclaim gate: prunes only if reclaimed >= `proactive_prune_min_reclaim_tokens`.
- then a runway is persisted on the session: `next_rearm = after + max(reclaimed, trigger,
  min_reclaim)`. That is the amortization — consecutive tiny prunes cannot happen.
- CAPABILITY GATE: without `session_db.archive_and_compact` every prune is a SILENT no-op
  (warned once as `prune:store_cannot_persist`). Verify the store method exists before concluding
  a prune "did nothing", and watch for `prune:reclaim_below_minimum`, `prune:nothing_eligible`,
  `prune:tail_only` in the log.

Cost rule: the compressor's own comment says a prune commit breaks the prompt cache "so it
requires min_reclaim_tokens and a full regrowth runway". Therefore price it as
(reclaim gained) vs (one prefix break) before enabling: a 4K reclaim on a 100K+ cached prefix is
a loss, which is why an audit that wants to measure this should start at a trigger well under the
compaction threshold with a reclaimed floor in the tens of thousands, not the 4096 default.
Judge it primarily on stall minutes and compaction count (that is the complaint it answers); its
cash effect is bounded by the addressable slice above, i.e. cents-to-low-dollars per day.

Where the compressor reads this config matters: it is passed at agent init
(`agent/agent_init.py` `_parse_compression_config`), so an edited `config.yaml` needs a reload
before any measurement — a "no effect" reading on a live session is usually an un-reloaded value.

## Verify the prune in three states (armed / committing / effective)

The prune's own telemetry is the execution evidence, and it is separate from the effect:

    cd ~/.hermes/scripts && python3 ctx_audit.py prune --days 1      # commits + no-op reasons
    cd ~/.hermes/scripts && python3 ctx_audit.py compaction --days 1 # events by lane + rate + stalled minutes

| state | evidence |
| --- | --- |
| armed | the resolved config — import `load_config` with the venv python and print the keys under test, never read `config.yaml` text |
| committing | sessions carrying the persisted `_proactive_prune_rearm_tokens` mark; `prune:*` no-op reasons (none = nothing was refused); failed DB commits (0) |
| effective | compactions/100 calls and blocked minutes in the same window, against the arm that preceded the change |

Rules for reading it:

- The rearm mark exists only where a commit actually landed, so a session without one means "no commit in
  that session", never "broken". Count sessions WITH the mark and their median runway (`next_rearm = after +
  max(reclaimed, trigger, min_reclaim)`), and do not present the runway as tokens saved.
- Normalize the effect per 100 calls. Fleet volume swings by multiples between days (one audited day ran
  ~8,100 calls against a ~3,200/day baseline), so a day-total against a 4-day total can be made to read as
  either a win or a loss; the rate is the only comparable figure and it is what makes "flat" visible.
- A correct first-day reading can be: committing (dozens of sessions with a live mark, zero no-ops, zero
  failed commits) while compactions/100 calls is unchanged and blocked minutes rose — i.e. the mechanism is
  running and has not bought anything yet. Say that, do not round it to "working".
- The verdict belongs to `ctx_audit.py gates` against the frozen preceding arm on its scheduled run; a live
  eyeball mid-window is a status report. State the revert (`hermes config set compression.proactive_prune_tokens 0`)
  and the gate date in the same answer.
- Expect the mechanism to look like a loss until it wins: every commit breaks the prefix, so the honest
  first-pass column set is reclaim vs one prefix break, compactions/100 calls, and stalled minutes/day.

## Accounting traps

- `session_model_usage` is a **(session, model) aggregate**, not per call.
  `MIN/MAX(cache_read_tokens)` per session returns per-model sums, not a per-call floor or
  ceiling. Per-call means are valid only as `SUM(class)/SUM(api_call_count)` over a window.
- Compaction events live in two places that are not the same quantity by design:
  `messages._compressed_summary=1` (one row per committed rewrite, groupable by
  `sessions.source` to see which lane feels the churn) and the `task='compression'` usage rows
  (aux calls, retries included). Count events from messages, price them from the usage rows,
  and never treat the counts as equal.
- The fixed floor (system prompt + tool schemas + skills index) survives every compaction and
  is the one cost the threshold cannot shrink. It IS queryable: `sessions.system_prompt_hash`
  joins to `system_prompts(hash, prompt)` (one row per DISTINCT prompt; the session stores only
  the hash), so a stored prompt is the real rendered system prompt for that session. Do not
  estimate the floor with per-session MIN/MAX on `session_model_usage` — that query shape
  returns per-model sums (see above).

## Decompose the floor before pricing any context lever

Two queries give the whole floor, and both are cheap:

    sqlite3 ~/.hermes/state.db "SELECT s.source, LENGTH(p.prompt) chars, COUNT(*) sessions
      FROM sessions s JOIN system_prompts p ON p.hash=s.system_prompt_hash
      WHERE s.started_at >= <epoch> GROUP BY 1,2 ORDER BY chars DESC;"
    grep -h 'context compression attempt telemetry' ~/.hermes/logs/agent.log* \
      | python3 -c "import sys,json;[print(json.loads(l.split('telemetry:',1)[1])['protected_tail_tokens']) for l in sys.stdin]"

Then split one stored prompt by its own section headers to size each tier (SOUL / execution
rules / tool guidance / memory + user-profile snapshots / skills index / timestamp line).
`## Skills (mandatory)` + `<available_skills>` is normally the single biggest tier — 49K of a
73K-char prompt was 68% of the floor in one measured audit — and the index is serialized
deterministically (`sorted()` categories and entries, snapshot-cached to
`~/.hermes/.skills_prompt_snapshot.json`), so it is a stable-cache tier, not churn.

**Structural floor = system prompt + tool schemas + `protected_tail_tokens`.** Everything
below it is unreachable by any pruning or compaction change: an audited session ran 93K cache
reads/call with an 18K prefix and a 33-41K protected tail, i.e. ~61% structurally protected and
only ~27% addressable — and every dollar of that 27% costs a prompt-cache break to reach. State
that ceiling before promising a saving: it is the difference between "pruning saves tokens" and
"pruning can save at most X% of this class".

Prefix churn is per-SESSION, not per-call: within a session the stored prompt is byte-identical,
so one hash per session means the cacheable head is stable there. Across sessions the skills
index is the first tier to move (add/edit/remove a SKILL.md and the divergence point lands
inside that block, re-prefilling everything after it on the next session's first call). Compare
two same-regime prompts only — a bulk-installed skill pack (one audit saw a vendored
integration pack add 1,829 index entries and take the prompt from 73K to 211K chars) makes
pre-removal prefix numbers useless for planning. Check how many SKILL.md files are actually on
disk and in the rendered index before quoting a floor.

## What actually fills the context — and why volume is not the bill

Attribute history growth by tool with `messages.token_count` grouped by `tool_name` (the
tool result carries the name), and compute the share compaction has already retired:

    sqlite3 ~/.hermes/state.db "SELECT tool_name, COUNT(*) msgs, SUM(token_count) tok,
      SUM(CASE WHEN _compressed_summary=1 THEN token_count ELSE 0 END)*1.0/SUM(token_count) retired
      FROM messages WHERE <window> GROUP BY 1 ORDER BY tok DESC;"

The shape matters more than the total: a lane whose biggest class has a median of ~70 tokens is
"death by a thousand cuts", not a few giant dumps, so a per-result cap buys almost nothing. And
price the class before proposing work: 1.75M tool-result tokens/day at the off-peak cache-hit
rate is about two cents a day, so context VOLUME is cheap — the bill scales with call COUNT
times the per-call floor. Say that instead of sending the user to shave tool output.

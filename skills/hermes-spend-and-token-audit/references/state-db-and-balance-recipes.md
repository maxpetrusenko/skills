# state.db, balance series, and lever ranking

Depth behind `hermes-spend-and-token-audit`. Concrete SQL and traps for a live audit.

## Which number to trust

| Number | Where it lives | What it is | Trust |
|---|---|---|---|
| Balance delta | sampler jsonl first, then provider balance readings mined from session history / cron probes | money actually paid | ground truth |
| `estimated_cost_usd` | `session_model_usage` | Hermes' own price vector applied to tokens | sanity check only |
| total tokens | `session_model_usage` | dominated by `cache_read_tokens` | not a cost metric |
| `usage_audit.jsonl` `prompt_tokens` | `~/.hermes/cron/usage_audit.jsonl` | per-run cron accounting | only vs itself |

Session-level rows live in `session_model_usage` keyed by `session_id`, and the lane comes
from joining `sessions` on `id` → `source` (`cli`, `subagent`, `cron`). Always LEFT JOIN:
an inner join silently drops rows whose session row is gone, which reads as a spend drop.

Columns worth knowing: `api_call_count`, `input_tokens`, `output_tokens`,
`cache_read_tokens`, `cache_write_tokens`, `reasoning_tokens`, `estimated_cost_usd`,
`actual_cost_usd`, `cost_status`, `cost_source`, `model`, `billing_provider`,
`first_seen`, `last_seen`. Read the column set with
`pragma table_info(session_model_usage)` rather than assuming it — the token column names
differ across hosts and versions (`input_tokens` vs `prompt_tokens`). Filter
`billing_provider='<provider>'` to isolate one credential's rows before reconciling or
comparing hosts; the same host also carries models that bill elsewhere.

## Window queries

Compare two windows on either side of a change. Pass epochs computed in the calling
language, never a `strftime('%s', ...)` string — an INTEGER epoch column compared against
TEXT is an affinity trap that can silently return the wrong row set.

```sql
-- per-day, per-lane classes
select date(u.first_seen,'unixepoch','localtime') d,
       coalesce(s.source,'?') src,
       count(distinct u.session_id) sess,
       sum(u.api_call_count) calls,
       sum(u.input_tokens) fresh_in,
       sum(u.output_tokens) out,
       sum(u.cache_read_tokens) cache_r,
       sum(u.estimated_cost_usd) est
from session_model_usage u
left join sessions s on s.id = u.session_id
where u.last_seen > :start_epoch and u.last_seen <= :end_epoch
group by d, src order by d;
```

Derived indicators — the ones that show whether context work got cheaper or merely moved:

- `fresh input per call = input_tokens / api_call_count`
- `cache reads per call = cache_read_tokens / api_call_count`
- `output per call = output_tokens / api_call_count`
- `cache hit rate = cache_read_tokens / (cache_read_tokens + input_tokens)`
- `indexed cost per 1k calls = (fresh*p_in + cache_r*p_cache + out*p_out) / calls * 1000`

`estimated_cost_usd` is an annotation; the class→cash split has to be computed from the
provider's real price vector, because which class carries the bill depends on the cache:fresh
RATIO as much as on price. Worked shape from a live audit: `fresh/call 1,921 → 2,682`
(worse), `cache_r/call 167,803 → 98,021` (better), `out/call 1,045 → 1,190` — the context
cut is the real win, and the fresh-input rise is the compaction churn offsetting part of it.

Compaction churn, which is the usual hidden cost of aggressive compression:

```sql
select date(timestamp,'unixepoch','localtime') d, count(*)
from messages where content like '%CONTEXT COMPACTION%'
group by d order by d;
```

## Balance series

The sampler is the primary source; history mining is the fallback.

- `~/.hermes/scripts/hermes_spend_sample.py` appends one `{ts, iso, balance, local, mini}`
  row to `~/.hermes/data/spend_samples.jsonl` every 15 min: a live provider balance plus
  CUMULATIVE counters (calls, fresh, output, cache reads, modeled cost, by source and by
  task) for this Mac and for the mini's `state.db`. Consecutive rows therefore diff into
  exact interval spend per lane — no estimation.
- `~/.hermes/scripts/hermes_spend_report.py` turns that file into interval burn with top-up
  detection (positive delta ⇒ `top-up/credit`, the pair is dropped), a per-day modeled
  rollup for both hosts, and it enforces `SEAM_MIN_HOURS = 0.125` so a quote artifact is not
  read as a 15-min interval.

Live probe — run it at the END of an audit, not only at the start:

```bash
curl -s --max-time 25 https://api.deepseek.com/user/balance
# omit the auth header when a vault proxy injects the key into outbound requests
# {"is_available":true,"balance_infos":[{"currency":"USD","total_balance":"22.85",...}]}
```

A top-up can land mid-audit. One audit started with the dashboard showing `$2.87`, ended
nine minutes later with the probe reading `$22.85`, and any conclusion anchored to the
first number (`~8h of runway`) would have been wrong.

History mining lies in a specific way: a cron report that RECITES an older balance is stored
at the message's own timestamp, so the same `10.22` / `20.18` shows up at several times and
the interval around it shows an impossible drop. Use it only for windows with no sampler
coverage, and drop repeats.

```sql
select datetime(timestamp,'unixepoch','localtime'),
       substr(replace(content, char(10), ' '), 1, 400)
from messages where content like '%total_balance%'
order by timestamp desc limit 40;
```

Regex the value out (`total_balance[^0-9]{0,6}([0-9]+\.[0-9]+)`) and keep `(timestamp, value)`.
For each consecutive pair that DECLINES, compute `hours`, `delta`, and `delta/hours*24`.
Discard pairs that rise: a top-up happened and the pair measures nothing. Two clean
same-length windows on either side of the change is the whole comparison.
`scripts/spend_windows.py --balance` does this extraction and prints the `$/day` column.

### Walking the samples yourself

Attribute each declining interval to the day of its END sample AND keep the covered hours
per day — a day backed by 4h of samples is not comparable to one backed by 24h:

```python
# rows sorted by ts; h = hours between samples, d = balance delta
if h < 0.125 or h > 6: continue        # quote artifact or sparse cadence: not an interval
if d > 0.005: top_ups.append(...)      # credit landed; the pair measures nothing
else: day_cash[day] += -d; day_hours[day] += h
```

Break the sample run into segments at every top-up and every artifact, then aggregate
segments that are entirely before or entirely after the change. Worked shape: PRE 60.1h
`-$28.85` = `$11.52/day`; POST 50.6h `-$13.60` = `$6.46/day` — a `-44%` headline that the
per-day split inside the POST segment contradicted (`$3.51` one day, `$8.92` the next).

### Provider dashboard reconciliation

When Max pastes a usage page, sum the fleet's own ledger for that provider over the same
window and state the percentage accounted for. `strftime('%s', ...)` typed through a nested
ssh quote layer loses its quotes — write the SQL to a file and pipe it:

```bash
sqlite3 -json ~/.hermes/state.db "<sql>"
scp -q /tmp/q.sql mini:/tmp/q.sql && ssh mini 'sqlite3 -json ~/.hermes/state.db < /tmp/q.sql'
```

```sql
select sum(api_call_count) calls,
       sum(input_tokens)+sum(output_tokens)+sum(cache_read_tokens) tok
from session_model_usage
where billing_provider='deepseek'
  and last_seen >= strftime('%s','2026-08-23 00:00:00');
```

A 30-day window reconciled at 94% of the page's requests and 95% of its tokens, which is
what proves the pasted page is this fleet's bill and that nobody else shares the key. Then
read the page's own ratio: `cost ÷ tokens` landed exactly on the provider's off-peak
cache-hit rate, which is the fastest proof that the bill is one class. Calibrate your price
arithmetic on the same window — modeled off-peak cost over-predicted the dashboard by ~18%,
so quote per-call RATIOS as the finding and treat dollars as indexed.

### Dating a config change

```bash
for f in config.yaml.bak-*; do printf "%-52s %s\n" "$(stat -f '%Sm' -t '%m-%d %H:%M' $f)" "$(grep -m1 'threshold:' $f)"; done | sort
```

The newest backup still holding the OLD value and the oldest holding the NEW one bracket
the edit; each backup's mtime is when its pre-edit state was saved. Diff a setting across
the whole series rather than only backup-vs-current — it dates the change in one shot.

## Accounting traps seen in practice

- A 28h window resolved to `−$10.70` (before) and `−$10.68` (after) while the same-period
  token volume fell ~56% and modeled cost fell ~23%. The fall was entirely
  `cache_read_tokens`; fresh input and output rose slightly. Cash flat is the correct
  answer in that shape, and the internal numbers must not be reported as a saving.
- The same question the other way round, every bit as wrong: when the cache:fresh ratio is
  ~70-90:1, the cached class IS the bill, so a context cut is a real cash lever and calling
  cache reads "nearly free" understates the win.
- Daily totals by `date(first_seen, 'unixepoch', 'localtime')` and by explicit local-day
  epochs disagreed because of where the day boundary landed. Re-sum the breakdown against
  the aggregate before reporting either.
- Config backups are named for the state that was REPLACED (`config.yaml.bak-<name>-<stamp>`),
  so diff the backup as the OLD side.
- A change that lands on one host only splits the result: an audited `compression.threshold`
  edit was live on the Mac while the mini still ran the old value, so the fleet number was
  the Mac's `-30%` cost/call plus the mini's `+17%`. Grep the setting on every host before
  calling a result fleet-level.
- Report the per-day spread inside a window, not just the average. A change that cut cost per
  call still produced a post-change day back at the pre-change `$/day` once volume returned;
  the window average hid it, and quoting that one day alone would have overstated it.
- Call count is a multiplier that masquerades as efficiency. Quote it beside every per-call
  metric; a `-35%` drop in calls and a `-30%` drop in cost per call look identical in a
  per-day total.
- Another host on the same key shows up as unattributed spend: local modeled cost plus the
  remote host's modeled cost over-recovered the wallet drop, which is what points at the
  shared key. Confirm with the env fingerprint hash, never by printing the value.

## Levers, ranked by the class they touch

| Lever | Class touched | Expected cash effect |
|---|---|---|
| Lower output: reasoning effort, output caps, shorter tool-JSON re-emission, terser summaries | output (priciest per token) | direct |
| Cut fixed per-call prefill: system prompt, injected tool schemas, injected notepads in cron/subagent lanes | fresh input | direct |
| Shrink per-call context (compression threshold, fewer injected docs) | cache reads | direct when cache:fresh is huge — measured 85-98% of an audited DeepSeek bill; near-nil on a small-context workload |
| Stop compaction churn: raise `compression.threshold` back toward 0.25–0.3 when it is tiny | fresh input (cache invalidation) | direct, plus quality — but see the cache-read trade above before reversing a context cut |
| Disable or shrink cron jobs | small slice of the bill | low; only if a job is provably useless |
| Keep work inline instead of fanning out subagents | fresh input + output (fewer duplicated contexts) | real, measurable per-lane |

Subagent-lane spend is worth measuring per window: a fan-out cut shows up as sessions,
calls and modeled cost dropping together on the `subagent` source while other lanes hold.

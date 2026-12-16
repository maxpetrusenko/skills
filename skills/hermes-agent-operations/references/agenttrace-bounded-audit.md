# AgentTrace bounded audit pattern

Field-tested recipe for a fast, cheap `agenttrace` audit suitable for a cron job or quick triage. Plain `agenttrace --overview` against Max's 7,978+ session corpus can take **minutes** and frequently times out the foreground at 60–90s. The bounded pattern runs in ~30–60s and produces a structured report.

## When to use

- A cron job triggers a wake with `wakeAgent: true` and `agenttrace inputs changed` (sessions/errors.log/gateway.error.log changed).
- Max asks "what happened across the fleet today/this week?"
- Any triage where you want critical sessions, anomaly type breakdown, tool failure spikes, and recent burn divergence without paying for a full scan.

## Pattern (in order)

### 1. Doctor first (~1s, free)

```bash
~/.local/bin/agenttrace -doctor
```

Returns: version, mode, session count, cache hit state, which sources (Hermes Agent / Codex CLI / Gemini / Claude Code / OpenCode / Hermes DB) are present with counts. No cache reuse means the next steps will be slow — consider whether the audit is worth running immediately.

### 2. JSON overview to file (do NOT pipe stdout)

```bash
~/.local/bin/agenttrace --overview -f json -o /tmp/agenttrace-overview-cron.json
```

**Pitfall:** piping the stdout form to `head`/`tail`/`grep` hangs and times out at the foreground 60–90s cap. The `-o <file>` flag lets the process complete normally; you read the artifact afterward. Same applies to `-f markdown` for human reports.

The JSON structure is stable and worth knowing:
- `summary` — totals: sessions, healthy/warning/critical, avg_health, total_cost, total_tokens, tool_fail_rate, tool_failures, tool_authority.counts
- `by_agent`, `by_model` — cost/usage rollups
- `recent_sessions` — list with name, source_tool, model, tokens, cost, health, anomalies, highest_tool_authority
- `anomalies` — list of {Session, Type, Age}; counts are `anomalies_returned` (≤50) vs `anomalies_total` (often 2,800+)
- `failure_families` — list of strings: `hanging`, `latency`, `no_tools`, `shallow_thinking`, `tool_failures`
- `incident_timelines` — recent sessions with severity (LOW/MEDIUM/HIGH)
- `surfaces` — for higher-level dashboards

### 3. Drill-down with Python, not `--search`

```bash
python3 - <<'PY'
import json
from collections import Counter
with open('/tmp/agenttrace-overview-cron.json') as f:
    data = json.load(f)
ans = data.get('anomalies', [])
print(Counter(a.get('Type','?') for a in ans).most_common(10))
s = data.get('summary', {})
print({k: s[k] for k in ('critical','warning','healthy','tool_failures','tool_fail_rate','total_cost','anomalies_total')})
PY
```

`agenttrace --search "<query>"` also times out at 60s on this corpus — `summary` + `anomalies` + `recent_sessions` cover 95% of triage questions without it.

### 4. Cross-check gateway logs for noise vs new incidents

```bash
grep -iE "(error|traceback|critical|fatal)" ~/.hermes/logs/gateway.error.log | tail -20
```

Matrix sync retries, Telegram IP fallback in use, and Discord 403s on one channel are the recurring **noise floor** — not new incidents. Look for *new* error classes vs reappearance of known ones.

## Reporting tier

After the bounded audit, classify findings:

| Finding | Tier | Action |
|---|---|---|
| New critical session (not in prior baseline) | Telegram | Alert with session ID + anomaly type |
| New tool-failure family or rate spike | Telegram | Alert with before/after rates |
| New recurring cron burn divergence | Matrix `#Monitoring` | Note cron ID + tokens/turn |
| Hanging/shallow_thinking anomalies stable | None | `NO_REPORT` |
| Health score regressing below baseline | Telegram | Alert |
| Noise-floor WARNs unchanged | None | Silent |

## Cost & timing

- Doctor: <2s, 0 tokens
- JSON overview to file: 30–60s on Max's corpus, 0 tokens (local scan)
- Python parse: <1s
- Total cron budget: well under 90s if you skip `--search` and don't pipe stdout

## Pitfalls summary

1. **Never pipe stdout** — `| head`/`| tail`/`| grep` on `agenttrace --overview` will time out. Always use `-o <file>`.
2. **`--search` is slow on a large corpus** — prefer parsing the JSON overview.
3. **`anomalies_returned` vs `anomalies_total`** — the JSON truncates the anomalies list to 50. Don't conclude "no anomalies" from `anomalies_returned == 0`; check `summary.anomalies_total` for the population size and break down `anomalies` only for recent types.
4. **Anomaly `Type` field is mixed-case Pascal** (`shallow_thinking`, `tool_failures`) — not snake_case consistent. Confirm keys with one Counter pass before downstream filtering.
5. **Health score `stable at 100`** in `health_trend` reflects recent sessions only, not the full dataset. The full `summary.avg_health` (often 93.3) is the corpus average.

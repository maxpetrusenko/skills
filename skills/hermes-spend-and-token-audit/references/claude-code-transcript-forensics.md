# Coding-agent CLI cost forensics (Claude Code, adaptable to Codex-shaped CLIs)

Use when the question is what an agent CLI costs, whether it is billing cash or quota, or where
its tokens go. Nothing here is visible from Hermes' `state.db` — a Hermes-only audit cannot see
this line item at all, and this is usually the largest one.

## Where the ground truth lives

`~/.claude/projects/**/*.jsonl` — one JSON object per line per event. Assistant lines carry
`message.usage`:

| field | meaning |
| --- | --- |
| `input_tokens` | fresh, cache-missing prompt tokens |
| `cache_creation_input_tokens` | cache writes; `cache_creation.ephemeral_5m_input_tokens` / `.ephemeral_1h_input_tokens` split the TTL |
| `cache_read_input_tokens` | cache hits |
| `output_tokens` | output, **includes thinking** (`output_tokens_details.thinking_tokens`) |

Line-level tags: `timestamp`, `sessionId`, `cwd`, `entrypoint`, `isSidechain` (true = Task
subagent traffic), `version`. `cwd` is often just `$HOME` for agent-spawned runs, so group by
`sessionId`, not by project directory.

Other agents: Codex keeps JSONL rollouts under `~/.codex/sessions/**` with the same shape of
problem (per-turn usage, cached-input fields) — read the file before trusting field names.

## Price table (USD per million tokens; re-verify against the vendor's pricing page)

| model | input | write 5m | write 1h | hit | output |
| --- | --- | --- | --- | --- | --- |
| opus-5 | 5.00 | 6.25 | 10.00 | 0.50 | 25.00 |
| sonnet-5 | 2.00 | 2.50 | 4.00 | 0.20 | 10.00 |
| haiku-4.5 | 1.00 | 1.25 | 2.00 | 0.10 | 5.00 |

Cache reads are 10% of input and writes 125% (5m) / 200% (1h). Output includes thinking.

## Calibrate before quoting dollars

Print-mode runs record the CLI's own numbers: `modelUsage.<model>.costUSD` and `total_cost_usd`.
Recompute two sessions from their usage blocks and compare. Expect within ~5%, and expect the
residual to be exactly the 5m/1h cache-write mix — if the usage block has no `cache_creation`
breakdown, assume 5m and expect a low estimate. An uncalibrated price model is an estimate of an
estimate and will not survive being questioned.

## Cash vs quota: the billing marker

An API key in the process environment outranks a subscription login (the CLI says so: connectors
disabled because the key takes precedence). Probe per surface, never by assumption:

```sh
claude auth status                            # apiKeySource: ANTHROPIC_API_KEY, subscriptionType: null -> per-token
env -u ANTHROPIC_API_KEY claude auth status   # subscriptionType: max -> quota
```

Classify history from the transcripts: a session that recorded any `modelUsage.*.costUSD > 0` was
billed per token; one whose result carries `total_cost_usd: 0` (empty `modelUsage`) ran on the
subscription. Report the two buckets separately — the API-equivalent value of a subscription
session is a counterfactual for sizing what the plan absorbed, never part of the bill.

Run a lane on the subscription without touching the global environment:

```sh
#!/bin/sh
# ~/.hermes/bin/claude-sub
# ANTHROPIC_API_KEY takes precedence over the claude.ai login, so strip it here.
exec env -u ANTHROPIC_API_KEY /opt/homebrew/bin/claude "$@"
```

Quota has ceilings: grep the transcripts for session/usage-limit messages before claiming the
subscription is free capacity — a plan that is already saturating kills agents mid-task, and
those retries are spend too. Pair "move lanes onto quota" with a volume reduction, or you
convert dollars into stalls.

## Auditing a claimed routing / delegation saving

"Big model plans, cheap model executes" is only true if the EXECUTED messages say so. Cross-tab the model
stamped on each assistant line against the sidechain flag:

    python3 - <<'EOF'
    import json,os,glob,collections
    bymodel=collections.defaultdict(collections.Counter)
    for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl")):
        try:
            for line in open(f,encoding="utf-8",errors="replace"):
                try: r=json.loads(line)
                except Exception: continue
                m=r.get("message") or {}
                if not (m.get("usage") or m.get("model")): continue
                bymodel[m.get("model")]["sidechain" if r.get("isSidechain") else "main"] += 1
        except Exception: pass
    for k,v in sorted(bymodel.items(), key=lambda x:-sum(x[1].values())): print(k, dict(v))
    EOF

Read it as: a model whose counts are almost entirely `sidechain` is the subagent lane; a model dominating
`main` is what the interactive thread is paying for. Two findings this shape produces that config inspection
never does: (a) subagents can already be on a cheaper model (Sonnet sidechains under an Opus main thread), which
is a real half-saving; (b) the provider in the claim can still be absent entirely.

Falsify the rest of the claim from disk before crediting it:

- router/broker: a binary on `PATH` proves nothing — look for its config directory
  (`~/.claude-code-router/`, `~/.config/ccr/`). Bin present + config absent = not wired, so no traffic
  is being rerouted and no saving exists.
- subagent model pin: `CLAUDE_CODE_SUBAGENT_MODEL` (and `_FORCE`) in the PROCESS that launched the CLI,
  not in a shell profile. Absent = the sidechain model is whatever the default is.
- global model pin: `model` in `~/.claude/settings.json` multiplies every lane at once, so quote it beside
  any routing claim.
- instruction/rule levers (CLAUDE.md-class files, project rules): they change behaviour and context size
  ONLY where the runtime discovers them (`~/.claude/CLAUDE.md`, the repo CLAUDE.md, the AGENTS.md chain).
  A compiled `generated/` tree in a repo that nothing installs has zero effect on the bill — check the
  discovery path exists and is non-empty, and never report a repo artifact as a live saving.
- no prune/compaction equivalent exists on the CLI side unless proven: what you have there is the model pin,
  the subagent model, effort/thinking, and the auto-compact window — say so instead of implying parity.

Then grade the claim in halves ("cheaper model executes: yes; the named cheap provider: no") and name the
one config edit that would make the missing half true. Finish the ledger with the finding that matters for
money: which model carries the OUTPUT and cache-read classes, because routing the plan page is cheap next to
leaving the grunt work on the top model.

## Cost shape that shows up

- At a high cache-hit rate, hits dominate the dollar line purely because context is re-read
  thousands of times. Report them; do not headline them (they are ~10% of input per token).
- Subagent traffic pays twice: each subagent rebuilds its own context as cache writes (5m TTL)
  and then re-reads it. Split every report by `isSidechain` before ranking levers.
- Output is the expensive class (5x input on opus) and includes thinking.

## Levers that exist

- `--max-budget-usd <amount>` (print mode): a hard dollar cap per delegated lane — put one on
  every delegated run.
- `CLAUDE_CODE_SUBAGENT_MODEL` (and `_FORCE`): pin Task subagents to a cheaper model globally.
- `CLAUDE_CODE_EFFORT_LEVEL`, `MAX_THINKING_TOKENS`, `--effort`,
  `CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING`: thinking bills as output.
- `model` in `~/.claude/settings.json`: a global pin to the top model multiplies every lane.
- Context volume: `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, `CLAUDE_CODE_MAX_CONTEXT_TOKENS`, and
  trimming CLAUDE.md plus MCP tool schemas (they sit in every prefix).
- `DISABLE_PROMPT_CACHING*` makes the bill worse — never set it; it is a debugging switch.
- No documented env controls the 5m-vs-1h write TTL. A/B it from the transcripts instead of
  asserting a knob exists.

## Ledger

Scan 200MB of transcripts per sample is wasteful, so roll up closed days only: one line per day
with cash (`api_usd`) and all-session API-equivalent (`equiv_usd`), written by a script-only,
no-LLM cron job at end of day. Keep the running day out of the ledger until it closes, and
backfill history from the transcripts so the series exists on day one. Runner:
`~/.hermes/scripts/claude_code_daily_rollup.py`; ad-hoc analysis:
`~/.hermes/scripts/claude_code_spend_report.py --days N --by day|hour|model|project|session`
(`--billing` for the cash/quota split, `--calibrate` for the residual check).

Also check other hosts before concluding: a second Mac with its own `~/.claude/projects` may be
billing the same credential, or (as here) may show no cost markers at all, in which case all of
the spend is on the machine in front of you.

## Reading the config without leaking it

`~/.claude/settings.json` and friends can hold OTEL/Langfuse headers or tokens in cleartext, and
an audit digs through exactly those files. Extract only the keys you need (or project to a hash /
presence flag); never print an env, headers, or `env` block wholesale. See
`secret-handling-in-terminal-pipelines` for the command shapes.

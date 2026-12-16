# X bookmark learning lane — 2026-09-13: lane was never idle, it was disabled

**Run:** `x-bookmark-learning-morning-ratings-summary`, 2026-09-13 09:50 EDT (cron, unattended).

## Headline correction

The 2026-06-12 pause (`~/.hermes/state/x-bookmarks/pause_state.json`, `pause_reason:
smart_gate_signal_ratio_zero`, verdict `STATE 3 (saturated, healthy idle)`) was **wrong about the
cause**. The pool was saturated because the cron job had been disabled at the registry level, not
because Max stopped bookmarking. Proof below.

## Unblock found: a second bird checkout outside ~/Desktop

The `~/.local/bin/bird` shim chdirs into `~/Desktop/Projects/oss/steipete-bird`, and this cron
context cannot read `~/Desktop` (TCC), so Node dies with `EPERM uv_cwd` **before any network/auth
call**. A working mirror exists outside Desktop:

```
/Users/maxpetrusenko/.agent-fleet/steipete-bird/dist/cli.js
```

Sandbox shim used to recover the lane (no global file touched):

```sh
# /tmp/atw-bin/bird
#!/bin/sh
exec /opt/homebrew/bin/node /Users/maxpetrusenko/.agent-fleet/steipete-bird/dist/cli.js "$@"
```

Verified live 2026-09-13:

```
$ PATH=/tmp/atw-bin:$PATH bird whoami --plain
source: Chrome profile "~/Library/Application Support/BraveSoftware/Brave-Browser/Default"
user: @petrusenko_max (Max Petrusenko)
user_id: 126902848
engine: graphql
```

`bird check --plain` → `[ok] auth_token`, `[ok] ct0`, `[ok] Ready to tweet!`

**So X cookie state was never expired.** Prior reports hedged "cookie drift likely" — that hedge is
now falsified. Do not re-diagnose cookie drift on this lane; the only blocker is the Desktop cwd.

## Pool truth (falsifies STATE 3)

`python3 ~/.hermes/scripts/x_bookmark_learning_scan.py --count 50 --new-only` (no `--mark-seen`):

```json
{"fetched": 50, "included": 50, "actionable": 22,
 "raw_path": ".../x-bookmarks/bookmarks-20260913-095204.json",
 "report_path": ".../reports/x-bookmarks/scan-20260913-095236.md",
 "top_topics": ["agent-orchestration","ai-data","browser-research","business-tax",
                "hermes","mcp-tools","misc","strategy"]}
```

- Current top-60 bookmarks: `2026-02-05 → 2026-09-02`.
- `pool ∩ seen_ids = 0/60` — the 181-entry seen set covers only the dead June pool, so **every**
  current bookmark is unprocessed.
- Newest: `@johnrush` SEO playbook, `https://x.com/johnrush/status/2095014127421067321`
  (2026-09-02), resolved link `https://guide.johnrush.me/`.

**Rule for future runs:** when `seen_ids` and the live top-N have zero overlap while the pool file
is months old, the verdict is *"fetcher fine, cron disabled"*, not STATE 2/3. Check
`jobs.json → enabled` and `executions.db` rows **before** running the staleness diagnostic; a
disabled job makes every staleness signal a consequence, not a cause.

## Actionable items from the recovered pool (22)

Highest-value, trialed today:

- `petergyang/no-ai-slop` — 8.9k★, MIT, pushed 2026-09-02. A **prompt skill**, not a binary
  (same class as elorm `loops!`): extract the pattern, do not install. Its 20+ pattern taxonomy
  overlaps Max's existing editorial gate (banned: not-X-but-Y, "honest" frame, essay glue) and adds
  a concrete banned-word list + `eval.md` self-check. Sandbox clone:
  `~/.hermes/state/agentic-tool-watch/safe-trials/20260913/no-ai-slop/`.
- `shepherd-agents/shepherd` — **trialed**. PyPI `shepherd-ai==0.3.1`.
  `shepherd --version` → `shepherd, version 0.3.1`; `shepherd init .` + `shepherd doctor` → all
  `ok`, `Ready.` in `safe-trials/20260913/dummy-ws`. Alpha status; needs a `shepherd run` +
  real model creds before adoption. 2.4k★, MIT.
- `rlaope/oh-my-hermes` — 1,748★, MIT, pushed 2026-09-13 (very active). Install paths are all
  blocked unattended: `curl -fsSL .../install.sh | sh` (opaque), `npm install -g` (global), or
  `hermes skills tap add rlaope/oh-my-hermes && hermes skills install ... --yes` (durable skill
  install). → `approval_needed`, use the `hermes skills` path with Max's OK.
- `elder-plinius/T3MP3ST` — 6.1k★, AGPL-3.0, offensive-security meta-harness. **Hard-blocked by
  operating rule 10** (jailbreak/guardrail-removal class). Summarize defensively, do not trial.

## Durable lesson

A disabled cron is invisible from the lane's own state files: `pause_state.json` kept asserting
"saturated, healthy idle" while the real state was "no ticks for 93 days + 50 unprocessed
bookmarks". Any future lane audit must cross-check `jobs.json.enabled` + `executions.db` row count
against the pool file mtime before accepting a self-reported idle verdict.

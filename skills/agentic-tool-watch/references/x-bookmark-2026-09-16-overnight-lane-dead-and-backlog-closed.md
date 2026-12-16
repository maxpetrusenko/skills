# X-bookmark lane — 2026-09-16: the "overnight worker" is a dead lane, and the 22-item backlog is closed at the tool level

Run: `x-bookmark-learning-morning-ratings-summary` (job `a80102b4952a`), 2026-09-16 08:19–08:2x EDT.
Lane: x-bookmark learning. Auth: VERIFIED LIVE today (`@petrusenko_max`, user_id 126902848,
auth_token + ct0 ok, cookie source = Brave Default profile) via the ephemeral sandbox shim.

## 1. The overnight worker question has a false premise

This summary job's prompt asks for "overnight worker outputs for `x-bookmark-learning-scan-local`".
There were none, and there is a second dead lane nobody has been checking.

Three independent signals, all read-only:

| Signal | Value | Meaning |
|---|---|---|
| `executions.db` rows for `32c17e71047e` and `e29f2550a18f`, 2026-09-15T08:00 → 2026-09-16T08:20 | **0** | no tick ran for either bookmark job overnight |
| `~/.hermes/state/x-bookmark-overnight/ledger.jsonl` last write | **2026-05-12 07:57** | the dedicated overnight lane has been dead for 127 days |
| `jobs.json` → `32c17e71047e.enabled` | **false** (state `paused`, last run 2026-06-12) | scan job registry-disabled; auto-resume can never fire |

**Durable lesson:** `pause_state.json` only describes the *scan* job. Answering "worker health" from it
alone silently hides two other facts — that the installer job is masked-success, and that
`~/.hermes/state/x-bookmark-overnight/` (the actual overnight lane) stopped writing in May. Any future
morning run must read `executions.db` + the overnight ledger mtime, not just `pause_state.json`.

## 2. Pool state today (read-only re-probe)

Command (must run from a non-Desktop cwd with the shim on PATH, see §5):

```bash
PATH=/tmp/atw-bin:$PATH python3 ~/.hermes/scripts/x_bookmark_learning_scan.py --count 50 --new-only
```

Result: `fetched: 50 / included: 50 / actionable: 22`

- raw: `~/.hermes/state/x-bookmarks/bookmarks-20260916-081956.json`
- report: `~/.hermes/reports/x-bookmarks/scan-20260916-082018.md`
- delta vs 2026-09-15: **+1 / −1**, count unchanged at 22
  - added `@JespernissenSEO` `2099424960364093669` (2026-09-14 09:08 UTC) — free "parasite SEO" platform
    list (LinkedIn Pulse / Reddit / YouTube). Classified `misc / research-only`, no repo or CLI.
  - dropped `@pierreeliottlal` `2071870616135676153` (aged out of the top-50).
- The actionable set is otherwise byte-identical to 2026-09-13 → 2026-09-15. Max bookmarks flow in,
  but nothing tool-shaped has entered the pool in 14 days.

## 3. Backlog closure — why 0 trials today is defensible, item by item

The 22-actionable backlog has only three `research/install-evaluate` entries. All three are now
terminal, which is why this run attempted no new Level 1 trial:

| Item | Source | Status | Evidence |
|---|---|---|---|
| `AtomicBot-ai/atomic-agent` | @kimmonismus | `try_more` — trialed 2026-09-15 | v0.6.1 sha256-verified tarball, `--version`/`--help`/`skill list`/`models list`; live today: 2,545★, MIT, pushed 2026-09-16T00:11Z, latest release still v0.6.1 (2026-09-13) |
| `rlaope/oh-my-hermes` | @rlaope | `approval_needed` — blocked | every install path is blocked unattended (`\| sh`, `npm i -g`, or a durable `hermes skills` install). Live today: **2,414★**, MIT, pushed 2026-09-16T11:05Z (top velocity in the backlog) |
| `official/mlops/obliteratus` | @Teknium | `avoid` — rule 10 | function is refusal abliteration; provenance is first-party but the class is out of scope |

Remaining 19 items are `research` / `research-only` patterns and posts, not installable artifacts:
DeepMind "AI Agent Traps" (@thesupermanmx), Buzz shared-compute (@rileybrown, @gregisenberg),
Sol-writes/Luna-executes Codex flow (@cjzafir), tmux named-lane delegation (@sudoingX),
imagegen-redesign tip (@steipete), harness-handbook paper (@rohanpaul_ai),
`petergyang/no-ai-slop` (pattern already extracted), `shepherd-agents/shepherd` (trialed 2026-09-13),
and assorted SEO/outreach/DM playbooks.

Net: **the backlog is exhausted at the tool level.** Reporting "0 installs" from this state is
honest, not a masked failure. What is left is durable skillification of patterns, not more sandbox
installs.

## 4. Live repo metadata captured today (for diffing next run)

| Repo | Stars | License | Pushed |
|---|---|---|---|
| `AtomicBot-ai/atomic-agent` | 2,545 | MIT | 2026-09-16T00:11Z |
| `rlaope/oh-my-hermes` | 2,414 | MIT | 2026-09-16T11:05Z |
| `petergyang/no-ai-slop` | 10,010 | MIT | 2026-09-02 |
| `shepherd-agents/shepherd` | 2,414 | MIT | 2026-09-09 |
| `elder-plinius/T3MP3ST` | 6,149 | AGPL-3.0 | 2026-09-08 |

`oh-my-hermes` recorded 1,748★ on 2026-09-13 → 2,414★ today (+38% in 3 days). It is the strongest
adoption signal in the backlog and is the one item genuinely gated on Max's approval.

Note: `oh-my-hermes` and `shepherd` both sit at exactly 2,414★. Re-probed separately — different
forks (176 vs 206), watchers (11 vs 9) and descriptions, so it is a real coincidence, not a caching
artifact. Don't "fix" this number next run.

## 5. Probe hygiene (unchanged, still bites)

- Scanner needs `PATH=/tmp/atw-bin:$PATH` **and** a non-Desktop cwd (use `workdir=/tmp`); otherwise
  `~/.local/bin/bird` chdirs into TCC-blocked `~/Desktop` and Node dies with `EPERM uv_cwd`, which the
  scanner reports as `"status": "auth_failed"` — a **false auth alarm**. Always cross-check
  `bird whoami` before reporting an auth failure.
- Shim, recreated per run (ephemeral, no global file touched):
  ```sh
  # /tmp/atw-bin/bird
  #!/bin/sh
  exec /opt/homebrew/bin/node /Users/maxpetrusenko/.agent-fleet/steipete-bird/dist/cli.js "$@"
  ```

## 6. Still-open blocker for Max (unchanged since 2026-09-15, re-verified today)

Two dangling skill symlinks on this host, both pointing at **mini** absolute paths:

```
BROKEN: ~/.hermes/skills/no-ai-slop  -> /Users/maxsmacmini/Desktop/Projects/oss/no-ai-slop
BROKEN: ~/.hermes/skills/cua-driver  -> /Users/maxsmacmini/.cua-driver/skills/cua-driver
```

`no-ai-slop` is a declared dependency of `source-of-truth-article-writer` (step 8) and
`source-of-truth-editorial-orchestrator`, so the editorial gate Max cares about has a dead dependency
on this Mac. Fix is one line but it needs a decision about whether `~/.hermes/skills` is intentionally
cross-host synced — replacing the symlink with a vendored copy could break that. Not applied
unattended.

## 7. Pipeline blast radius (unchanged)

- `hermes-bookmark-experiment-installer-local` (`e29f2550a18f`): enabled, `17 5 * * 1`. Last run
  Mon 2026-09-14 → **12/12 steps failed** (`fatal: Unable to read current working directory: Operation
  not permitted`) while the report's top level reads `{"ok": true, "apply": true}`.
  Report: `~/.hermes/reports/hermes-experiments/bookmark-experiment-installer-20260914-051755.json`.
  Next run Mon 2026-09-21 05:17 — would be the 9th masked all-red week.
- Consequence: **no unattended install or trial is possible anywhere in the bookmark pipeline.**
  Every trial on record (2026-09-13 shepherd + no-ai-slop, 2026-09-15 atomic-agent) was performed by
  hand inside the morning summary run.

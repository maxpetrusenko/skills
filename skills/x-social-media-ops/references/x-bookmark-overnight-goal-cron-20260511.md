# X bookmark overnight goal + cron learning lane — 2026-05-11

Session trigger: Max asked to review @petrusenko_max X bookmarks in bird/Chrome, install what seemed fit, use `/goal`, learn all night from Twitter, self-update every 30 minutes, and report at 8am.

## Proven shape

Use Hermes cron as the durable implementation of a `/goal`-style overnight loop from Telegram:

1. Load X/social + Hermes/cron context first (`x-social-media-ops`, `cron-scheduler`, `hermes-agent`; `agentic-tool-watch` if installs/trials are in scope).
2. Verify account/auth before scheduling:
   ```bash
   date '+%Y-%m-%d %H:%M:%S %Z (%z)'
   bird --chrome-profile 'Profile 2' --plain whoami
   bird --chrome-profile 'Profile 2' --plain bookmarks --count 3 --json
   ```
   The 2026-05-11 run verified `@petrusenko_max`; bird reported an accessible browser auth source and returned bookmarks.
3. Test the scanner directly before cron:
   ```bash
   python3 ~/.hermes/scripts/x_bookmark_learning_scan.py --count 5 --profile 'Profile 2' --max-resolve 10 --always-zero > /tmp/xbookmark_test.json
   ```
   Inspect `ok`, `fetched`, `actionable`, `report_path`, and sample items. Avoid fragile shell pipes if the scanner output is large; write to a temp file first, then parse.
4. Create a repeated local-only learning job with script `x_bookmark_learning_scan_cron.py`, `schedule='every 30m'`, and a finite repeat count calculated to end before the requested morning report.
5. Create a one-shot morning summary job with `deliver='origin'` and `context_from` the overnight job, scheduled for the requested local time.
6. Write a small local goal artifact, e.g. `~/.hermes/state/x-bookmark-overnight/GOAL.md`, with job IDs, safety rails, and summary time.
7. Trigger the first learning job immediately with `cronjob(action='run', job_id=...)` so the lane starts now rather than waiting for the first interval.
8. Verify both jobs with `cronjob(action='list')`.

## Safety rails that belong in the cron prompt

- Read-only X/bookmarks: no posts, likes, reposts, follows, DMs, unbookmarking, or profile/account mutation.
- Source-first: resolve linked repos/docs/official pages before judging a bookmarked tweet.
- Installs/trials only in sandboxes such as `~/.hermes/state/x-bookmark-overnight/` or `~/Desktop/Projects/hermes-experiments/`.
- No sudo, Homebrew/global installs, launch agents, shell rc edits, public services, production repo edits, real browser profiles/cookies, SSH/cloud/payment/ad credentials, or `curl | sh`.
- Inspect README/install/package metadata before executing package code. Prefer `--help`, `--version`, or static tests.
- Anti-bot/evasion, spend-capable ad tools, financial/tax advice, and third-party dashboards/control surfaces are research/report-only unless Max explicitly approves.
- Per-run output should be a markdown report plus a JSONL ledger row. Telegram delivery is handled by the 8am summary, not by each 30-minute run.

## Prompt pattern

Learning job final response should be a single compact sentinel/line for local cron output:

- `NO_NEW_BOOKMARKS`
- `AUTH_OR_FETCH_BLOCKED: <short reason>`
- `LEARNED: <n> reviewed; <n> sources; <n> trials; report=<path>`

Morning summary should report grounded facts only: number of runs, bookmarks reviewed, source URLs/repos/docs inspected, installs/trials completed, artifacts written, blocked/skipped items and why, and recommended next moves.

## Pitfalls

- `/goal` itself is an interactive standing-goal feature; from Telegram, durable overnight work is better represented as cron jobs plus a local GOAL.md artifact.
- Do not let every 30-minute learning run message Max. Use `deliver=local` and reserve `deliver=origin` for the morning summary.
- If `bird` works but reports an unexpected browser auth source, do not over-focus on the source label. Verify the account and sample bookmark fetch; then proceed.
- If parsing scanner JSON through a shell pipeline fails or produces empty stdin, write the scanner output to a file first and parse that file. The lesson is robust temp-file parsing, not that the scanner is broken.

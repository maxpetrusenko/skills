---
name: ci-watch
description: Wait for CI/GitHub checks without spending LLM turns. Use after opening or pushing a PR, or whenever you would run gh pr checks / gh run watch / gh run view in a loop.
---

# ci-watch

Never poll CI from an LLM turn. Run `python3 ~/.claude/skills/ci-watch/ci_watch.py --pr N` with `run_in_background` and end your turn; you'll be notified.

The script polls internally (15s backing off to 60s, zero tokens), exits on a terminal state, and prints a summary (<=2 KB) that becomes the notification.

## Parent usage (Bash with run_in_background: true, once per PR)

    python3 ~/.claude/skills/ci-watch/ci_watch.py --pr 61 -R maxpetrusenko/manager
    python3 ~/.claude/skills/ci-watch/ci_watch.py --pr https://github.com/o/r/pull/9
    python3 ~/.claude/skills/ci-watch/ci_watch.py --run 123456789 -R o/r
    python3 ~/.claude/skills/ci-watch/ci_watch.py --sha <sha> -R o/r
    python3 ~/.claude/skills/ci-watch/ci_watch.py --pr 9 --deploy-url https://x.app/health --expect 200

Options: `--timeout MIN` (default 40), `--notify` (terminal-notifier or osascript), `--expect` takes an HTTP status or body text.

## Exit codes

- 0 all checks pass (deploy check ok if given)
- 1 a check failed: summary has name, conclusion, URL, last ~20 log lines of the first failing job; full log path under /tmp/ci-watch/
- 2 timeout, summary shows what is still pending
- 3 watcher error (gh missing, auth, bad PR)
- 4 superseded: a new push changed the PR head SHA; relaunch for the new head

## Rules

- Do not run `gh pr checks --watch`, `gh run watch`, or sleep loops in a turn.
- Workers do not wait on CI. They return "PR opened, CI pending: <url>"; the parent launches the watcher.
- On exit 1, read the summary first; open the full log file only if the tail is not enough.
- Read-only: the script makes no GitHub writes.

Tests: `python3 -m unittest discover -s ~/.claude/skills/ci-watch/tests`

---
name: worker-handoff
description: EXPERIMENTAL, not rolled out. Handoff artifact so a worker ends after one task and a fresh worker continues from a file, not from SendMessage. Use only when explicitly asked (fidelity A/B).
disable-model-invocation: true
---

# worker-handoff

Rule: one task, one worker. After delivering, the worker ends. Follow-up work goes to a FRESH worker that reads a handoff file. Never SendMessage a finished worker (reuse after result = 36% of worker cost in the audit).

Tool: `python3 ~/.claude/skills/worker-handoff/handoff.py new|validate|receipt`.

## When to write a handoff
- Task done (always, before the final reply).
- Context nears 150k tokens.
- About 80 effective turns used.
- Blocked (needs a decision, credential, or another party).

## Where
- In a repo: `<repo>/.handoffs/<yyyymmdd-hhmm>-<slug>.md`
- No repo: `~/.claude/handoffs/<yyyymmdd-hhmm>-<slug>.md`
- `.handoffs/` is local scratch; do not commit it. Set the `Repo:` header so SHAs resolve.

## Template (`handoff.py new <slug>` prints it)
Header lines: `# Handoff: <slug>`, `Status: done|blocked|context-limit|turn-limit`, `Repo: <abs path|none>`, `Written: <ts>`.
Required `##` sections, none empty:
1. Task / goal: ask + success condition.
2. Current state: finished, half-done, untouched.
3. Decisions (with why): choice, reason, rejected option.
4. Relevant files and paths: backticked paths, role. Mark absent ones `(new)` or `(planned)`.
5. Commits / PR / SHA: full or short SHAs, PR ref, pushed yes/no, or `none`.
6. Tests and results: exact command, pass/fail counts.
7. Unresolved: open items, blockers, or `none`.
8. Next recommended action: one concrete step.

## Size
Target at most 2 KB. Over 2 KB = warning. Over 4 KB = validate fails. Link to files; never paste logs or diffs.

## Worker end sequence
1. Write the handoff, then `handoff.py validate <file>`; fix until exit 0.
2. Final reply = `handoff.py receipt <file>` output (at most 2 KB, carries the handoff path).
3. End the turn. Do not wait, poll, or offer more work.

## Parent dispatch
- Result arrives: read the receipt only. Open the handoff only if needed.
- Follow-up, fix, review, or next stage: spawn a NEW Agent. Paste `templates/dispatch-fresh.md` with the handoff path and the new instruction. Never SendMessage the finished worker.
- Append `templates/worker-footer.md` to every worker prompt.
- Parent verifies claims with `git log`/tests, not the receipt alone.

## Files
- `handoff.py`, `templates/dispatch-fresh.md`, `templates/worker-footer.md`, `tests/test_handoff.py`.
- Run tests: `python3 -m unittest discover -s ~/.claude/skills/worker-handoff/tests`.

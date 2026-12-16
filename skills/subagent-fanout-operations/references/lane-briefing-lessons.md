# Lane briefing rules learned from losing lanes

Observed 2026-09-16: **5 of 8 lanes timed out** at the 30-minute cap in one session.
Only one was a genuine infra failure (host disk at 100%, 359MB free — the state DB couldn't
be written and the turn was killed). The other four were caused by the same briefing error:
asking for more wall-clock work than fits in the budget.

## What does NOT fit in one lane

A browser proof **plus** full gates **plus** a server/test harness on a loaded box. A single
Playwright suite run is 12–45s each, a `next build` is 40s+, and the box is often at load ~12.
When a lane must "run the suite, then build, then prove it in a browser, then report", it dies
mid-verification with nothing to show.

## Rules to put in every lane brief

1. **Commit and push BEFORE long verification.** This is the single highest-value rule
   observed: it saved three lanes that died at the cap — one had pushed 2 commits, another 3,
   a third 3 commits plus a test tightening. Their work survived only because of it.
2. **Never run the full test suite in a lane.** Name the spec files that touch the change.
   A full Playwright suite is ~10 minutes and kills a 30-minute budget by itself.
3. **Build at most once.** `pnpm build && playwright test` patterns rebuild per invocation.
4. **Never report a gate that wasn't run**, and require real counts in the report.
5. **Split the proof from the implementation** when the proof needs its own harness
   (a stubbed provider, a booted server, a fresh DB). Two lanes of 15 minutes beat one that dies.
6. Give a lane its **own worktree and branch**, and tell it the exact `git worktree add` line.
7. Warn about **stub fidelity**: "read real values from the repo, do not invent them" — a stub
   that answers the opposite of production hid a real bug for weeks in one repo.

## Salvaging a timed-out lane

A timed-out lane is not necessarily lost work. Check, in order:

1. `git worktree list | grep <branch>` — the branch may be checked out somewhere unexpected
   (`/tmp`, `~/Projects/.worktrees`, or `/private/tmp`).
2. `git ls-remote origin 'refs/heads/<branch>'` — if the lane followed rule 1, its commits are
   on the remote.
3. `git status --porcelain` in that worktree — uncommitted work may still be there.
4. Review the commits yourself, run the gates yourself, then rebase and push. The lane's own
   report is missing, so an **independent verification is mandatory** — not a formality.

## Push gates that don't gate

`cmd1 | grep -q failed || push` fails open: when the test command dies BEFORE printing a
summary (a port already in use, a server that never booted), the output is empty, `grep` finds
no "failed", and the push proceeds having verified nothing. It happened twice in one session.

- Assert a **positive** signal (`[0-9]+ passed` present AND no `failed`), or use the test
  command's own exit code.
- **Treat empty output as failure.**
- `cmd1; push` is not gating. Only an explicit check is.
- For auth, money, or user-visible changes: run the gates in one call, READ the result, then
  push in a separate call.

## Kill the environment when the lane dies

Dead lanes leave processes that poison the next run:

- CPU "burner" workers started to reproduce load conditions keep running for their full
  duration and hold the box at load ~14, starving subsequent runs (one caused a SIGTERM).
- A stray web-server process holding the Playwright `webServer` port makes every later run die
  at startup with `http://127.0.0.1:<port>/api/status is already used` — which is exactly the
  empty-output case above. Clear it: `lsof -nP -tiTCP:<port> -sTCP:LISTEN | xargs -r kill -9`.

## Independent verification is not optional

A lane's report is a self-report. In one session a lane claimed a card glyph "already existed
on main (3 occurrences)" — it had counted CSS **rules**, not DOM elements; there were zero. The
conclusion survived, the evidence it cited did not. Re-run the gate yourself before repeating any
lane's claim to the user, and verify at the level that discriminates (bytes, DOM, container
contents) rather than the level that is convenient (an HTTP status code).

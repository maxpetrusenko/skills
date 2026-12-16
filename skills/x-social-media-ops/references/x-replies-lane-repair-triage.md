# x-replies lane: repairing a monitor alert (fire_bad / fire_failed)

Use when the x-replies monitor spawns a repair for a signature like `fire_bad:<jobid>:<hash>`.
The alert is a CLASSIFICATION of a cron run, not proof the lane is down. Establish which layer
failed before editing anything.

## Where the signature comes from

- `~/.hermes/scripts/x_reply_monitor.py` `fire_output_problems()` reads the newest
  `~/.hermes/cron/output/<job>/*.md`, takes the LAST line starting `x-replies:` (the model's echo of
  the wrapper line) and matches it against `BAD_VERDICT`. `fire_failed` instead comes from the job's
  own error. The wrapper's real exit code is not what the monitor sees.
- Wrapper exit codes (`x_reply_agent.py publish`): 0 = at least one live post, 1 = error/blocked
  mode/lock/stale candidates, 2 = read-back STOPPED, 3 = DRY-RUN, 4 = live run that posted nothing.

## Triage order (read-only until the layer is known)

1. Newest cron output, `## Response` section: posted/blocked counts and which draft was blocked.
2. Last ~40 ledger rows (`~/.hermes/state/x_reply_engine/ledger.jsonl`): `status: blocked` rows carry
   `blockers`. Histogram them to see the dominant guard:
   `Counter(b for r in rows[-400:] if r.get('status')=='blocked' for b in r['blockers'])`.
3. Mode file (`live`), then the latest `check` row in `monitor.jsonl` (posted vs the 5/day floor).
4. Only then decide the layer: transport (bird/SMM ssh), mode, provider, guard policy, caps, or the
   monitor's classifier.

## Partial success is healthy

A live fire with `posted>=1` and a guard block (word-repeat, one_liner, length, priority_needs_specific)
exits 0 and means the guards worked. The monitor already raises a day-level `blocked:` WARNING for
these; a per-fire CRITICAL on top is a duplicate that also spawns a repair agent. The classifier
exempts a line when it contains `mode=live posted=[1-9]` and no `STOPPED` / `error=`. Keep every other
alternative (posted=0 live, STOPPED, error=, DRY-RUN under live) CRITICAL; verify that with a truth
table before declaring the fix.

## Fixing the classifier safely

- Back up first (`cp -p x_reply_monitor.py x_reply_monitor.py.bak-<topic>-<ts>`), patch the smallest
  condition in code rather than rewriting the regex, `py_compile`.
- Truth table: import the monitor with `importlib`, point its `H` at a temp dir holding one fake
  `cron/output/<engage-jobid>/run.md` per case, call `fire_output_problems('live', hours=6)`; also
  call it unmodified against the real output. No live post is needed to verify a monitor-only change.

## Verifying the lane itself

- `x_reply_agent.py candidates engage` makes serial ssh -> Contabo -> docker-exec bird calls (150s
  timeout each) and takes about 4 minutes. A 180s foreground timeout is not a failure and leaves the
  candidates file unwritten. Run it once in the background from `/tmp`, write exit code + elapsed to a
  `.done` marker, and poll the marker; never launch it twice.
- Success = exit 0, `mode: live`, non-empty `candidates`, no `error` key, and a fresh
  `candidates-engage.json` mtime.
- A real publish is allowed only through the wrapper and is unnecessary when publish code was not
  changed.

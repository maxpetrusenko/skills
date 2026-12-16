# Mini WhatsApp Agent Breakage — 2026-08-13/14

Evidence doc (repo): `tantraStudio/docs/agent-debug-2026-08-13.md`.
Investigation pattern: read-only ssh to BOTH surfaces — VPS app (Coolify
Contabo) + mini Hermes gateway. Never restart, never send, backups before
any edit.

## Architecture reality (the thing that confuses debugging)

- The WhatsApp messaging loop for +1 954 275 9666 runs ENTIRELY on the Mac
  mini: wacli bridge + a `wa-cli-loop` script (cron every 60s, holds a
  lockdir ~90s+ per cycle).
- The VPS app (app.tantrastudio.app) is PASSIVE — booking dashboard +
  drafts/approvals UI only. Supabase shows ZERO rows in
  tantra_threads/tantra_messages/tantra_drafts for the active messaging
  period. "Nothing in the DB" does NOT mean the agent is broken.

## Breakage #1 — short follow-ups → empty drafts → NO reply (P0)

Symptom (wa-cli-loop.log):
```
2026-08-13 19:46:43  IN  "Ubud"
2026-08-13 19:46:47  draft retry 1 failed (len=0)
2026-08-13 19:46:53  draft retry 2 failed (len=0)
2026-08-13 19:47:00  SKIP: another loop running
2026-08-13 19:47:03  NO-REPLY — flagged for owner
2026-08-13 19:47:24  ESCALATE-FAIL — draft-failed
```
Root cause: `intentMinLen=2` (draft must be ≥2 chars) but short messages
produce empty drafts; 3 retries run instantly with no sleep; concurrent cron
ticks ('another loop running') block the LLM fallback. Lead gets NOTHING.
Repeated 4x Aug 13 + 2x Aug 14.

Fix applied (mini, backups, no restart):
- draft len=0 on ALL retries → send simple ack ("Thanks for your message —
  I'll get back to you shortly.") via the normal send path, log ACK-SENT.
  Escalation reserved for real send errors.
- 10-15s sleep between draft retries so the fallback isn't starved.

## Breakage #2 — lockdir stale threshold vs cron cadence (P0)

Lockdir stale threshold was +10 minutes while the cron fires every 60s. A
slow `wacli sync` holds the lock up to 10 min → 'SKIP: another loop running'
constantly during busy periods → replies starved.

Fix: stale threshold +10min → +2min; before taking the lock, if the lock is
stale, kill zombie `wacli sync` processes (PID from lock file or
`pgrep -f 'wacli sync'`), then proceed. Guarded to fire only on stale locks.

## Breakage #3 — Hermes core SessionDB.append_message kwarg (P1)

gateway.error.log:
```
Session DB append_message failed: SessionDB.append_message() got an unexpected keyword argument 'display_kind'
```
Every agent turn fails to write session history → on reload the agent loses
conversation context and may re-evaluate an engaged lead as cold.

Fix: remove the `display_kind` kwarg at the call site (grep -rn
'display_kind' ~/.hermes/ on mini). Requires a gateway restart to take
effect — schedule during low activity (restart drops the bridge briefly;
watchdog restarts it if down).

## Reusable patterns

- Probe "is the loop alive": tail wa-cli-loop.log on mini, look for IN →
  draft retry → SKIP/NO-REPLY patterns.
- Probe "is the new build live" (VPS): curl a new authOk-protected route
  unauthenticated → 403 = live, 404 = old build.
- Always make `.bak-YYYYMMDD` copies before editing any script on mini;
  `bash -n` after.


<!-- === moved verbatim from SKILL.md, 2026-09-10 size split === -->

### Mini WhatsApp agent breakage (2026-08-14) — the ACTUAL message loop

The WA messaging loop runs ENTIRELY on the mini (wacli bridge +
wa-cli-loop cron every 60s, lockdir); the VPS app is passive (booking
dashboard only — Supabase threads/messages/drafts stay empty, which
confuses 'why is nothing in the DB' debugging). Three breakage modes found
(read-only ssh to both surfaces, evidence: `docs/agent-debug-2026-08-13.md`):
1. **Short follow-ups → empty drafts → NO reply** (the 'agent breaks'
   symptom): messages like "Ubud" or "We've done it before, yes." produced
   drafts len=0, 3 instant retries failed, ESCALATE-FAIL, lead got nothing
   (6x in 2 days). Fix: len=0 on all retries → send simple ack instead of
   escalate; add sleep between retries.
2. **Lockdir stale threshold +10min vs 60s cron** → 'SKIP: another loop
   running' starves the LLM fallback in busy periods. Fix: threshold +2min
   + kill zombie `wacli sync` before taking lock.
3. **Hermes core `SessionDB.append_message(display_kind=...)` unexpected
   kwarg** → every agent turn fails to write session history → context loss
   on reload. Fix: remove the kwarg (needs gateway restart to take effect).

**RESOLVED 2026-08-14 (verified)** — do not re-investigate from scratch:
- Fixes 1+2 APPLIED directly to mini `~/.hermes/scripts/wa-cli-loop.sh`
  (backup `.bak-20260814`; a delegated worker TIMED OUT having applied
  nothing — verify worker claims, do the edit yourself via scp + patch +
  scp back). The loop is cron-driven, so the new script is live on the NEXT
  tick — no restart needed. Verified clean cycles after deploy.
- Fix 3 is a NON-ISSUE: those display_kind errors are all from 2026-08-07
  (stopped a week prior); current hermes_state.py append_message already
  accepts the kwarg. Do NOT restart the gateway for this.
- A transient cron error like `line 43: ing: command not found` at the
  moment you scp/cp the script is a partial-file read during the copy (cron
  fired mid-write), not a bug — confirm the next cycles run clean.
Full detail: `references/mini-whatsapp-agent-breakage-2026-08-13.md`.
Telegram intro workflow (Max, durable 2026-08-13): see below.

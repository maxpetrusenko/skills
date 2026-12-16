# X cron state snapshots, delivery visibility, and current-truth checks — 2026-05-07

Session lesson: when Max asks why X cron updates were not visible in Telegram or the same thread, do not assume the final answer/delivery path worked. Inspect live cron state, delivery settings, and pushed ops docs separately.

## Trigger

Use this when Max asks to review/repair X cron lanes, protect working schedules, save current state to GitHub, or complains that a prior agent said it would research/update but he saw no Telegram/thread update.

## Procedure

1. Load `x-social-media-ops` and treat it as the umbrella owner. Do not create narrow one-off X cron skills.
2. Inspect live cron state first; do not trust compacted summaries or older docs:
   - `hermes cron list` or cronjob list
   - `~/.hermes/cron/jobs.json`
   - recent `~/.hermes/cron/output/<job-id>/`
   - supervisor paused reasons
3. Separate four layers in the report:
   - live cron state
   - public X side effects/readback
   - gateway scheduler health
   - delivery visibility (`deliver=local`, `deliver=telegram`, or origin/thread delivery)
4. If Max asks to save state, write sanitized docs to the private ops repo, not raw cron/session dumps:
   - repo: `~/.hermes/manager/hermes-ops-private`
   - prefer `docs/logs/<topic>.md` for concise human state
   - prefer `cron/<topic>.sanitized.json` for selected fields only
   - include prompt hashes/bytes, not prompt bodies if riskier than needed
   - run repo validation before pushing
5. If an older pushed note is now stale, patch it with a dated correction rather than silently overwriting history.
6. Before saying an update reached Telegram or the same thread, verify the job/session delivery path. `deliver=local` means Max will not see a Telegram update unless a separate messaging send is performed.

## Current field note from 2026-05-07

A May 6 state note said four X write lanes were active. Live May 7 truth differed: the supervisor had correctly paused two lanes.

```text
X OPS umbrella: x-social-media-ops
├─ ACTIVE / OK TO RUN
│  ├─ notifications       405b30b5cd35
│  ├─ learning follow-up  a8deae17512a
│  └─ supervisor guard    479493ae153b
├─ HOLD / FIX BEFORE RUN
│  ├─ lets-connect        66246e4c03ad  malformed/doubled reply + readback mismatch
│  └─ builder-connect     f315167305f7  malformed/doubled reply + readback mismatch
└─ HELD / CONVERT BEFORE ENABLE
   ├─ agent-tools posts   9ca17ff8b6b6
   ├─ digest-news hourly  7ed268f11cb4
   ├─ ai-agent news       f7ad6c153c99
   ├─ achievements        361303aba7ee
   ├─ self-replies        0326097a3cc8
   ├─ old reply lane      31a0eee1d03c
   └─ bookmarks learning  ef05e500285e  read-only, not public-write
```

Private ops commits made in that session:

- `c20df21 docs: snapshot x cron recovery state`
- `84b1a26 docs: correct x cron lane inventory`

Files:

- `docs/logs/x-cron-recovery-state-2026-05-06.md`
- `docs/logs/x-cron-current-inventory-2026-05-07.md`
- `cron/x-protected-lanes-20260506.sanitized.json`
- `cron/x-current-lane-inventory-20260507.sanitized.json`

## Pitfalls

- Do not report “active lanes” from old handoff summaries without a fresh live cron probe.
- Supervisor pausing a lane is success, not failure, when a public-write lane emits malformed/doubled text.
- `last_status=ok` is not enough; inspect paused state and supervisor reason.
- `deliver=local` explains missing Telegram visibility. Do not blame Telegram until delivery config and gateway logs are checked.
- Max prefers a compact visual map for lane status; include one when discussing multiple X lanes.

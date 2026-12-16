# X lets-connect stable baselines and regression gates — 2026-05-06

Session learning from Max's correction: if he says an X lane/script state is “working” or “good”, treat it as a stable baseline that must be preserved/versioned before further edits. Do not keep patching live cron/scripts without a rollback point.

## Hard posting-surface rule

- Do not use `browser_navigation` for X posting. It is a separate browser surface and can be logged out while headed gstack is logged in.
- Public X browser writes use headed gstack only.
- Before any X write, prove the surface with JS/body/cookie names: URL/title/body should show X logged-in UI and `@maxsagent`/Max's Agent or authenticated X cookies (`auth_token`, `ct0`, `twid`) should be present.
- Also verify there is no duplicate/headless gstack surface stealing commands: process list should show one browse server and no `chrome-headless-shell` for the active lane.

## Known-good lets-connect baseline from logs

Main job: `66246e4c03ad`.

Strong historical baselines:

- `~/.hermes/cron/output/66246e4c03ad/2026-04-26_19-26-15.md`
  - `STATUS: DONE`
  - 8 fully successful targets
  - browser replies verified by bird
  - follows verified

- `~/.hermes/cron/output/66246e4c03ad/2026-04-30_16-05-35.md`
  - verified-count=5
  - skipped-old=0
  - blockers=0
  - browser cleanup clean
  - continuity rows written

Prefer the 2026-04-30 16:05 state as the reconstructed “good” tag candidate because it occurred after earlier transient issues and before the May 2/3 regression cluster.

## Regression timeline to remember

- 2026-04-27 17:02: transient headed-gstack browser auth missing while bird auth was OK; later recovered.
- 2026-04-29 10:18: transient X SearchTimeline 429/no usable latest results; later recovered.
- 2026-05-02: provider/Codex false-positive interruptions and misclassified downstream verification failures. Some browser replies were visible/read back, but follow/readback failures got mislabeled as `auth_blocked`.
- 2026-05-03: sustained hard auth/session regression: logged-out state, “Something went wrong. Try reloading.”, bot-detection-looking login wall, cookie import attempts, stale auth, submit/readback/cleanup failures. Cookie-import/reconnect attempts inside cron are part of the bad pattern; do not repeat them.

## Version-control finding

The relevant X automation files were not in git at the time of this session. Existing backups were ad hoc:

- `~/.hermes/state/x-lets-connect-versions/20260503T145056-0400/` existed but was stale/partial.
- `~/.hermes/scripts/*.bak-*` existed for some scripts.
- `~/.hermes/cron/jobs.json.bak-*` had many prompt/config backups.
- `~/.hermes/state-snapshots/` included secrets/auth material and must not be committed wholesale.

Future fix: create or use a non-secret X automation control repo for scripts, sanitized cron excerpts, reference docs, test runner, and stable-state manifests. Do not track cookies, `.env`, `auth.json`, `state.db`, Chrome profiles, raw sessions, or full state snapshots.

## Pre-use gates before any public X action

Before using modified X automation code, run at least:

Static checks:

```bash
python3 - <<'PY'
from pathlib import Path
for p in [
  Path.home()/'.hermes/scripts/x_gstack_lane_controller_20260502.py',
  Path.home()/'.hermes/scripts/x_reply_preflight.py',
  Path.home()/'.hermes/scripts/x_reply_decision_boundary.py',
  Path.home()/'.hermes/scripts/x_post_guard.py',
  Path.home()/'.hermes/scripts/x_visible_card_guard.py',
  Path.home()/'.hermes/scripts/x_reply_apply.py',
]:
    compile(p.read_text(), str(p), 'exec')
    print('py ok', p)
PY
node --check ~/.hermes/scripts/x_fast_follow.mjs
node --check ~/.hermes/scripts/x_fast_follow_verify.mjs
bash -n ~/.hermes/scripts/gstack_refresh_maxs_agent_auth.sh
```

Read-only/synthetic guard checks:

- `x_post_guard.py check` only, not `attempt` or `record`.
- `x_reply_preflight.py` without `--check-live-replies` unless network readback is explicitly intended.
- `x_reply_decision_boundary.py --dry-run`.
- `x_visible_card_guard.py check` only, not `attempt` or `record`.
- `bird whoami`, `bird replies`, `bird user-tweets` are readback/verification; do not treat them as write approval.

Do not use these as routine gates without explicit approval:

- `x_gstack_lane_controller_20260502.py` — no true dry-run; can write reports/probe browser/trigger cron.
- `gstack_refresh_maxs_agent_auth.sh` — mutates browser/cookies; manual recovery only.
- `x_fast_follow.mjs` — follows.
- `x_reply_apply.py --apply` — posts.
- `x_post_guard.py attempt/record` and `x_visible_card_guard.py attempt/record` — mutate ledgers.

## Correct failure labeling

Separate layers in reports and ledgers:

- browser submit proof
- bird reply readback proof
- follow action proof
- follow verification proof
- cleanup proof
- final summarization/delivery proof

If reply readback succeeds but follow verification fails, record partial success:

- `reply_verified=1`
- `follow_verified=0`
- `blocker=follow_verify_failed`

Do not label that `auth_blocked` unless a fresh headed-gstack probe proves logged-out/challenge state.

## Resume criteria after regression

Keep X posting/reply/follow cron jobs paused until:

1. stable baseline is committed/tagged or otherwise captured
2. static and read-only guard checks pass
3. headed gstack is the only posting browser surface
4. `@maxsagent` auth is proven on that surface
5. bird readback auth works
6. one-target dry-run candidate passes all checks
7. a controlled one-target run produces layer-separated proof and clean cleanup

Restart at one target per run until several consecutive runs are verified. Do not jump back to the old 5–8 target batches while browser/readback is flaky.

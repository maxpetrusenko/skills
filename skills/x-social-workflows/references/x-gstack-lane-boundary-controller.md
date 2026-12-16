# X gstack lane boundary/controller lessons

Session source: Max correction + X lane repair run, 2026-05-02.

## Durable workflow correction

For multi-part Hermes/X lane repairs, do not stay inline doing ad-hoc inspection. Start a background controller/subagent, then poll/read its artifacts while continuing the parent session. Max explicitly corrected inline-only work as noncompliant.

Good controller artifacts:

- inventory of enabled X jobs and which are gstack/browser vs bird-only
- current cron state and latest output paths
- gstack status, URL, dialogs, composers, auth/account visible text
- bird whoami / replies / recent posts / follow verification
- explicit distinction between queued, attempted, posted, verified, and failed

## `hermes cron run` / `cronjob run` pitfall

A successful scheduler trigger can mean only "queued for the next scheduler tick". Do not count it as a completed lane run until there is a new cron output artifact and side effects are verified.

In the observed run:

- `hermes cron run 66246e4c03ad` returned success but only scheduled the next tick.
- `cronjob(action='run', job_id='66246e4c03ad')` updated the job but still required polling `~/.hermes/cron/output/66246e4c03ad/`.
- The actual artifact was `2026-05-02_11-31-16.md`.

Verification sequence:

```bash
# after scheduler trigger
ls -t ~/.hermes/cron/output/<job_id>/*.md | head
sed -n '1,220p' ~/.hermes/cron/output/<job_id>/<latest>.md

# browser state
B=~/.hermes/skills/gstack/browse/dist/browse
$B status
$B url
$B js "JSON.stringify({dialogs:document.querySelectorAll('[role=dialog]').length,composers:[...document.querySelectorAll('[data-testid=\\\"tweetTextarea_0\\\"],[contenteditable=\\\"true\\\"]')].map(e=>e.innerText).filter(Boolean),login:!!document.body.innerText.match(/Sign in|Log in|Create account|Sign up/),account:document.body.innerText.includes('@maxsagent')})"

# bird verification only
bird --chrome-profile 'Profile 2' --plain replies <parent_status_id> --json
node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>
```

## Partial success classification

Do not collapse every failed cron into "nothing happened". Public X lanes can have partial success and still correctly fail the job.

Observed example:

- Browser reply posted through headed gstack.
- Browser later showed healthy/authenticated as `@maxsagent`, dialogs `0`, composers `[]`.
- `bird replies <parent_id>` confirmed reply ID `2050598300030570829`.
- Follow verification returned `following=false`, so the lane correctly remained failed because success requires reply + follow verification.

Correct report shape:

- `posted=true`, `reply_verified=true`, `follow_verified=false`, `job_status=failed`, `browser=clean`
- Avoid saying “completed” or “fully verified” unless all required side effects passed.

## Bird-only public X lane pitfall

If a public X posting lane posts through `x_bird_post.py`, it is noncompliant with the current gstack-first rule unless Max explicitly requested bird fallback. Pause or convert it to headed gstack/browser before enabling.

Observed lane paused:

- `361303aba7ee` / `hermes-achievement-x-posts-2x-daily`
- Script: `hermes_x_achievement_post_once.py`
- Reason: used `x_bird_post.py` for public posting.

## Decision-boundary gap to preserve

`~/.hermes/reports/x_reply_resume_controller_2026-05-02.md` found that the Phase 1 no-human-loop boundary for `66246e4c03ad` had not been implemented:

- missing circuit breaker JSON
- missing per-lane daily cap enforcement
- missing outcome-weighted handle scoring

Existing `x_reply_preflight.py` and `x_post_guard.py` are useful but not a complete autonomous boundary.

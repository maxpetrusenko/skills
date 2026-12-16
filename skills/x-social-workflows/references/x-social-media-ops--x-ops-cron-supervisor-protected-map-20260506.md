# X Ops Cron Supervisor protected map — 2026-05-06

Max correction: stop breaking working X cron jobs. Treat good schedule/prompt/toolset versions as protected baselines. Do not patch live jobs without a backup and a rollback point.

## Umbrella owner

`x-social-media-ops` is the umbrella X ops skill. It owns the protected/held map and the rollback logic. Lane-specific skills may define execution details, but they do not get to silently change schedules, toolsets, posting surfaces, or model routing.

## Visual control map

```text
                          ┌──────────────────────────────┐
                          │ x-social-media-ops umbrella │
                          │ protected map + rollback    │
                          └──────────────┬───────────────┘
                                         │
        ┌────────────────────────────────┼────────────────────────────────┐
        │                                │                                │
   ACTIVE protected                 ACTIVE protected                 HELD paused
   public-write lanes               read-only guard                  unsafe/unreviewed lanes
        │                                │                                │
  1 lets-connect 66246 ─┐                 supervisor 479493            direct/script/API lanes
  2 notifications 405b ─┼─ one shared headed gstack X surface          old every-4m lanes
  3 learning a8de     ──┤  click/reply/type/back in UI                 self/achievement lanes
  4 builders f315     ──┘  bird=readback/follow verify only
```

## Protected active lanes

These jobs should stay enabled unless the latest exact-layer proof shows they are unsafe. If a future update breaks them, restore the recorded schedule/prompt/toolset/model from a backed-up known-good `jobs.json`.

1. Lets-connect lane
   - job_id: `66246e4c03ad`
   - name: `x-lets-connect-browser-one-by-one-gpt55`
   - schedule: `0 8-16,19-23 * * *`
   - model: `openai-codex/gpt-5.5`
   - skills: `x-social-workflows`, `gstack`
   - toolsets: `terminal`, `file`, `skills`
   - public writes: headed gstack browser UI only
   - required style: contextual clause, ends exactly `Let's connect.`

2. Notification reply lane
   - job_id: `405b30b5cd35`
   - name: `x-notifications-interesting-triage`
   - schedule: `15,45 9-15,17-22 * * *`
   - skills: `x-notifications-triage-reply`, `bird-x-scout-review-apply`, `hermes-continuity-logging`
   - toolsets: `terminal`, `file`, `skills`
   - public writes: headed gstack browser UI only
   - no `Let's connect.` networking copy

3. Learning follow-up lane
   - job_id: `a8deae17512a`
   - name: `x-ai-agent-thread-learning-followup`
   - schedule: `35 8-23 * * *`
   - model: `gemini/gemini-3-flash-preview`
   - toolsets: `terminal`, `file`
   - public writes: headed gstack browser UI only
   - purpose: recent high-signal notification/thread learning replies, no old-notification crawling

4. Builder-connect lane
   - job_id: `f315167305f7`
   - name: `x-ai-agents-browser-halfhour-batch`
   - schedule: `30 8-16,19-23 * * *`
   - skills: `x-social-workflows`, `gstack`
   - toolsets: `terminal`, `file`, `skills`
   - public writes: headed gstack browser UI only
   - purpose: fresh builder/AI-agent posts; may end `Let's connect.` only when natural
   - note: 2026-05-01 13:52 and 14:53 artifacts were historical false scheduler errors with verified reply URLs and clean cleanup; do not call those public-write failures without checking layer proof.

5. X Ops Supervisor guard
   - job_id: `479493ae153b`
   - name: `x-ops-supervisor-guard`
   - schedule: `20 8-23 * * *`
   - skills: `x-social-media-ops`, `cron-scheduler`
   - toolsets: `cronjob`, `terminal`, `file`, `skills`
   - read-only except pausing/restoring cron records; no posting, liking, following, replying, DMing, cookie import, reconnect, or profile mutation.

## Held until separate review/conversion

Keep these paused until Max explicitly reviews a headed-gstack conversion:

- `9ca17ff8b6b6` x-agent-tools-frameworks-infra-posts-4x-daily: script/context posting path, not part of four requested lanes.
- `7ed268f11cb4` x-digest-news-hourly-55: digest/script posting path.
- `f7ad6c153c99` x-ai-agent-news-posts-10am-10pm: script/context posting path.
- `361303aba7ee` hermes-achievement-x-posts-2x-daily: achievement drafts/public-post path, review first.
- `0326097a3cc8` x-reply-to-max-posts-10am-2pm: self-reply lane, hold until no direct/fallback posting risk.
- `31a0eee1d03c` x-reply-browser-lane-paused: old every-4m lane, superseded.
- `ef05e500285e` x-bookmark-learning-scan-mini: private bookmark/read-only learning lane, not one of the requested public-write lanes.

## What “headed gstack only” means

- All X UI actions happen through `$HOME/.hermes/skills/gstack/browse/dist/browse` against the existing headed X surface.
- Use visual/UI actions: Home/Search/Notifications, Latest, click/open exact card, click reply, type into the visible composer, visually review, submit, Back/close, cleanup proof.
- `bird` is allowed only for account proof, readback, reply URL verification, and follow/follow verification where the lane allows following. Never use `bird` to post a reply.
- Python/JS may inspect the current visible DOM, do local age/math checks, run duplicate/safety guards, and write local ledgers. It must not perform X public writes, crawl in bulk, import cookies, refresh auth, or bypass UI.
- Forbidden in cron prompts for X writes: Hermes `browser_navigation`, Browserbase, cookie import, reconnect/reset/profile mutation, xurl/X API direct posting, `bird post`, `bird reply`, Python direct-post/apply scripts.

## Rollback protocol

Before any change to X cron jobs:

1. List jobs and record the current protected map.
2. Copy `~/.hermes/cron/jobs.json` to `~/.hermes/backups/x-cron-<reason>-<timestamp>/jobs.json.before`.
3. Change one lane only.
4. Run/read exactly one scheduled or manual pass.
5. Verify by layer:
   - browser surface/account proof
   - target freshness and duplicate gates
   - browser submit proof
   - external readback proof
   - follow/follow-verify proof if applicable
   - cleanup proof: dialogs=0, no `/compose/post`, no non-empty composer
6. If any protected lane regresses, restore just that lane from the backup, keep/return it paused if public-write safety is ambiguous, and record the blocker.

Do not call downstream verification failure “auth broken” without a fresh headed-gstack probe of the exact surface.

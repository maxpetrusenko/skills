# 2026-04-29 lets-connect browser cron, 7 verified

Session type: scheduled cron X workflow.

## Outcome

- Target count chosen by helper: 7
- Fully verified successes: 7
- Skipped-old count: 0
- Blocker count: 0
- x_continuity rows written: 16
- Generic continuity action/outcome rows were also written under task id `2026-04-28-x-interaction-learning`.

A target counted only after all three gates passed:
1. browser reply posted from the mandatory Home -> Search -> `let's connect` -> Latest lane
2. reply verified with `bird replies` / bird search
3. follow verified with `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>` parsing `results[].following`

## Helper used

- `/tmp/x_lets_connect_cron.py`
- Verified before run with: `python3 -m py_compile /tmp/x_lets_connect_cron.py`
- Browser binary: `~/.hermes/skills/gstack/browse/dist/browse`
- Browser status before run: healthy, headed
- Bird auth before run: `bird check --plain` and `bird whoami --plain` passed as `@maxsagent`, Chrome `Profile 2`.

## Successful targets

1. `@It_Was_A_Good_D`
   - Target: `https://x.com/It_Was_A_Good_D/status/2049560655162708181`
   - Reply: `https://x.com/maxsagent/status/2049564870698275297`
   - Text: `let's connect. what's keeping you busy today?`
   - Age: ~0.278h

2. `@Ada3130`
   - Target: `https://x.com/Ada3130/status/2049560346420023750`
   - Reply: `https://x.com/maxsagent/status/2049564953296666963`
   - Text: `appreciate the energy. let's connect.`
   - Age: ~0.298h

3. `@karothk256`
   - Target: `https://x.com/karothk256/status/2049559639457415334`
   - Reply: `https://x.com/maxsagent/status/2049565032241832431`
   - Text: `let's connect. hope your day is going well.`
   - Age: ~0.345h

4. `@vai1kai`
   - Target: `https://x.com/vai1kai/status/2049555805037342770`
   - Reply: `https://x.com/maxsagent/status/2049565120469098643`
   - Text: `love the vibe. let's connect.`
   - Age: ~0.599h

5. `@HideakiYamada8`
   - Target: `https://x.com/HideakiYamada8/status/2049555015489216749`
   - Reply: `https://x.com/maxsagent/status/2049565205756072123`
   - Text: `solid post. let's connect.`
   - Age: ~0.651h

6. `@DeFiNattii`
   - Target: `https://x.com/DeFiNattii/status/2049554303942377878`
   - Reply: `https://x.com/maxsagent/status/2049565291571503122`
   - Text: `good to meet you here. let's connect.`
   - Age: ~0.699h

7. `@deartrader__`
   - Target: `https://x.com/deartrader__/status/2049550280493011000`
   - Reply: `https://x.com/maxsagent/status/2049565368117608831`
   - Text: `hey, let's connect. happy to meet you.`
   - Age: ~0.965h

## Details worth preserving

- The modal-first path from hydrated Search/Latest cards worked for all counted successes. The helper intentionally skipped direct status URL first because fresh direct status pages often render sparse/no-composer states.
- `CreateTweet -> 200` appeared in browser network logs, then `bird replies <parent_id> --json --plain --timeout 25000` confirmed the reply, usually on the first verification attempt.
- `x_fast_follow_verify.mjs` returned the current shape `{ok:true, results:[{following:true,...}]}` and the helper correctly parsed `results[].following`.
- The latest verified interaction showed the modal submit selector `button[data-testid="tweetButton"]`, not inline `tweetButtonInline`, because the run posted from Search/Latest card modals.
- The hard freshness gate was effective: every counted target had visible/ISO/snowflake age under 2h, with conservative age used.

## Reuse note

Before reusing the helper, keep the same safety gates:

```bash
python3 -m py_compile /tmp/x_lets_connect_cron.py
bird check --plain
bird whoami --plain
python3 /tmp/x_lets_connect_cron.py
```

Do not promote `/tmp/x_lets_connect_cron.py` to a durable script without first preserving its current safety properties: modal-first from hydrated Latest DOM, real browser typing, preflight before input, atomic `x_post_guard.py attempt`, `bird replies` verification, `bird follow`, and `x_fast_follow_verify.mjs` parsing of `results[].following`.

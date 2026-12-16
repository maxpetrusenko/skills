# X lets-connect auth-gated dry-run — 2026-05-06

## Trigger

Max asked to test the `let's connect` X lane and find issues without resuming it. The active cron was `66246e4c03ad` / `x-lets-connect-safe-auth-gated-hourly`.

## Safe test boundary

Do **not** resume the cron, post, follow, import cookies, run `gstack_refresh_maxs_agent_auth.sh`, use `browse connect`, or navigate through login/challenge screens during this audit. This is an auth-gated/read-only lane check until Max explicitly asks to resume writes.

## What to inspect

1. Load cron job from `~/.hermes/cron/jobs.json` and match by `id` as well as `job_id`.
2. Record state, schedule, provider/model, toolsets, last run/status/error.
3. Inspect prompt for:
   - gstack/default-browser auth probe
   - bird auth/readback/follow verification
   - forbidden cookie import / reconnect / Browserbase / Hermes browser tools
   - shared browser lock
   - `x_visible_card_guard.py check` and `attempt`
   - `x_reply_preflight.py`
   - `x_reply_decision_boundary.py --dry-run`
   - circuit-breaker / daily cap / outcome feedback state
4. Inspect recent cron output under `~/.hermes/cron/output/<job-id>/` and separate:
   - action proof
   - external readback proof
   - follow proof
   - cleanup proof
   - final summarization/provider errors
5. Check state files:
   - `~/.hermes/state/x_post_guard.json`
   - `~/.hermes/state/x_visible_card_guard.json`
   - `~/.hermes/state/continuity/x_interactions.jsonl`
   - `~/.hermes/state/continuity/x_outcomes.jsonl`
   - `~/.hermes/state/lets_connect_circuit.json`
   - `~/.hermes/state/x_decision_boundary/volume_state.json`

## Read-only component smoke

Use a synthetic fresh snowflake target; do not touch real X targets:

```bash
fresh=$(python3 - <<'PY'
from datetime import datetime, timezone
TW=1288834974657
ms=int(datetime.now(timezone.utc).timestamp()*1000)
print((ms-TW)<<22)
PY
)
target="https://x.com/test/status/$fresh"
reply="Always good to meet builders working on AI automation. Let's connect."
post="Looking for builders working on AI automation workflows. Anyone else building in public?"

python3 -m py_compile \
  ~/.hermes/scripts/x_reply_preflight.py \
  ~/.hermes/scripts/x_reply_decision_boundary.py \
  ~/.hermes/scripts/x_post_guard.py \
  ~/.hermes/scripts/x_visible_card_guard.py
python3 ~/.hermes/scripts/x_post_guard.py check --target-url "$target" --reply-text "$reply" --window-hours 48
python3 ~/.hermes/scripts/x_reply_preflight.py --target-url "$target" --reply-text "$reply" --lane lets-connect --max-age-hours 2
python3 ~/.hermes/scripts/x_reply_decision_boundary.py --target-url "$target" --post-text "$post" --reply-text "$reply" --lane lets-connect --max-age-hours 2 --dry-run
python3 ~/.hermes/scripts/x_visible_card_guard.py check --handle testbuilder --post-text "$post" --reply-text "$reply" --age-text 5m --lane lets-connect --max-age-hours 2 --window-hours 48
bird --chrome-profile 'Profile 3' --cookie-source chrome --plain whoami
```

Expected healthy local result: compile PASS; all local guards `allowed=true`; bird shows `@maxsagent`.

## Gstack auth probe

Probe the default gstack browser surface exactly, not a different browser/controller:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" status
"$B" url
"$B" goto https://x.com/home
"$B" wait --networkidle || true
"$B" js 'JSON.stringify({url:location.href,text:(document.body.innerText||"").slice(0,1200),account:/@maxsagent|maxsagent/i.test(document.body.innerText||""),home:!!document.querySelector("[data-testid=AppTabBar_Home_Link]"),search:!!document.querySelector("[data-testid=SearchBox_Search_Input]"),post:!!document.querySelector("[data-testid=SideNav_NewTweet_Button]"),signIn:/Sign in|Log in|Create account|Sign up/i.test(document.body.innerText||""),challenge:/Cloudflare|verify you are human|unusual traffic|Something went wrong|Try reloading/i.test(document.body.innerText||""),dialogs:document.querySelectorAll("[role=dialog]").length})'
```

2026-05-06 result on Max's mini: bird Profile 3 auth was OK, but default gstack redirected to X logged-out landing (`Happening now`, `Join today`, `Sign in`), with Home/Search/Post UI absent. Treat this as `gstack_auth=logged_out`; do not post.

## Findings from this audit

- Current job was paused: `enabled=false`, `state=paused`, last status `ok`.
- Current prompt had good auth-gating and explicitly forbade cookie import/reconnect/reset.
- Current prompt used `x_visible_card_guard.py` but lacked explicit `x_reply_preflight.py` and `x_reply_decision_boundary.py --dry-run` calls.
- Missing/weak explicit state:
  - `~/.hermes/state/lets_connect_circuit.json`
  - `~/.hermes/state/lets_connect_handle_weights.json`
  - `~/.hermes/state/lets_connect_blocklist.json`
  - `~/.hermes/state/x_decision_boundary/volume_state.json` unless decision-boundary is actually invoked
- Recent runs showed two failure classes: auth/profile drift and composer/readback instability. Do not conflate them.
- No evidence in this lane of Google scraping/crawling/harvesting/dataset collection/proxy rotation/multi-account creation. It is X UI automation. The platform-risk shape is repeated browser/profile/cookie automation and X logged-in/logged-out/challenge transitions, not scraping.

## Recommended fix before any write

1. Keep paused until default gstack DOM and bird both verify `@maxsagent`.
2. Do not cookie-import/reconnect inside cron.
3. Re-add decision boundary dry-run before any attempt/write.
4. Add/consult circuit breaker state before search/navigation, and pause on repeated auth/composer/readback failures.
5. Limit to one target per run until bird readback is reliable.
6. Report browser submit, readback, follow, follow-verify, cleanup, and final summarization as separate layers.

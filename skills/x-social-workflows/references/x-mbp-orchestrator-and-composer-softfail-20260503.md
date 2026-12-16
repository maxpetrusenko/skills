# X MBP orchestrator boundary + composer soft-fail — 2026-05-03

## Trigger

Use this when an X lane seems to fail when called from MacBook Pro/local Telegram, but succeeds or partially succeeds from Mac mini cron/worker, especially for lets-connect exact status URLs.

## Findings from floxen4 case

Target: `https://x.com/floxen4/status/2051029814681694215`

Observed evidence:

- Mac mini cron job `66246e4c03ad` was enabled/scheduled and ran.
- Browser auth on mini was healthy: X showed `@maxsagent`, no login wall, no dialogs, no stale composer text.
- `bird --chrome-profile 'Profile 3' --cookie-source chrome --plain whoami` verified `@maxsagent`.
- `bird read` saw the original floxen4 post.
- `bird replies <target>` found no reply from `@maxsagent`.
- follow verification for `floxen4` returned false.
- MacBook Pro was online on Tailscale but SSH port 22 refused connections, so local MBP logs could not be inspected directly.

Classification:

- Not an auth failure.
- Not proof that MBP browser execution should be fixed locally.
- Root issue was X composer/write verification: browser/UI appeared to submit, but downstream readback failed.
- This matches the known status-page inline composer / `/compose/post` soft-fail mode.

## Correct handling

1. Treat MacBook Pro/local Telegram as orchestration only for X workflows unless Max explicitly overrides in that same session.
2. Run headed gstack, `bird`, cookie imports, reply/follow verification, cron patches, and browser cleanup probes on Mac mini/workers.
3. For exact status targets, avoid status-page inline composer when it shows broken-state signs. Prefer Search → Latest visible-card modal path.
4. Never claim success from browser toast or visual submit alone. Require `bird replies` readback for the target and follow verification where the lane includes follows.
5. If `bird replies` is empty and browser/auth probes are healthy, classify as `downstream_failure=reply_readback` or composer soft-fail, not `auth_failed`.
6. Only follow after reply readback succeeds; otherwise the lane creates mismatched side effects.
7. Check lane concurrency before rerun: shared gstack sessions can collide across public X browser jobs.

## Minimal probe bundle

```bash
# On Mac mini / worker, not MBP unless explicitly overridden
bird --chrome-profile 'Profile 3' --cookie-source chrome --plain whoami
bird --chrome-profile 'Profile 3' --cookie-source chrome --plain read '<target-url>'
bird --chrome-profile 'Profile 3' --cookie-source chrome --plain replies '<target-url>'
node ~/.hermes/scripts/x_fast_follow_verify.mjs '<handle>'

B="$HOME/.hermes/skills/gstack/browse/dist/browse"
cat >/tmp/x_cleanup_probe.js <<'JS'
JSON.stringify({
  url: location.href,
  dialogs: document.querySelectorAll('[role=dialog]').length,
  composePath: location.pathname.includes('/compose'),
  textareaText: Array.from(document.querySelectorAll('[data-testid="tweetTextarea_0"], [contenteditable="true"]')).map(e => e.innerText).filter(t => t && t.trim()),
  auth: !!document.querySelector('[data-testid="AppTabBar_Home_Link"]') && !/Sign in|Log in|Create account|Sign up/.test(document.body.innerText),
  account: document.body.innerText.includes('@maxsagent'),
  somethingWrong: document.body.innerText.includes('Something went wrong')
})
JS
"$B" eval /tmp/x_cleanup_probe.js
```

# X browser-lane concurrency and cleanup — 2026-05-03

## When this applies

Use this when running or debugging multiple @maxsagent X lanes that share the default gstack browser session, especially `x-lets-connect-browser-hourly-work-hours` and `x-ai-agent-thread-learning-followup`.

## Jobs observed

- `66246e4c03ad` / `x-lets-connect-browser-hourly-work-hours`
  - Enabled, scheduled hourly at `25 8-23 * * *`
  - Model/provider: `MiniMax-M2.7` / `minimax`
  - Uses headed gstack via terminal/file/skills
- `a8deae17512a` / `x-ai-agent-thread-learning-followup`
  - Enabled, scheduled hourly at `35 8-23 * * *`
  - Model/provider: `gemini-3-flash-preview` / `gemini`
  - Uses browser/terminal/file/skills

## Key learning

Do not assume these lanes can run safely in parallel just because separate cron jobs trigger successfully. They share the same default gstack browser/account. Parallel or near-overlapping execution can collide in X's composer/modals/tabs even when auth is healthy.

Observed outcome:

- Notification / AI-agent thread lane succeeded: replied/liked/logged and verified through bird.
- Let's-connect lane was active but brittle: one follow verified, browser reply submission looked visible, but `bird replies` readback returned empty; the next target fell into `/compose/post` with stale refs and disabled Reply button.
- Browser ended clean afterward at `https://x.com/home`, dialogs `0`, no draft text, Home/account visible, no login wall.
- Therefore: classify as composer/coordination failure, not auth failure.

## Recommended controller policy

1. Treat public X browser lanes as mutually exclusive unless explicitly collision-testing.
2. Before starting a lane, acquire a lane lock or check that no other browser X cron is currently active.
3. If a scheduler trigger only queues a job, poll for a fresh `~/.hermes/sessions/session_cron_<job_id>_*.json` artifact before judging completion.
4. After every lane, run browser cleanup/auth probe and `bird whoami`.
5. If a lane fails while browser/auth probes are healthy, do not label it `auth failed`; inspect composer state and readback separately.

## Cleanup/auth probe

Use the gstack browser, not memory:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
$B tabs
$B url
cat >/tmp/x_cleanup_probe.js <<'JS'
(() => JSON.stringify({
  url: location.href,
  dialogs: document.querySelectorAll('[role=dialog]').length,
  composePath: location.pathname.includes('/compose'),
  textareaText: Array.from(document.querySelectorAll('[data-testid="tweetTextarea_0"], [contenteditable="true"]')).map(e => e.innerText).filter(t => t && t.trim()),
  disabledTweetButtons: Array.from(document.querySelectorAll('[data-testid="tweetButtonInline"], [data-testid="tweetButton"]')).map(e => ({ text: e.innerText, ariaDisabled: e.getAttribute('aria-disabled'), disabled: !!e.disabled })),
  auth: !!document.querySelector('[data-testid="AppTabBar_Home_Link"]') && !/Sign in|Log in|Create account|Sign up/.test(document.body.innerText),
  account: document.body.innerText.includes('@maxsagent'),
  somethingWrong: document.body.innerText.includes('Something went wrong'),
  bodyStart: document.body.innerText.slice(0, 300)
}))()
JS
$B eval /tmp/x_cleanup_probe.js
bird --chrome-profile 'Profile 3' --cookie-source chrome --plain whoami
```

Healthy cleanup evidence from the run:

```json
{
  "url": "https://x.com/home",
  "dialogs": 0,
  "composePath": false,
  "textareaText": [],
  "auth": true,
  "account": true,
  "somethingWrong": false
}
```

## Classification rules

- `cronjob run success` = queued/scheduled only, not lane success.
- `last_status=ok` = cron session completed, not necessarily all public side effects verified.
- `browser reply visible + bird readback empty` can be propagation delay only if browser shows the actual reply text in-thread. If the browser is not showing the reply, treat readback empty as unverified.
- `Home visible + @maxsagent visible + bird whoami ok` means auth is healthy. Do not re-import cookies as a first response.
- `/compose/post` + disabled Reply button after typing is a composer broken state. Stop/recover; do not keep clicking stale refs.

## Durable artifact from session

Detailed operator snapshot was saved at:

`/Users/maxsmacmini/.hermes/state/x-two-lane-flow-concurrency-20260503.md`

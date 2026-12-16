# X gstack default auth probe fix — 2026-05-03

## Trigger

Use when a headed X lane appears logged out, shows "Something went wrong", or fails auth checks while Max can see the default gstack browser is actually logged in as `@maxsagent`.

## Finding

The brittle path was probing or resetting the wrong browser layer. `browse connect`, Hermes browser tools, Browserbase-like contexts, or URL-redirect checks can inspect a stale/different surface and falsely report X auth failure.

The working method was the default gstack browse CLI against the visible headed session:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
~/.hermes/scripts/gstack_refresh_maxs_agent_auth.sh
"$B" goto https://x.com/home
"$B" wait --networkidle || true
"$B" js 'JSON.stringify({url:location.href,account:document.body.innerText.includes("@maxsagent"),hasHome:!!document.querySelector("[data-testid=AppTabBar_Home_Link]"),hasSearch:!!document.querySelector("[data-testid=SearchBox_Search_Input]"),hasPost:!!document.querySelector("[data-testid=SideNav_NewTweet_Button]"),signIn:/Sign in|Log in|Create account|Sign up/.test(document.body.innerText),somethingWrong:/Something went wrong|Try reloading/.test(document.body.innerText),dialogs:document.querySelectorAll("[role=dialog]").length})'
```

Good auth proof:

- `account: true`
- at least one of `hasHome`, `hasSearch`, `hasPost` is true
- `signIn: false`
- `somethingWrong: false`

Cookie presence alone is not proof.

## Operational patch made

- Cron job `66246e4c03ad` / `x-lets-connect-browser-hourly-work-hours` was updated to require default gstack browse CLI and staged verification.
- `~/.hermes/scripts/gstack_refresh_maxs_agent_auth.sh` was patched to navigate to X before scoped cookie import, import relevant Chrome profile cookies into the live context, reload, then run the DOM auth probe.
- `~/.hermes/scripts/x_gstack_lane_controller_20260502.py` was partially updated to add `gstack_auth_probe()` and `CHROME_PROFILE = "Profile 3"`.

## Verified outcome

Two lets-connect replies succeeded through the default gstack UI and were verified with `bird replies` plus follow verification:

1. `@Ananthr27104587`
   - target: `https://x.com/Ananthr27104587/status/2051011308255093132`
   - reply: `https://x.com/maxsagent/status/2051024518014029933`
   - readback and follow verification passed.

2. `@hydra_privacy0`
   - target: `https://x.com/hydra_privacy0/status/2051010160156442953`
   - reply: `https://x.com/maxsagent/status/2051024865302311030`
   - browser sent toast, readback, and follow verification passed.

## Pitfalls

- Do not call `$B connect` during a working headed lane; it can reset or switch the surface.
- Do not label `bird replies` failure, follow failure, or follow-verify failure as auth/browser failure without a fresh probe of that layer.
- Do not count a browser toast as full success. Full verified count requires browser submit/readback and follow verification when the lane asks for follows.
- If tool budget/session is interrupted, note whether any script patch was syntax-checked. In this session, the controller patch was not dry-run after the last edit.

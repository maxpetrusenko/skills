# X lets-connect cron auth misdiagnosis, 2026-05-03

## Symptom

The active cron job `66246e4c03ad` (`x-lets-connect-browser-hourly-work-hours`) reported:

- `auth=logged_out`
- persistent X `Something went wrong` / bot-detection login dialog
- `browser_reply=failed`

But a direct headed gstack probe immediately afterward showed the browser was actually authenticated as `@maxsagent`:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" goto https://x.com/home
"$B" wait '[data-testid="AppTabBar_Home_Link"]' || true
"$B" snapshot -i -d 3
```

The snapshot showed Home/Search/Notifications nav and account menu for `Max's Agent @maxsagent`. Search Latest also loaded fresh `let's connect` results.

## Proven recovery/probe sequence

When a lets-connect cron run reports logged out or bot-detection:

```bash
~/.hermes/scripts/gstack_refresh_maxs_agent_auth.sh

B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" goto https://x.com/home
"$B" wait '[data-testid="AppTabBar_Home_Link"]' || true
"$B" snapshot -i -d 3 | head -160

"$B" goto "https://x.com/search?q=%22let%27s%20connect%22%20-filter%3Areplies&src=typed_query&f=live"
"$B" wait '[data-testid="cellInnerDiv"]' || true
```

Important: `browse wait '[data-testid="cellInnerDiv"]'` may print `Selector matched multiple elements`; treat that as a selector-specificity quirk, not failure. Continue with DOM extraction or snapshot.

## Diagnosis rule

Do not accept a cron-agent final line of `auth=logged_out` as sufficient proof. Separate layers:

1. Cron scheduler active/enabled state.
2. Cron child final report.
3. Browser session auth state, proven by `/home` nav and `@maxsagent` account/UI.
4. Search Latest hydration and visible cards.
5. Browser submit/readback/follow verification.

A stale/broken page inside the cron child can cause false auth failure while the persistent gstack session is usable.

## Manual fallback pattern

If the cron lane is active but brittle, a direct visible-browser fallback can continue the lane:

1. Navigate to Search Latest with `"let's connect" -filter:replies`.
2. Extract cells with a temp eval file if shell quoting gets annoying.
3. Pick one fresh, non-reply, non-spam card.
4. Run `x_visible_card_guard.py check`, then `attempt` immediately before submit.
5. Click that card's visible reply button, type in the visible composer, submit.
6. Verify with `bird search`/`bird replies`, follow, and `x_fast_follow_verify.mjs`.

The 2026-05-03 manual candidate that passed `check` was `@kamran_majeed20`, a fresh full-stack/agenticAI connection post. The guard-approved draft ended with exactly `Let's connect.` as required by the lane.

## Skill update implication

For future cron debugging, patch the lane prompt or wrapper so it probes `/home` and/or runs `gstack_refresh_maxs_agent_auth.sh` before declaring auth failure. Do not reconnect/copy cookies blindly if the visible browser is already healthy; prove the exact failing layer first.

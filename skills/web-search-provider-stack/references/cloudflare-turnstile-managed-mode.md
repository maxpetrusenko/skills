# Managed-mode Cloudflare Turnstile vs scrapling (verified 2026-08-06)

## Symptom

Fetching pages behind a managed Turnstile challenge (verified on upwork.com job pages):

```
INFO: Cloudflare page didn't disappear after 10s, continuing...
INFO: Looks like Cloudflare captcha is still present, solving again
INFO: The turnstile version discovered is "managed"
```

The solver loops this sequence forever. Through the MCP server the call dies at the
300s MCP timeout (or the bulk pool errors after ~60s). `real_chrome: true`,
headless, and persistent stealthy sessions all hang identically. Consecutive 300s
timeouts can wedge the whole scrapling MCP server ("MCP server 'scrapling' is
unreachable" — wait for the auto-retry window ~10-60s before reusing it).

## What this means

"Managed" Turnstile is the interactive/human-only Cloudflare challenge mode.
scrapling's `--solve-cloudflare` handles interstitial/checkbox Turnstile but NOT
managed mode. Retrying with different flags is wasted time — there is no
solver-side flag that clears it.

## What to do instead

1. Stop after ONE diagnostic run. The CLI run (not MCP) is the diagnostic:
   ```bash
   timeout 110 ~/.browser-use-env/bin/scrapling extract stealthy-fetch \
     "<url>" /tmp/out.md --solve-cloudflare --ai-targeted --timeout 90000
   ```
   The CLI's own log lines tell you the challenge type; the MCP only returns a
   silent 300s timeout.
2. Switch to a real logged-in browser session (user's Chrome with cookies) or
   manual handoff. On this Mac the cua-driver screen capture needs a one-time
   macOS "Allow" click on the `universalAccessAuthWarn` dialog before GUI driving
   works; `hermes computer-use doctor` passes even when captures return 0x0.
3. If the page has a logged-out public variant reachable another way (search
   cache, RSS, API), use that instead.

## Infrastructure prerequisites

- scrapling needs Playwright browsers installed once:
  `~/.browser-use-env/bin/patchright install chromium` (full chromium + headless
  shell). Without it: `Executable doesn't exist at ...
  ms-playwright/chromium-<rev>/...` and `patchright install` is the fix.

## Notes

- Upwork also returns 403 + Cloudflare Ray ID to plain/stealth fetches from this
  IP even before the Turnstile widget; there is no bot path to Upwork job pages
  from here — plan for the user's logged-in session or user-pasted content.

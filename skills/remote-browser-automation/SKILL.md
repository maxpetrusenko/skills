---
name: remote-browser-automation
description: Use when driving a remote visible Chrome via CDP.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [browser-automation, cdp, playwright, ssh, captcha, forms, mini]
    related_skills: [credential-evaluation-applications, webapp-testing, browser-oauth-cdp]
---

# Remote Browser Automation (CDP tunnel + Playwright)

## Overview

Drive a remote host's VISIBLE Chrome (e.g. Mac mini / maxiclaw) from the main Mac via an SSH CDP tunnel + Playwright. The browser stays headed and visible on the remote host so Max can watch and take over when blocked — the default browser lane per AGENTS.md ("operate browser pages on mini; leave visible for handoff").

## When to Use

- Any authenticated browser task that should run on mini (portals, forms, applications, account setups)
- When Max wants the page visible on mini "to continue" if the agent gets blocked
- Multi-step form automation on ASP.NET/select2/Stripe-style sites
- reCAPTCHA v2 on a page you're already driving

## Recipe

1. Find the remote Chrome's debug port:
   ```bash
   ssh mini "cat ~/.agent-browser/profiles/<profile>/DevToolsActivePort"   # prints PORT + /devtools/browser/<id>
   ```
   (Chrome for Testing launches with --remote-debugging-port=0; the real port is written to DevToolsActivePort.)
2. Tunnel + verify:
   ```bash
   ssh -f -N -L 52407:localhost:52407 mini
   curl -s http://localhost:52407/json/version   # Chrome/151...
   curl -s http://localhost:52407/json/list      # tabs
   ```
3. Drive with Playwright (`~/.browser-use-env/bin/python` has it):
   ```python
   browser = await p.chromium.connect_over_cdp("http://localhost:52407")
   ctx = browser.contexts[0]          # logged-in profile context
   page = next(pg for pg in ctx.pages if "domain" in pg.url)   # select tab by URL, NOT pages[-1]
   ```

## Form-automation patterns (all field-tested)

- **Visually-hidden radios/checkboxes** (custom-styled): Playwright check()/click() times out ("element is not visible"). Use `document.getElementById('x').click()` via evaluate — native click works on hidden inputs. Read back `checked` after.
- **select2 single-select**: click `.select2-selection`, type into `.select2-search__field`, wait, click the `.select2-results__option` by text.
- **select2 multi-select**: set `option.selected` on the native `<select>` + dispatch `change` (Select2 syncs); verify `.select2-selection__choice` chips.
- **HubSpot chat iframe intercepts clicks** (`#hubspot-messages-iframe-container`): hide it via JS or submit via `form.requestSubmit(btn)` — requestSubmit fires validation like a real click; prefer it over Playwright click when overlays interfere.
- **Slow POST navigations**: submit fires and navigation destroys the evaluate context ("Execution context was destroyed"). Treat submit as fire-and-forget; inspect state in a SEPARATE run.
- **Verify saves case-insensitively**: portals render saved rows in ALL CAPS; a case-sensitive `"X in body"` check returns False even when saved.
- **Stripe payment pages: never refresh.** Refreshing invalidates the PaymentIntent → generic "An unexpected error occurred." banner. Not an outage — websearch finds nothing. Recovery: go back one step (e.g., `showstep?appStep=12`) and Continue again; verify the total (`#orderTotal`) before retrying.
- **Chrome payment autofill only triggers on a real user click** into the card field — hand card entry to the user on the visible browser. Never type card numbers.

## reCAPTCHA v2 via 2captcha direct API

The captcha-solver MCP browser sessions do NOT persist between separate mcporter invocations ("Unknown browser session"). Solve directly:
```bash
KEY=$(doppler secrets get APIKEY_2CAPTCHA --plain -p api_keys -c dev)
# sitekey: iframe src k= param, or .g-recaptcha data-sitekey
curl -s "https://2captcha.com/in.php?key=$KEY&method=userrecaptcha&googlekey=SITEKEY&pageurl=<URL>&json=1"   # → request=ID
curl -s "https://2captcha.com/res.php?key=$KEY&action=get&id=<ID>&json=1"  # poll ~10s; status:1 → request=TOKEN
```
Inject: set `#g-recaptcha-response` value + dispatch input/change; `grecaptcha.getResponse()` then reports the token and server validation accepts it. Works with invisible v2. ~80s solve.

## gws Gmail (verification links + sending with attachments)

- Fetch verification emails: `gws gmail users messages list --params '{"userId":"me","q":"from:noreply@ece.org newer_than:1d"}'` then `messages get` + parse HTML for the href.
- Send with attachment: `gws gmail users messages send --params '{"userId":"me"}' --json '{"raw": "<base64url MIME>"}'` — userId param REQUIRED.
- ARG_MAX pitfall: >2MB attachment fails "Argument list too long". Resize first: `sips -Z 1600 -s format jpeg -s formatOptions 80`.
- gws prints "Using keyring backend: keyring" to stderr — don't merge 2>&1 into JSON parsers.

## References

- `references/remote-chrome-cdp-playwright-driving.md` — full field notes from the 2026-08 ECE/WGU session (DevToolsActivePort detail, tab selection, navigation-destroy patterns).
- Domain-specific walkthrough: `credential-evaluation-applications` (NACES/AICE) uses this skill's pattern for its ECE flow.

## Common Pitfalls

1. `ctx.pages[-1]` grabs a stale/other tab — always select by URL.
2. Refreshing a payment page → broken PaymentIntent; regenerate via back/continue, don't reload.
3. Websearching generic portal errors as outages before checking session state.
4. Passing secrets/card numbers through scripts — pass via env, never print; never type card numbers.

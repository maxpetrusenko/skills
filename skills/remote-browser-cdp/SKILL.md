---
name: remote-browser-cdp
description: Drive browsers over CDP (local or remote) incl. forms.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [browser, cdp, playwright, automation, forms, captcha, select2, remote]
    related_skills: [international-credential-evaluation, macos-screenshot-ocr, gstack, computer-use]
---

# Drive a Real Visible Browser over CDP (local or another host)

## When to Use
- Need to automate a REAL headed browser the user can watch / hand off (e.g., "page should be visible on mini so I can continue").
- Multi-step form filling, account creation, verification-link flows, payment pages.
- The target browser is on another machine (Mac mini / maxiclaw) with the user's logged-in profile and saved payment methods.

## Browser session discovery (agent-browser daemon) — do NOT hardcode a CDP port
> SUPERSEDED 2026-11-08 (Max, tab isolation): do NOT run `agent-browser session list` to pick a session and never use a name taken from command output (empty list prints "No active sessions"; using it launched a stray logged-out Chrome on 11-05 and 11-07). `maxpetrusenkoagent-mini` is retired. LinkedIn/job-ops/Medium/WaaS/ATS lanes on the mini use the fixed session the lane prompt names with `--cdp 9334` on every command (LinkedIn: `--session li-p3 --cdp 9334`), work only in their own `tab new --label <lane>-<n>` tab (`tab <label>` before each step), never select/navigate/close an instagram.com tab or a tab they did not open, close only their own tabs, and never launch a Chrome. The text below is history.
- agent-browser launches its own Chrome for Testing with `--remote-debugging-port=0` (DYNAMIC port owned by the daemon, `~/.agent-browser/<session>.sock/.pid`). A lane preflight that hardcodes `port_open(127.0.0.1, 9222)` will report a FALSE "CDP port not open" blocker while the real session is up. Discover instead:
  1. `agent-browser session list` → parse indented names (lines like `→ default` mark the current; plain indented lines are other sessions).
  2. Probe read-only: `printf '(() => JSON.stringify({href: location.href, title: document.title}))()\n' | agent-browser --session <name> eval --stdin`
  3. GOTCHA: the CLI DOUBLE-ENCODES eval output — stdout is a JSON string containing a JSON object. `json.loads` once gives a str; call `json.loads` again to get the dict.
  4. Treat reachable sessions as connection evidence; prefer the session whose name matches the agent profile (e.g. `maxpetrusenkoagent-mini`), navigate it to the target site (e.g. linkedin.com/feed), verify URL has no `/login`/`authwall`.
- When the preflight feeds an agent prompt: DON'T gate on a port. Hand the connection task to the agent with a fallback order (live agent-browser session → start it with `agent-browser --session <name> open <url>` → any open CDP port → launch own browser). Max's rule: "it should run not hardcoded, but handed out to agent to figure out how to connect and reply."
- Python pitfalls hit while probing: `dict.fromkeys(names)[:max_probe]` raises `KeyError` (fromkeys returns a dict — wrap in `list(...)`); `agent-browser eval --stdin` needs `input=` in subprocess, not argv.

## Core Recipe: CDP over SSH tunnel
1. Find the remote Chrome's debug port: `cat ~/.agent-browser/profiles/<profile>/DevToolsActivePort` (Chrome for Testing writes the real port even when launched with `--remote-debugging-port=0`).
2. Tunnel: `ssh -f -N -L <port>:localhost:<port> mini`.
3. Verify: `curl -s http://localhost:<port>/json/version` and `/json/list` (tabs, titles, URLs).
4. Drive with Playwright: `playwright.chromium.connect_over_cdp("http://localhost:<port>")`, reuse `browser.contexts[0]` (keeps the logged-in profile + cookies + payment profile).
5. Select tabs by URL substring (`"ece.org" in pg.url`), NEVER `pages[-1]` — tab order shifts.
6. The browser stays VISIBLE on the remote host — user can watch and take over.

## Stubborn Form Automation (all hit in production Aug 2026)
- **select2 widgets**: label-click gets intercepted by the widget overlay. For multi: set native select values + `dispatchEvent(new Event('change',{bubbles:true}))`. For single (search/typeahead): click `.select2-selection` → type into `.select2-search__field` → click `.select2-results__option`.
- **Hidden radios/checkboxes** (custom-styled, `input` invisible): Playwright `check()` fails "element is not visible" → use `element.click()` via `page.evaluate`.
- **Chat widget iframe intercepts clicks** (HubSpot `#hubspot-messages-iframe-container`): hide it via JS before clicking underneath.
- **Submit button "not visible"/click times out** (button off-viewport or overlay): `form.requestSubmit(btn)` via JS is the reliable trigger.
- **Navigation destroys the execution context** mid-script: after any `requestSubmit`, verify state in a SEPARATE fresh tool call (`await page.wait_for_timeout` then re-connect and read).
- **Case-sensitive text search gotcha**: saved rows can render in ALL CAPS — search `body.innerText` case-insensitively.
- **Repeated "required" errors after a submit**: the page may have reloaded and RESET checkboxes/radios — re-check state before re-firing.

## Captcha: direct 2captcha API (when MCP session doesn't persist)
- The captcha-solver MCP (mcporter) can lose browser sessions between calls ("Unknown browser session") — don't fight it; call the API directly (key in Doppler `api_keys/dev:APIKEY_2CAPTCHA`).
```bash
export KEY=$(doppler secrets get APIKEY_2CAPTCHA --plain -p api_keys -c dev)
# submit
curl -s "https://2captcha.com/in.php?key=$KEY&method=userrecaptcha&googlekey=<SITEKEY>&pageurl=<URL>&json=1"
# poll every ~10s until "status":1 — token in "request" (~60-90s typical)
curl -s "https://2captcha.com/res.php?key=$KEY&action=get&id=<ID>&json=1"
```
- Inject: set `#g-recaptcha-response` textarea value + dispatch input/change; verify `grecaptcha.getResponse()` returns the token before submitting.

## Email verification / reset links (gws Gmail)
```bash
gws gmail users messages list --params '{"userId":"me","q":"from:noreply@ece.org newer_than:2d","maxResults":5}' 2>/dev/null
gws gmail users messages get --params '{"userId":"me","id":"<id>","format":"full"}' > /tmp/mail.json 2>/dev/null
# decode: payload.parts[].body.data = base64.urlsafe_b64decode; regex href="https?://[^"]+" for verify/reset links
```
- Redirect stderr (`2>/dev/null`) — gws prints "Using keyring backend" to stderr and pollutes piped JSON.
- "Forgot password" flows sometimes EMAIL a temp password (in HTML `<div style="font-weight:bold">...`), then a ResetPassword form wants temp + new.
- New passwords: use the user's standard secret (Max: Doppler `MY_PW_ADI`, projects `api_keys` dev_personal/dev) — never invent + lose one (the account-creation form navigates away and the generated value is unrecoverable).

## Payment-page pitfall
- Payment pages (Stripe etc.) warn "Do not refresh or click back" for a reason: a refresh invalidates the session → generic "An unexpected error occurred." Fix: navigate directly back to the previous step URL (e.g., `showstep?appStep=12&applicationUUID=...`) and Continue to regenerate. Retry worked; the failure was session-level, not a site outage.

## Measuring layout instead of eyeballing a screenshot

A screenshot proves a layout is wrong; it never proves it is fixed and it gives no numbers. When the complaint is geometric — a panel clipped off an edge, a dialog not centred, a control off-viewport — pin the viewport and read rects. `Emulation.setDeviceMetricsOverride` is the only way to reproduce a bug that appears at a width your own window does not have (`window.resizeTo` is a no-op in a session, so the window you measure in is the window you launched).

```bash
# scripts/cdp-measure.py launches headless Chrome, pins the viewport, optionally sets auth
# (cookie + localStorage, then reload), clicks by case-insensitive text regex, and measures.
python3 scripts/cdp-measure.py http://127.0.0.1:3323/practitioners --width 900 --height 700 \
  --cookie tantra-auth-token=<token> \
  --local-storage tantra-supabase-access-token=<token> \
  --click-regex invite --selector "[role=dialog]"
# → {"viewport":{"width":900,"height":700},
#    "results":{"[role=dialog]":{"position":"fixed","left":130,"right":770,"width":640,
#                                 "centred":true,"inside":true}}}
```

- **Quote the reading, not an adjective.** `position`, `left`/`right` vs `innerWidth`, centring, and `scrollWidth`/`scrollHeight` against the client box are what turn "looks fixed" into evidence; a screenshot of the fixed state proves nothing to a reader who cannot see where the edges were.
- **Measure the BEFORE state as well** — temporarily set `el.className` back to the old classes with `--eval`, measure, restore. That is what makes the root-cause claim honest instead of a story (an anchored panel measured `left:1385, inside:true` at a 1512px window and is the same code that clipped at the user's narrower one).
- **Match trigger buttons case-insensitively** (`--click-regex invite`): in a narrow layout headers collapse buttons to icons or render them in ALL CAPS, and an exact-text match finds nothing while the page looks right.
- Needs `websockets` (installed); `websocket-client` is not, so import `websockets.sync.client`. A `--cdp-url` session that refuses a follow-up call (`already running with different config`) is not worth debugging — this path needs no daemon.
- Sanity-check the click landed before trusting a measurement: an element that is `missing` almost always means the trigger never opened (not authorised, wrong page, or the regex matched nothing), and a measurement of the wrong element reads as a layout bug you did not introduce.

## Clicking, and proving, on a media page (the two traps that fake a product bug)

- **A JS `.click()` is not a user gesture.** `video.play()` (and `requestFullscreen()`, file pickers, permission prompts) then rejects with `NotAllowedError`, the page's own catch handler runs, and the UI returns to its pre-click state — overlay back, label reset, `readyState: 0`, no network request. That reads exactly like a broken player. With the `browser-use` CLI, `state` prints a numbered element list; `browser-use --session <s> click <index-from-state>` sends a REAL input event, so activation-dependent behaviour is what the user gets. Reach for the index click whenever the handler calls `play()`.
- **`browser-use ... eval` does not await promises** — an async IIFE returns `{}` and looks like the page returned nothing. Stage the value on `window` and read it in a second call:
  `eval "(function(){window.__p='pending';fetch(u).then(r=>window.__p=r.status).catch(e=>window.__p='ERR '+e.message);return 'started'})()"` then `eval "window.__p"`. Same shape for a multi-URL probe: loop inside one async function and stash a joined string.
- **A failed media fetch in the harness is not a product defect — prove the OBJECT out-of-band first.** When `<video>` ends on `MEDIA_ERR_SRC_NOT_SUPPORTED` with a `performance` entry carrying `transferSize: 0` and a `status` of 0, the request died at the network layer, not in the codec. Before touching the app: fetch the same URL from the shell (expect `200`/`206` plus the right content-type) and probe the container for real codecs (`avc1` = H.264, `hvc1`/`hev1` = H.265, `mp4a` = AAC). Measured: the page itself loaded while `https://example.com` failed from the SAME session — the session reaches only allowlisted hosts, so third-party object storage (R2/S3) can never be exercised inside it, and the asset was valid h264+aac throughout. Report that as a harness limitation WITH the out-of-band proof, and confirm the click path separately (`performance.getEntriesByType('resource')` entry with `initiatorType: 'video'` proves the element issued the request).

## Reading a site the user is already logged into (no restart, no clicks)

When the ask is "the page is already open, tell me what's on it" — a task board, a dashboard, a platform behind a login — do not aim at their live browser. The three rules, in order:

1. **Find where the session actually is before trusting the user's memory of which machine.** Probe cookie DBs, not opinions:
   ```bash
   for b in ~/Library/Application\ Support/Google/Chrome ~/Library/Application\ Support/BraveSoftware/Brave-Browser; do
     cp "$b/Default/Cookies" /tmp/ck.db 2>/dev/null && sqlite3 /tmp/ck.db "select host_key,count(*) from cookies group by host_key" | grep -i '<target-domain>'
   done
   ```
   On a second box run the same over `ssh`. Cookie hosts plus `History` URLs settle it in one call; a session can live on a machine the user did not name, and shipping a report about the wrong host wastes the whole turn. Check Chrome, Brave, and Safari — Safari cookies are `Cookies.binarycookies` (use `strings | grep`), not sqlite.
2. **Never restart or kill the user's browser to win `--remote-debugging-port`.** Their tabs are the work. Copy the minimum profile instead and run a second, invisible Chrome:
   ```bash
   mkdir -p /tmp/prof/Default && cp "$HOME/Library/Application Support/Google/Chrome/Local State" /tmp/prof/ \
     && cp -R "$HOME/Library/Application Support/Google/Chrome/Default/Cookies"* /tmp/prof/Default/ \
     && cp "$HOME/Library/Application Support/Google/Chrome/Default/Preferences" /tmp/prof/Default/
   # one-shot read:
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir=/tmp/prof \
     --no-first-run --disable-gpu --virtual-time-budget=9000 --dump-dom "<url>"
   ```
   Nothing in their window changes and no macOS app-locator or automation prompt is raised.
3. **Multi-step inspection: `--remote-debugging-port=9331` plus `scripts/cdp-text.mjs`.** Node ≥22 ships a global `WebSocket`, so the script needs no package install — the system python does not have `websocket-client`, so a python CDP client is the slower detour. `node scripts/cdp-text.mjs <url> [waitMs]` returns `{url,title,text}`.

Boundaries worth knowing before burning calls:

- **`--dump-dom` on a hydrated SPA dumps an empty shell.** The tell is a short body plus `location.href` pointing at `/login` or `?redirect=`; read `url` from the CDP result, not just the text, before concluding the page is empty.
- **SSO islands do not authenticate from a copied profile.** If the app fronts Okta (`sign in with Okta FastPass`, `vercel-passport-*`), Google, or any device-bound flow, the copy lands on the sign-in screen with a perfectly healthy cookie jar. That is a hard stop, not a puzzle: name the gated URL, say which identity provider guards it, and ask for a single interactive sign-in — never farm credentials, MFA codes, or session tokens.
- **`osascript` cannot reach another Mac's GUI apps over SSH** (`-10810`, and `launchctl asuser` is refused). Apple Events need the local Aqua session, so the cross-host path is CDP or the profile copy above, not AppleScript. Same-user `ssh localhost` on the machine that owns the display does work.
- **Clean up the copy: it holds a live cookie jar.** `pkill -f "remote-debugging-port=9331"` and `rm -rf /tmp/prof` when the read is done, and confirm no headless Chrome is left behind.

## Support Files
- `scripts/cdp-text.mjs` — open a URL in an existing headless Chrome on a debug port and print `{url,title,text}`; the no-restart read path above.
- `references/ece-application-drive-2026-08.md` — full annotated drive of the ECE application (selectors, step URLs, quirks).
- `scripts/cdp-measure.py` — viewport-pinned geometry measurement (launch headless Chrome, set auth, click by regex, read `getBoundingClientRect()` per selector). Use it instead of eyeballing a screenshot whenever the UI complaint is about position, clipping, or centring.
- `references/linkedin-daily-lanes-mini.md` — the mini LinkedIn daily lanes (own-post-replies/hiring-posts/dm-calendar), the agent-browser session discovery fix, and the verification recipe.

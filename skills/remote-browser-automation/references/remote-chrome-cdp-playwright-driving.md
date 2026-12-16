# Remote Chrome CDP Driving — Field Notes (2026-08-06, ECE/WGU session)

Session-tested details behind the remote-browser-automation recipe. Host: main Mac → mini/maxiclaw, profile `maxpetrusenkoagent`.

## Port discovery
- `~/.agent-browser/profiles/<profile>/DevToolsActivePort` contains `PORT\n/devtools/browser/<id>` even when the process was launched with `--remote-debugging-port=0`.
- `pgrep -fl 'Chrome for Testing'` on the remote shows the profile path if unsure which profile is running.

## Playwright over CDP specifics
- `browser.contexts[0]` = the persistent logged-in profile context. New tabs via `ctx.new_page()` share cookies/logins.
- Multiple ECE/portal tabs accumulate (Login, ResetPassword, ForgotPassword, EmailVerify, webapplication...). Always select by `"domain" in pg.url` — `pages[-1]` is unreliable.
- Playwright lives in the browser-use venv: `~/.browser-use-env/bin/python`. System python also had playwright.
- After `form.requestSubmit(btn)`, the page navigates and any pending `page.evaluate` dies with "Execution context was destroyed, most likely because of a navigation". Pattern: fire submit in one run, `wait_for_timeout`, then a SEPARATE run re-locates the page and verifies.
- Screenshot every step to /tmp (evidence + vision fallback).

## ASP.NET form specifics (accounts.ece.org)
- Hidden custom-styled radios/checkboxes: `element.click()` via JS works; Playwright `check()`/`click()` times out on "element is not visible". Read back `.checked` after.
- Radios whose label text is shared across options (e.g., rush "FIVE DAY RUSH / NO RUSH" under one label): select by VALUE (`input[value='2312']`), not label regex — a label-regex match clicked the wrong option silently.
- select2 single (institution search): open `.select2-selection` → type `.select2-search__field` → wait → click `.select2-results__option` containing the name.
- select2 multi (why-chosen): set native `<select>` options' `.selected` + dispatch `change`; verify `.select2-selection__choice` chips (they include the ×).
- HubSpot chat widget (`#hubspot-messages-iframe-container`) intercepts pointer clicks on buttons below it: hide via `style.display='none'` or submit via `form.requestSubmit(btn)`.
- Save verification: the education-history list renders institution in ALL CAPS ("UKRAINIAN STATE UNIVERSITY...") — case-sensitive search for "Ukrainian State University" returned False although the row saved. Search case-insensitively.
- Signature/certification fields: ECE "Sign and Submit" requires `#certificationName` text + `#acceptTerms` checked; the checkbox resets on failed submits.
- The payment total (`#orderTotal`, e.g. "US $279.00") is authoritative; line-item math may differ slightly (their number wins).

## Stripe payment page (appStep 13)
- ECE payment uses Stripe Elements (js.stripe.com/v3, live pk key). "An unexpected error occurred." appears after a reload — refreshing invalidated the PaymentIntent (the page warns "Do not refresh or click back during the payment process").
- Recovery: goto `showstep?appStep=12` (payment choice) → Continue → fresh appStep=13 with total intact.
- Pay Now validates the Stripe card element ("Your card number is incomplete."); the element lives in an iframe (componentName=payment).
- Chrome's saved-card autofill only appears on a REAL click into the card field — scripted mouse.click at the iframe center did not open it. Hand card entry to the user on the visible browser.

## 2captcha direct API
- MCP captcha-solver session vanished between mcporter calls ("Unknown browser session") — sessions don't persist across separate `npx mcporter call` invocations. Direct API is the reliable path.
- in.php: `method=userrecaptcha&googlekey=<sitekey>&pageurl=<url>&json=1` → status 1, request=<id>. Poll res.php every ~10s (~80s total). Key from Doppler `api_keys/dev` APIKEY_2CAPTCHA.
- Sitekey source: `iframe[src*="recaptcha"]` src `k=` param, or `.g-recaptcha` data-sitekey.
- Injection: set `#g-recaptcha-response` value + dispatch input/change. `grecaptcha.getResponse()` returns the token afterwards ("HAVE_RESPONSE") and the form POST carries it.

## gws Gmail
- Verification/reset emails from noreply@ece.org: list with `q="from:noreply@ece.org newer_than:1d"`, get with format=full, parse HTML part for `href="https://accounts.ece.org/EmailVerify/..."` / `ResetPassword/...`.
- ForgotPassword flow sends a TEMP password in the email body (styled div "Temporary Password") — parse the HTML, not text/plain (which was empty).
- Send with attachment: `--params '{"userId":"me"}' --json '{"raw": ...}'`; a 2MB JPG → "Argument list too long"; resize with sips (-Z 1600, formatOptions 80 → ~500KB) fits.
- "Using keyring backend: keyring" goes to stderr — keep 2>/dev/null or don't merge when piping to JSON parsers.

## Secrets hygiene
- ECE creds: `~/.hermes/secrets/ece_account.txt` (chmod 600). Max convention: `max.petrusenko@gmail.com` + MY_PW_ADI (Doppler `api_keys/dev_personal`) for accounts — pass via env var, never print.
- Never type card numbers; never print passwords/tokens to chat or logs.

---
name: web-form-automation
description: Fill multi-step web application/order forms end-to-end.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [browser, cdp, forms, select2, recaptcha, 2captcha, gmail, automation]
    related_skills: [gstack, web-search-stack, macos-screenshot-ocr, notion]
---

# Web Form Automation (multi-step application/order forms)

## When to Use
- Filling long multi-step web forms on Max's behalf: government/application forms, school/credential evaluations (ECE/WES), insurance, orders that need account creation + email verification + document upload + payment.
- Any flow where the browser must stay VISIBLE for Max to hand off when blocked (default per AGENTS.md: operate on mini / maxiclaw).

## Core Patterns

### 1. Drive mini's visible Chrome via CDP (user handoff pattern)
Max's agent-browser profile runs headed on mini. Drive it from this Mac while it stays visible:
```bash
# find port
ssh mini "cat ~/.agent-browser/profiles/maxpetrusenkoagent/DevToolsActivePort"   # e.g. 52407
ssh -f -N -L 52407:localhost:52407 mini
# drive it (browser-visible; profile has saved logins + payment methods)
~/.browser-use-env/bin/python - <<'EOF'
from playwright.async_api import async_playwright
import asyncio
async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://localhost:52407")
        ctx = browser.contexts[0]                       # logged-in profile
        page = await ctx.new_page()
        await page.goto("URL", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)
        # ... fill, click, screenshot to /tmp for verification ...
asyncio.run(main())
EOF
```
Notes: `browser.contexts[0]` is the real profile (saved passwords/payment). Screenshots land locally; the live page is on mini for Max. Select the right tab by URL, not `pages[-1]` (LinkedIn tabs exist in this profile).

### 2. Form-fighting (select2, hidden radios, overlays)
- **select2 single**: click `.select2-selection` → type into `.select2-search__field` → click `.select2-results__option` by text. Multi-select: set `selected` on native `<select>` options + dispatch `change` (chips appear automatically).
- **Hidden radios** (custom-styled, `visibility:hidden`): use `document.getElementById('id').click()` — Playwright `check()` times out on invisible inputs. Remember month selects are often 0-indexed (Sep = '8').
- **HubSpot chat iframe** intercepts clicks: `document.getElementById('hubspot-messages-iframe-container').style.display='none'`, then click; or skip Playwright click entirely and use `form.requestSubmit(btn)`.
- **Continue buttons that time out on "waiting for navigation"**: click landed — just re-read `page.url`/body after 5-8s instead of retrying.
- Reliable submit: find visible button by text, then `btn.closest('form').requestSubmit(btn)`.
- Read back field values + look for `.error`/`label`-attached validation messages after each submit; validation errors name the missing field ("Need Number" = password needs a digit).

### 3. reCAPTCHA v2 injection via direct 2captcha API
The captcha-solver MCP's browser session does NOT persist between `mcporter call` invocations. Direct API (key in Doppler `api_keys/dev` `APIKEY_2CAPTCHA`) works with no session:
```bash
KEY=$(doppler secrets get APIKEY_2CAPTCHA --plain -p api_keys -c dev)
RESP=$(curl -s "https://2captcha.com/in.php?key=$KEY&method=userrecaptcha&googlekey=<SITEKEY>&pageurl=<URL>&json=1")  # status:1, request=<ID>
# poll res.php?action=get&id=<ID> every ~10s until status:1 → token (~80s)
```
Inject: set `#g-recaptcha-response` value = token, dispatch `input`+`change`. `grecaptcha.getResponse()` then returns it and server-side validation accepts. Sitekey from `iframe[src*="recaptcha"]` src `k=` param or `.g-recaptcha` data-sitekey.

### 4. Email verification links via gws (Gmail CLI)
- `gws gmail users messages list --params '{"userId":"me","q":"from:noreply@X newer_than:1h"}'` → message id.
- `gws ... messages get --params '{"userId":"me","id":"...","format":"full"}' > /tmp/mail.json` — **redirect stdout to a file**; the "Using keyring backend: keyring" line goes to stderr and `2>&1 | python json.load` breaks.
- Many verification/reset emails are HTML-only: parse `text/html` part (base64), regex `href="(https://...)"` for the verify/reset link; temp passwords sit in styled divs (search for "Temporary Password" context).
- After reset, use the user's standard password (below), not the emailed temp one.

### 5. Credentials discipline
- **Save generated credentials to `~/.hermes/secrets/<account>.txt` (chmod 600) BEFORE submitting** — a generated password stored only in the form is LOST when the page navigates after submit (recoverable only via forgot-password).
- Max's standard account identity: use `max.petrusenko@gmail.com` + `MY_PW_ADI` (Doppler `api_keys` dev_personal) for new account signups wherever possible.
- Payment: card autofills from mini's Chrome payment profile at checkout — Max confirms the card; the agent never handles card numbers.

### 6. Sending the support ticket (gws +send) when the blocker is site-side
When a flow is blocked by a site outage (not Max's account/browser), close the loop by filing the ticket from Max's Gmail:
- Find the right address: `browse.sh search "<org> support email contact"` first; official help pages may be auth-gated (WGU's support page redirects to login — search engines still index the mailbox). WGU Academy: `PACASupport@academy.wgu.edu`, CC `servicedesk@wgu.edu`.
- Write the body as evidence-first: symptom + browsers tried → root cause with exact broken URL(s) → response headers (`Server:`, `x-cache:`, `Last-Modified:`) → expected fix → "affects all users, not just my account" → account email.
- `gws gmail +send --to ... --cc ... --subject ... --body ...` — ALWAYS run `--dry-run` first (validates MIME/base64 without sending), then send.
- Verify: `gws gmail users messages get --params '{"userId":"me","id":"<id>","format":"metadata","metadataHeaders":["To","Cc","Subject","Date"]}'` and confirm `LabelIds: ['SENT']` before telling Max it's sent.
- Keep the body in a file (`write_file`) then `BODY=$(cat file)` so shell quoting doesn't mangle it.

## Pitfalls
- **Renderer pegged after login (evaluate hangs, url works)**: if `page.evaluate()`/`inner_text` hang but `page.url`/`page.goto` still return, the page's main thread is stuck (SPA boot failure or infinite loop) — the renderer never finishes. Don't keep retrying evaluate on the same page; open a FRESH page (`fresh = ctx.new_page()`) and read the raw HTML via the navigation response (`r = fresh.goto(url); html = r.text()`) — the response layer works even when the renderer is wedged. Screenshots may also time out; that's consistent with a stuck renderer, not a wrong selector. When running Playwright probes in the background, use `python -u` — buffered stdout is lost if the probe times out mid-run.
- **Blank page / "waiting for the page" after login on a SPA**: check whether the app's JS modules actually serve as JS. Get the dashboard HTML (`curl -L <url>`), extract `type="module"` script srcs, then `curl -s -o /dev/null -w "%{content_type}" <script_url>`. If any returns `text/html` (S3/CloudFront SPA-fallback serving index.html for a missing chunk), the browser refuses to execute it (`Failed to load module script: ... MIME type of "text/html"` in console) and the app never boots in ANY browser. This is a server-side deploy bug (e.g. WGU Academy 2026-08-04: `app.wgu.edu/runtime.js` missing → dashboard hung for everyone); switching browsers won't fix it — report to the site owner with the failing asset URL + headers. Full incident detail + ticket workflow: `references/wgu-academy-dashboard-outage.md`.
- Google SERP is hard-blocked from Max's IP — never use google.com search in research lanes (see web-search-stack).
- Notion API search misses attachment-only pages — grep the local mirror `~/Desktop/Projects/max/living-knowledgebase/raw/notion-live` for keyword context (see notion skill).
- Subagent context-cap: if a research subagent returns "Context length exceeded" with no summary, salvage its data from the live transcript log (`~/.hermes/cache/delegation/live/<deleg_id>/task-N.log` — search/result lines carry the findings).

## References
- `references/jxa-into-brave-logged-in-forms.md` — when cua-driver text entry fails or the site is bot-walled and logged in on Brave: drive forms via AppleScript JXA + injected JS (React input setter, typeahead click, Save-button re-check). Proven on Upwork 2026-08-07 (see also freelance-job-applications skill for the Upwork-specific workflow).
- `references/upwork-profile-and-yc-waas-2026-08-07.md` — Upwork profile editing specifics (70-char title, exact skill catalog: RAG="Retrieval Augmented Generation", LLM="LLM Prompt"/"LLM Prompt Engineering", 20-skill cap) and the YC Work-at-a-Startup application flow (curated umbrella skill catalog, share-step field names, Save & next → companies listing).
- `references/wgu-academy-dashboard-outage.md` — WGU Academy dashboard outage (2026-08-06): blank-SPA diagnosis path, S3 SPA-fallback MIME bug, support contacts + ticket.
- `references/international-credential-evaluation.md` — ECE → WGU transcript flow (2026-08-06): NACES/AICE rules, ECE account+application steps, Ukraine doc-requirement status, costs/timeline.

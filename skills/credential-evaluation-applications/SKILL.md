---
name: credential-evaluation-applications
description: Use for NACES/AICE foreign credential evaluations.
version: 1.0.0
author: Hermes Agent
metadata:
  hermes:
    tags: [naces, aice, transcript, evaluation, ece, wes, wgu, international, admissions]
    related_skills: [browser-oauth-cdp, macos-screenshot-ocr, notion]
---

# Credential Evaluation Applications (NACES/AICE)

Use when Max's US application/employer requires a course-by-course evaluation of international (non-US) credentials — most commonly WGU's "Request Your Transcripts" step flagging an institution as International.

## Key facts (verified Aug 2026)

- WGU requirement: transcript must come from a NACES or AICE member as an official **course-by-course evaluation in English**, sent to `transcriptinfo@wgu.edu` (or mailed to WGU Transcripts Dept, 4001 South 700 East STE 300, Salt Lake City UT 84107-2533).
- **ECE (ece.org) is the recommended agency** — NACES charter member, ~2 wks standard after docs received (dashboard says ~3 wks; 5-business-day RUSH $90), course-by-course **$199**, **+$30 per institution** (electronic delivery), **translation waiver $85** (accepts Ukrainian docs as-is, no certified translator needed). WES is the slower/more recognizable alternative (~$205+, 2-5 wks).
- WGU dashboard estimates 6-12 wks for international eval — that is worst-case; a fast agency clears it in ~2-4 wks.
- If start date is tight vs eval timeline, WGU lets you push the start date (Dec/Jan) with no penalty.

## Standard flow (ECE U.S. Evaluation Report)

1. Create account at accounts.ece.org → verify email (email arrives from noreply@ece.org; fetch with `gws gmail users messages list/get`, parse HTML for the `href` link). Dashboard has "Start U.S. Application".
2. Step 1 Personal info: name as on credentials, DOB, address, phone, delivery method. Step-1 required fields that are easy to miss: `#contactName` (delivery contact), phone-type radio, `application.evalueeDeliveryMethodId` radio.
3. Step 2 Delivery: search institution in the select2 typeahead → pick WGU → panel shows **ELECTRONIC DELIVERY** → Save Delivery → verify "Your Selected Institutions" row shows Report Copies: 1.
4. Purpose: Further Education → level Graduate → field of study (e.g. "Artificial Intelligence & Machine Learning").
5. Report type: Course by Course (US $199).
6. Education history: country (Ukraine = value 211) → institution/city/dates/citations (native + English) → graduated yes → name-on-credentials → save. **Verify the saved row exists in "Your Educational History" BEFORE continuing** (see pitfall: ALL-CAPS rendering).
7. Required docs review: read the country panel → check `#acceptReadReqDoc` → Continue.
8. Customer agreement: fill `#certificationName` (electronic signature) + check `#acceptTerms` → "Sign and Submit Application".
9. Payment choice: credit card (`paymentChoice`=1) → Pay page shows `#orderTotal` (authoritative total). STOP for Max's approval + card autofill before Pay Now.

## Country document rules (always read the panel — it decides scans vs originals)

- **Ukraine**: Diploma issued 2000+ is checkable at https://info.edbo.gov.ua/edu-documents/ — if ECE can verify it online, **photocopies (scans) of the diploma are acceptable**. The **Diploma Supplement (Додаток до диплома) is NOT verifiable → ORIGINAL must be mailed** to ECE. That means: upload diploma scans after ordering, AND physically mail the supplement. Same rule at secondary level.
- Other countries: check the ECE country-specific Documentation Requirements page (accounts.ece.org/DocumentRequirement/{id}); look for "Photocopy or Scan" vs "Original" per document type.
- Language: Ukrainian docs accepted as-is (country list includes Ukrainian); the $85 translation waiver avoids needing certified English translations.

## Tooling: drive the VISIBLE browser on mini via CDP

Max wants the browser visible on mini (so he can take over if blocked). Pattern proven 2026-08:

```bash
# 1. read the live Chrome DevTools port from the agent-browser profile
ssh mini "cat ~/.agent-browser/profiles/maxpetrusenkoagent/DevToolsActivePort"   # prints PORT + browser target
# 2. tunnel it to this Mac
ssh -f -N -L <PORT>:localhost:<PORT> mini
# 3. drive with Playwright over CDP (browser stays headed and visible on mini)
~/.browser-use-env/bin/python - <<'PY'
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://localhost:<PORT>")
        ctx = browser.contexts[0]
        page = next(pg for pg in ctx.pages if "ece.org" in pg.url)
        # ... fill / click / screenshot
asyncio.run(main())
PY
```

- Select the right tab by URL (multiple ECE tabs accumulate; `ctx.pages[-1]` is unreliable).
- Screenshot every step to /tmp for evidence.

## Form-automation pitfalls (all hit live)

- **select2 widgets**: multi-select → set native `<select>` option.selected + dispatch `change` (select2 syncs). Single-select typeahead → click `.select2-selection`, type into `.select2-search__field`, click the `.select2-results__option`.
- **Visually-hidden radios/checkboxes** (custom-styled): Playwright `check()`/`click()` times out ("element is not visible"). Use `document.getElementById('x').click()` via evaluate — native click works on hidden inputs.
- **HubSpot chat iframe intercepts clicks** (`#hubspot-messages-iframe-container`): clicks land on the widget. Hide it (`w.style.display='none'`) or submit the form via `form.requestSubmit(btn)` — and prefer `requestSubmit` generally; it fires validation like a real click.
- **Navigation kills the script context**: after `requestSubmit`, `page.evaluate` often dies with "Execution context was destroyed". Treat submit as fire-and-forget; inspect state in a SEPARATE run.
- **ALL-CAPS false negatives**: sites render saved rows in uppercase ("UKRAINIAN STATE UNIVERSITY..."). A case-sensitive `"Ukrainian State University" in body` returned False even though the row saved. Search case-insensitively.
- **Save generated passwords BEFORE submitting**: a generated ECE password was lost when the form navigated; recovery forced a ForgotPassword round-trip (temp password arrives in the email body — fetch with gws). Keep a copy in `~/.hermes/secrets/<account>.txt` (chmod 600) or reuse the user convention below.
- **Stripe payment pages: never refresh.** Refreshing invalidates the PaymentIntent → generic "An unexpected error occurred." banner (the page warns "do not refresh or click back during the payment process"). Not an agency outage — websearch returns nothing. Recovery: navigate to the previous step (`showstep?appStep=12`) and Continue again to regenerate a fresh payment session; verify `#orderTotal` intact before retrying.
- **Chrome payment autofill only triggers on a real user click** into the card field; scripted clicks won't open the saved-card dropdown. Hand card entry to the user on the visible mini browser.
- **Emailing scans (gws)**: `gws gmail users messages send --params '{"userId":"me"}' --json '{"raw": "<base64url MIME>"}'` — the userId param is REQUIRED, and a 2MB+ attachment fails with "Argument list too long" (ARG_MAX). Resize first: `sips -Z 1600 -s format jpeg -s formatOptions 80`. gws prints "Using keyring backend: keyring" to stderr — don't merge 2>&1 into JSON parsers.

## User conventions (Max)

- **Accounts/forms use `max.petrusenko@gmail.com` + `MY_PW_ADI` (Doppler: `api_keys/dev_personal`)** — Max said "use this email everywhere". Pass via env var, never print.
- **Payment cards live in the mini agent-browser Chrome payment profile** — at checkout the card autofills; Max confirms the card, the agent never types card numbers.
- **Captcha**: AGENTS.md approves the captcha-solver MCP, but its browser sessions do NOT persist between mcporter invocations. Use the **direct 2captcha API** instead (key = `APIKEY_2CAPTCHA` in Doppler `api_keys/dev`): `scripts/solve_recaptcha_v2.py`. Inject the token into the page's `#g-recaptcha-response` textarea (dispatch input/change) — `grecaptcha.getResponse()` then reports HAVE_RESPONSE and server validation accepts it.

## Support files

- `references/ece-wgu-2026-08.md` — full session trace: application state, appStep mapping, diploma OCR content, cost line items, exact field names/IDs.
- `scripts/solve_recaptcha_v2.py` — direct 2captcha solve (sitekey + pageurl → token).

## Verification

- Order placed = dashboard shows application + order total; ECE sends order confirmation email.
- Docs step: upload diploma scans in ECE account; mail ORIGINAL supplement to ECE's mailing address; then click WGU dashboard "Done! I have requested your transcripts".

## After the report comes back

The ECE report feeds the school's own **transfer credit evaluation** — a different document, and the only one that says which courses actually transfer. When Max then asks how to finish faster, whether Study.com/Sophia credits apply, or what a certification is worth, switch to the `degree-credit-acceleration` skill: it starts from that evaluation PDF, prices each route per competency unit, and knows that ACE providers stop counting at the graduate level.

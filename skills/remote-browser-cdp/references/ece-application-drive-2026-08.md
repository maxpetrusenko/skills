# ECE Application Drive — annotated transcript (2026-08-06)

Driving the ECE (ece.org) evaluation application on mini's visible Chrome from this Mac, via Playwright CDP over SSH tunnel. Reusable as a worked example of every stubborn-form technique in the parent skill.

## Setup
```
ssh -f -N -L 52407:localhost:52407 mini        # tunnel to mini's Chrome (port from ~/.agent-browser/profiles/maxpetrusenkoagent/DevToolsActivePort)
curl -s http://localhost:52407/json/list        # see tabs
python3 - <<'EOF'  (using ~/.browser-use-env/bin/python which has playwright)
  browser = await p.chromium.connect_over_cdp("http://localhost:52407")
  ctx = browser.contexts[0]                     # logged-in profile, saved payment methods
  page = [pg for pg in ctx.pages if "ece.org" in pg.url][0]
EOF
```

## Flow + quirks encountered (in order)
1. **Account creation** (`accounts.ece.org/CreateAccount`): fields `#firstNameStp1, #middleNameStp1, #lastNameStp1, #username, #email_again, #password, #password_again, #howDidYouHear, #whyChosenOptions` (select2 multi) + reCAPTCHA.
   - Password validation: "Need Number" error means password needs a digit — check programmatically, don't guess.
   - Select2 multi (whyChosenOptions): set native select values ['8','2','12'] + dispatch change → chips appear.
   - Captcha: sitekey from `iframe[src*="recaptcha"]` src match `k=([^&]+)`; solved via direct 2captcha API; injected into `#g-recaptcha-response`; `grecaptcha.getResponse()` confirmed token.
   - Submit: `button:has-text('Create Account')` — use Enter-in-field or JS; then success = "Verify Email" page.
2. **Email verify**: Gmail (gws) → noReply@ece.org "Action Required: Confirm Your ECE Account" → href `https://accounts.ece.org/EmailVerify/<uuid>` → open → "Account verified, please login".
3. **Forgot password recovery** (generated password lost — account creation form had navigated): ForgotPassword emails temp password (`<div style="font-weight:bold">tmMtnwYm</div>` in HTML); ResetPassword form: `#tempPassword, #newPassword, #confirmPassword`; set new = Doppler MY_PW_ADI.
4. **Login**: `#email` + `#pass` (NOT #username) + `button:has-text('Login')` → dashboard.
5. **U.S. Application**: `webapplication.webapplication/startinsignia?countryId=214` → "Start Application" (skip Insignia $45).
6. **Step 1 (appStep=1)**: name prefilled from account; DOB selects are 0-indexed months (Sep=8); `#address1=917 SW 18th Ct`, `#countryId=214`, `#city=Fort Lauderdale`, `#stateId=12`, `#deliveryPostalCode=33315`, `#phoneStp1`, required: `#contactName`, phoneType radio MOBILE, `application.evalueeDeliveryMethodId` radio (26/27/12 — pick first), `#quantityEvaluee=0`. `#evalueeContinueBtn`.
7. **Step 2 delivery**: institution search = select2 single: click `#institutionSearch .select2-selection` → type in `.select2-search__field` "Western Governors University" → click option "WESTERN GOVERNORS UNIVERSITY - TRANSCRIPTS DEPARTMENT" (4001 South 700 East, Salt Lake City 84107) → "Save Delivery" panel (ELECTRONIC DELIVERY, Report Copies: 1) — Save via `form.requestSubmit(btn)` (HubSpot chat iframe intercepts normal clicks → hide `#hubspot-messages-iframe-container` first).
8. **Purpose**: `#education` checkbox + `#levelOfEducation` radio value=Graduate (hidden → JS click) + `#educationFieldsOfStudy=Artificial Intelligence & Machine Learning`.
9. **Report type**: single radio `reportTypeComponentProductId` value 2041 (Course by Course $199) — click by value.
10. **Education history (appStep=5)**: `#countryEdHistory=211` (Ukraine), `#nameOfInstitution=Ukrainian State University of Finance and International Trade`, `#city=Kyiv`, `#yes` (graduated), Sep 2008-Jun 2012, `#citation=Диплом бакалавра, Менеджмент`, `#englishCitation=Bachelor's Diploma, Management`, `#yesOn` (name matches), `#additionalNameInput`, `#sendingDocumentsYes` → Save Education History. VERIFY the row appears under "Your Educational History" — institution renders in ALL CAPS; case-sensitive search said False and looked like a failure when it actually saved.
11. **Required docs (appStep=6)**: Ukraine rules (see international-credential-evaluation skill); `#acceptReadReqDoc` checkbox → Continue.
12. **Rush/translation (appStep=9)**: radios `rushTypeId` (value 0 = no rush, 951 = $90 rush) and `actuallNoTranslationId` (value 2312 = waiver $85, 'none' = provide translations) — BOTH OPTIONS SHARE ONE LABEL → click by input value via JS.
13. **Agreement (appStep=11)**: `#certificationName` (electronic signature) + `#acceptTerms` → `#stepContinueBtn` "Sign and Submit".
14. **Payment choice (appStep=12)**: `paymentChoice` value 1 (credit card).
15. **Payment (appStep=13)**: Stripe Elements (js.stripe.com/v3, live pk). `#orderTotal=US $279.00`. "An unexpected error occurred." appeared after a reload — fix: goto `showstep?appStep=12&applicationUUID=<uuid>` → Continue → fresh session, no error.

## Things that burned time (do differently next time)
- Save generated passwords to `~/.hermes/secrets/<name>.txt` (chmod 600) IMMEDIATELY — the form navigates away and the value is lost.
- gws piped output: always `2>/dev/null` (keyring line pollutes JSON).
- Don't trust `pages[-1]`; match by URL.
- After `form.requestSubmit`, the execution context dies — never chain a read after a submit in the same evaluate.

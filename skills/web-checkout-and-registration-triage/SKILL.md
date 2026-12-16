---
name: web-checkout-and-registration-triage
description: "Use when a site won't let the user buy or book."
version: 1.1.0
metadata:
  hermes:
    tags: [checkout, booking, tickets, forms, browser, triage]
    related_skills: [product-price-monitor, healthcare-provider-booking, ats-job-application-automation, web-search-stack]
---

# Web Checkout & Registration Triage

Reproduce a broken third-party purchase/booking/registration flow in a real browser, name the blocking control, and hand back the exact click path.

## When to Use

- "Where do I get tickets / buy this / register for this?" for an event, class, course, listing or appointment.
- "I click the button and can't buy" / "checkout won't go through" / "the form won't submit" on a site you do NOT own.
- Any third-party flow ending in a payment or a submitted form: ticketing and event platforms, booking widgets, signup/registration forms, paid onboarding.

Not for: Max's own sites (see `website-build-and-edit`), watching a price over time (`product-price-monitor`), job applications (the ATS/Ashby skills).

## Core Rule

**Reproduce the flow in a real browser before explaining anything.** The page the user pasted is marketing copy. The buy state — stock, price, quantity controls, and what the submit actually requires — lives in the DOM the page keeps hidden and in the page you reach after submitting. Advice built from the visible page alone is how you end up telling the user "the button is right there, works for me" while their purchase stays broken.

## Procedure

1. **Collect the artifact.** Use the URL the user pasted. Resolve short/promo links to the underlying event/occurrence first (see Blocker taxonomy) and read the occurrence DATE printed on the target page.
2. **Cheap static probe first, no browser needed:** `bash scripts/ticket-page-probe.sh <url>` reports the occurrence date/time, prices, schema availability, POST form action, hidden ids, select defaults, required inputs, submit controls, and any door/location wording. Everything not `display:none`-hidden is visible in the raw HTML.
3. **Drive the real flow** with the persistent browser CLI. Each call is a fresh interpreter, so keep every `eval` self-contained:
   ```bash
   browser-use --session <name> --json open "<url>"
   browser-use --session <name> --json eval "(() => { const b=document.getElementById('<toggle>'); const w=document.getElementById('<panel>'); const before=w&&getComputedStyle(w).display; b&&b.click(); return JSON.stringify({before, after:w&&getComputedStyle(w).display}); })()"
   browser-use --session <name> --json state          # element indices + labels
   browser-use --session <name> --json click <index>  # real click, not .click()
   ```
   Reuse ONE session name for the whole task; `--json` keeps output parseable.
4. **After every click ask what NEW control appeared** — that is the actual gate. Read `select` defaults, required inputs, and any `.alert/.error/.text-danger` text, and quote the message verbatim.
5. **Submit and read the next page.** Reaching the cart/checkout page is the proof the flow works: quote the line item and cart total, list the required fields, and check for payment markers (e.g. `js.stripe.com/v3/...` iframes, a "Pay Now" control). If you have not reached payment, call the flow unverified instead of guessing.
6. **Rule out an overlay before blaming a button:** `document.elementFromPoint(cx, cy)` at the control's center must return that control or a descendant. A fixed cookie/consent layer swallowing clicks is a real cause.
7. **Report the exact click path**: literal button labels in order, the literal on-screen message mapped to its cause, and what you verified vs. could not. Never enter card data — drive to the payment form and hand the last step to the user (there is usually no card in the vault).

## Blocker taxonomy (check in this order)

- **Zero-default quantity select.** A line-item `<select name="items[N].qty">` starts at 0; the follow-up submit answers with a soft in-place message (e.g. "Please make a selection to continue") and nothing navigates. It reads exactly like a dead button. Always set the quantity before submitting.
- **Toggle-then-submit (two-step).** "Get tickets"/"Buy" often only flips a hidden wrapper from `display:none` to `block`; the real submit is a second control inside the revealed panel. When the user says the button does nothing, check whether the wrapper's display changed — if it did, the click landed and the blocker is downstream.
- **Per-occurrence promo links go stale.** Organizer short links (`/<slug>`, `/promotions/<id>`) each resolve to ONE dated occurrence. An older post's link still renders a live-looking buy button over a past or closed sale. Resolve to the event id, read the date on the target page, and quote it before recommending the link.
- **Required terms checkbox + guest fields.** Checkout commonly needs first/last name, email and phone plus an explicit Terms & Conditions tick even with no account; the pay control is a silent no-op when one is empty.
- **Fee arithmetic.** Event pages often print a fee-inclusive price while the cart adds a separate order processing fee. Quote the cart total, not the page price.
- **Door vs online.** "At the door, space permitting" pricing lives in the organizer's promo copy, not on the ticket page, and is usually higher. Answer a door question from the promo copy.
- **Venue address: trust the platform, not directories.** Ticketing platforms print the venue street address in their own Location block; directory/map aggregators carry conflicting house numbers for the same named venue. Use the platform's block, and treat "exact location shared after registration" copy as marketing rather than a reason to tell the user the address is unknown.
- **Login/authorization gate upstream of the calendar or cart.** A flow that dead-ends at "Log in to schedule" / "Sign in to continue" is not broken — the account is issued by an earlier registration or purchase step, sometimes gated to a program or partner membership. Walk the flow anonymously as far as it goes, then report the prerequisite chain in order (register/pay → credentials issued → calendar) alongside everything the anonymous stretch did reveal: product or exam list, prices, delivery options, and the nearest venues/test centers. Never answer "no availability" without naming the step that unlocks it.
- **Shadow-DOM (JSF/JSP) controls ignore scripted values.** `state` renders these as `|SHADOW(open)|[index]<input id=...>`; setting `.value` and firing `.click()` from `eval` produces no server action and no error, while `input <index>` + `click <index>` works. Element indices are invalidated by every navigation (`Node with given id does not belong to the document`) — re-run `state` after each load instead of reusing an index from the previous page.

## Reporting

- Lead with the numbered click path the user can follow, using the literal labels they will see.
- Map the literal on-screen message to its cause ("that message means the quantity is still 0").
- Give the price as the cart total, and name the discount-code field when the page has one.
- When the flow is gated, lead with the prerequisite chain and the literal control labels, then hand over what the anonymous portion proved (prices, product/exam list, nearest locations with distances). "You need to create an account first" on its own throws away the reconnaissance you already did and reads as a dead end.
- Say plainly what you verified in a browser and what you did not (payment authorization, the user's own card, availability at their chosen time).
- Do not ask for a screenshot of something you can reproduce yourself; ask for the exact error text only when your reproduction does not reproduce their symptom.

## Verification

- [ ] Reached the cart/checkout page (or post-submit state) in a real browser
- [ ] Named the exact blocking control and the literal message it produces
- [ ] Occurrence date confirmed to be in the future
- [ ] Price quoted as the cart total, fee line accounted for
- [ ] Address (when relevant) taken from the platform's own Location block
- [ ] Payment step left to the user; nothing charged

## References

- `references/event-platform-checkout-quirks.md` — TicketStripe-verified page structure and failure signatures: hidden product panel, `#btn-addToCart`, `items[0].qty`, the qty-0 message, promo vs event URL shapes, cart-page required fields and Stripe markers.
- `scripts/ticket-page-probe.sh` — static probe for a ticket/event page (date, price, availability, form action, select defaults, required inputs, door/location wording).
- `references/proctored-exam-booking.md` — certification and licensure exams: the register-first-then-schedule chain, what Pearson VUE exposes anonymously (exam/price list, delivery models, test-center locator by postal code), the Claude/Anthropic certification specifics, and how to report when the seat calendar is gated.

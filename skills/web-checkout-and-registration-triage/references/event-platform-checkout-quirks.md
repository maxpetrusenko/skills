# Event / Ticket Platform Checkout Quirks (TicketStripe-verified)

Platform-specific shape behind `web-checkout-and-registration-triage`. The general rules live in SKILL.md; this file is the concrete DOM and the failure signatures.

## Page shape

- Event page URL: `ticketstripe.com/events/<id>`. Organizer short links (`ticketstripe.com/<slug>`) 302 to `ticketstripe.com/promotions/<id>`, and each promotion renders exactly ONE dated occurrence — a new promotion id is minted per week/event, so links from older posts go stale even though the page still looks live.
- The buy widget is present in the initial HTML but hidden: `<div id="product-portlet-wrapper" style="display: none">` with `<button id="product-list-btn">Get tickets</button>` above it. The toggle is wired in a `window.onload` handler, so a plain `curl` already shows the panel's contents without any clicking.
- Submit form: `POST https://ticketstripe.com/ticketOrder/addToCart` with hidden `eventId`, `promotionId`, `directTicketLinkId`. The line-item select is `items[0].qty`; the submit control is `#btn-addToCart` (value "Continue"), self-disabling `onsubmit`.
- Stock signal is `itemprop="availability"` → `schema.org/InStock`.
- Discount-code field sits on the event page, before Continue.

## Failure signatures

| Symptom | Cause |
|---|---|
| Panel opens, Continue does nothing | `items[0].qty` still 0 |
| In-place message "Please make a selection to continue" | the same — quantity never set |
| "Get tickets" appears dead | the `window.onload` toggle handler did not run (JS blocked); confirm with `state` whether the panel exists at all |
| Buy button renders but purchase refused | the promo/occurrence link resolves to a past date |
| "Pay Now" does nothing | a required field is empty — most often the Terms & Conditions checkbox |

## Cart / checkout page

`/ticketOrder/addToCart` (POST-rendered, title "Your cart"):

- Line item / `<qty> x <tier> <price>`, then `Subtotal`, `Fees`, `Total`. The event page's fee-inclusive price is NOT the total — a separate order processing fee (seen at $0.30) is added at cart. Quote the cart total.
- Guest checkout, no account needed. Required: `ticketFirstName`, `ticketLastName`, `email`, `phone`, plus a required `terms` checkbox.
- Payment renders Stripe elements (`js.stripe.com/v3/elements-*`, `payment-request-inner-google-pay-*`) with a `Pay Now` control — those iframes are the marker that the flow reaches a real payment step, and they are safe to report without touching card fields.

## Reading a venue address

Both the promotion page and the event page print a `Location` block with the venue street address (plus a `Get Directions` Google Maps link). Directory aggregators that mirror Foursquare-style data showed DIFFERENT house numbers for the same named venue. When the platform prints an address, that is the one to quote.

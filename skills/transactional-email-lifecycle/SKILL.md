---
name: transactional-email-lifecycle
description: Use when building or repairing a site's email system.
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [email, transactional, mailgun, stripe, compliance, deliverability, capture]
    related_skills: [domain-operations, website-build-and-edit, self-serve-booking-payments, messaging-delivery]
---

# Transactional email lifecycle (Max's web properties)

Applies to any site Max owns: unfollow-x.com, tantrastudio.app, miamicontactimprov.com,
maxpetrusenko.com, geo-analyzer.com, and the next one. Covers welcome/onboarding mail, billing mail
(receipts, dunning, cancellation), subscriber capture, unsubscribe compliance and the branded template
system that carries all of it. Provider mechanics, event tables and header syntax:
`references/provider-and-compliance-mechanics.md`; deciding which property gets it next, and what is shared
vs per-site: `references/multi-site-rollout.md`.

## Procedure

1. **Inventory the sending path before designing anything.** Which provider and which verified domain,
   which functions send today, what the current mail actually looks like (read the HTML, do not assume),
   and which of these events Stripe already mails on its own. Fixing a template before knowing the sender
   produces mail that renders but never arrives.
2. **Verify the SEND side first: domain, SPF/DKIM, inbound reply path.** Only then templates.
3. **Classify every message transactional vs marketing BEFORE writing copy** — the classification decides
   the footer, the headers, and whether it may be sent to someone who never opted in.
4. **One registry behind one frozen interface** — `renderEmail(id, data) -> {subject, html, text, preheader}`
   plus `sendEmail({to, templateId, data, headers})`, one file per template, every id listed in an exported
   array. Call sites import the registry, never inline HTML; a template that only exists inside a function
   is a template nobody can preview.
5. **Capture with double opt-in**: form -> row `pending` -> confirm mail -> click -> `subscribed` +
   `marketing_opt_in`. Buyers are transactional-only unless they tick a consent box.
6. **Ship previews with the code.** Render every template with sample data into standalone HTML files,
   screenshot each, and hand the user the paths. "Show me how it looks" is answered with artefacts, not
   with a description of the design.
7. **Prove delivery, not record presence.** One real send per template family to a Max-owned mailbox, with
   the provider's message id recorded, plus the inbound reply path exercised end to end. For INVITE and
   magic-link mail the RECIPIENT'S IDENTITY decides whether the send happens at all: an auth provider
   refuses to invite an address that already has a user, and the app then reports it honestly as
   `emailSent:false` with the reason ("A user with this email address has already been registered") instead
   of mailing a link. Split the proof across two addresses: exercise the EMAIL half with a plus-alias or
   fresh mailbox that has no account yet, and use the existing-login address for the SIGN-IN half. Check
   the provider's user table before predicting a send, and never call an invite path verified off an
   address that could not have received it.

## Always-on rules

- **Test what the verified domain actually ALLOWS before promising a From address.** Mailgun accepts
  `From: support@<apex>` while sending through the verified `mg.<apex>` subdomain: the return-path stays on
  `mg.<apex>` (SPF passes there), DKIM signs as `d=mg.<apex>` which aligns RELAXED with an `@<apex>` From,
  and DMARC passes — no apex verification and no DNS change needed. Do not assert this from theory in
  either direction: send one real message to a mailbox you own and read its `Authentication-Results`
  (recipe: `references/provider-and-compliance-mechanics.md`). A From the provider will not accept bounces
  at the API, and one that fails alignment lands in spam — only the delivered headers settle which case you
  have. Keep `Reply-To` on the apex support address either way, and use the SAME apex support address as
  the visible From once it is proven, so customers never see a `mg.`/`noreply@` sender.
- **Stripe already mails live customers** (receipts, failed payments, cancellation). Decide deliberately
  which side owns each event; a branded receipt plus Stripe's receipt is duplicate mail to a paying
  customer. Turning Stripe's copy off is a dashboard/human decision — surface it, do not fake it in code.
- **Transactional and marketing mail have structurally different footers.** Transactional: why-you-got-it
  line, support address, "manage subscription" link, and NO unsubscribe wording. Marketing: a one-click
  unsubscribe, plus RFC 8058 headers (`List-Unsubscribe`, `List-Unsubscribe-Post: List-Unsubscribe=One-Click`)
  whose endpoint accepts a bodyless POST and answers 200. Every list/marketing footer also carries a real
  physical postal address — one theme constant (`THEME.postalAddress`), rendered in the html AND the text
  part of every template so a new template cannot ship without it. When the user hands over a bare street
  line, resolve the locality (city/state/zip) with a lookup rather than a guess, then state the exact
  string you printed so a missing unit/suite is a one-line correction instead of a wrong legal line.
- **Unsubscribe tokens must be signed.** HMAC the lowercased address with a server-side key and compare in
  constant time; an unsigned `?email=` link lets anyone unsubscribe anyone.
- **Set the dedicated signing key BEFORE the first send, not after.** While the key is unset the tokens fall
  back to another provider secret, and swapping it in later silently invalidates every unsubscribe link
  already sitting in inboxes — one-click unsubscribe stops working on mail that has already shipped. Treat
  the fallback as a dev-only convenience and flag an unset key as a blocker on the first marketing send.
  Rotate by moving the out-going value into a `UNSUBSCRIBE_SIGNING_KEY_PREVIOUS` slot and verifying against
  BOTH keys (current first, constant-time per key): links already delivered keep working while they age out,
  and dropping the previous key is the deliberate act that retires them — a hard swap silently breaks
  one-click unsubscribe on every message already in an inbox.
- **Normalise header keys inside the sender, not at each call site.** Callers written by different hands do
  not agree on the provider's header prefix, so the sender (which owns provider knowledge) is the single
  place that maps a header name into the form the API accepts. Syntax: `references/provider-and-compliance-mechanics.md`.
- **Never silently resurrect a person who unsubscribed.** An upsert path must not flip
  `status='unsubscribed'` back on — only a fresh opt-in action may.
- **A payer must be able to cancel without emailing support.** Enumerate the customer-facing surfaces and
  verify each: the site's own dashboard action, and a Stripe billing-portal session when no portal UI
  exists. A FAQ that promises "cancel anytime" is a claim, not a surface.
- **Design contract for every template**: light mode only, 600px, table layout, inline CSS, no emoji, no
  purple/indigo gradients, no Arial-as-brand-face, email-safe font stack (webfonts do not load in most
  clients), a preheader, and a text part alongside the html.
- **Never mail a real customer from a dev loop.** Test sends go to a Max-owned mailbox only, and the
  message id is the proof. There is no un-send, and a subscriber who receives a template test is a
  customer-visible mistake.
- **Mail failure must never roll back business state.** Send inside try/catch after the license/DB work
  succeeds, and keep the webhook's status code independent of the mail result.
- **A payment or confirmation mail states the amount actually PAID, never the pre-discount list price.**
  `amount_subtotal` is pre-discount; `amount_total` is what the customer was charged. Reading the subtotal
  mailed a buyer "Amount paid $199.00" for a $49 promo-coded charge and stored the same wrong figure as
  revenue — a chargeback invitation. Read the paid total, fall back to the subtotal only when the provider
  has not totalled the session yet, and pin all three cases (discounted, 100%-off, missing total) in a test:
  the paid total is also the only value that correctly selects a "free (100% discount)" branch.
- **Verify a send in the provider's DELIVERY LOG, paged at the provider's maximum, and never off the
  endpoint's response.** A list call with the provider's default page size can return a page that stops
  short of today's sends (Resend's `?limit=30` did while `?limit=100` showed them), which reads exactly like
  "the mail never went out"; request the largest page and filter on the `created_at` you expect before
  concluding anything. This is also how to check the AUTH half of a purchase in the same place — a
  magic-link mail sent through the same SMTP appears in the same log as the confirmation. And when a send
  helper returns `{sent:false,error}` rather than throwing, a caller that ignores the returned result makes
  a failed purchase-confirmation invisible in BOTH the logs and the HTTP response: log the result at the
  call site, and treat the response as no evidence at all.

## Rolling it onto the next property

One registry, many sites: the interface, the sender wrapper, the store shape and the preview renderer port
unchanged, only the theme, the copy, the provider/domain and the event wiring are per-property (split table:
`references/multi-site-rollout.md`).

- **Audit the candidate before promising a rollout, and never clone on request alone.** Three questions,
  answered from that property's repo: does it take money (Stripe present = receipts/dunning/cancel are worth
  owning; no payments = no billing mail at all), what already sends mail and through which verified provider
  (existing one-off senders are the wiring points, an already-verified domain removes the DNS work), and does
  a list store exist (a table is buildable; a CSV of consented addresses is a starting point, not a store —
  no status, no unsubscribe state, no race safety).
- **Rank candidates by money-at-risk x proven audience**, using that property's own organic traffic as the
  evidence an audience exists. A property with no payments, no list and no traffic is not a target, and a
  client property Max does not market gets nothing.
- **Never fork templates per site.** A second copy of the template bodies is the maintenance trap the shared
  registry exists to prevent: port the interface, replace the theme constant block, rewrite the copy.
- **Finish one property before starting the next.** Two sites' lifecycle mail in flight at once means two
  unverified sending paths and two unproven reply paths at the same time.

## Pitfalls

1. Marketing copy sent through the transactional send path inherits no unsubscribe headers — give marketing
   its own header path rather than reusing the receipt sender.
2. A confirm/subscribe endpoint that reports "email already subscribed" for unknown addresses leaks list
   membership; answer identically for every valid-shaped address.
3. Adding a subscribe form without a store and an unsubscribe route is not capture — it is a form that
   eventually bounces. Ship capture, confirmation and unsubscribe in the same change.
4. Claiming the email system is done because the templates render. Done means: sent once for real, arrived
   in the inbox, reply path works, unsubscribe flips the row, and the previews were looked at.
5. Changing provider-visible sender or DNS while other mail flows through the same zone (SES records,
   another ESP) — merge SPF into ONE TXT record; two SPF records are a PermError and break all sending.
6. Reading a resolved promise as a send. A sender that answers `{ok: false, error}` instead of throwing makes
   any caller that merely `await`s it log "queued" and drop the message: subscribers sit at `pending`
   forever while the log claims the mail went out. Test the returned `ok` explicitly, take the fallback path
   only on a real `ok:false`, and keep the failing branch logged with the provider's error.
7. Handing the template registry pre-rendered `{subject, html, text}` where the frozen interface expects
   `{templateId, data}`. The registry refuses (see 6, invisibly) and the call site's own inline HTML quietly
   never runs. When one lane owns the renderer and another owns the call site, the call site is the one that
   must match the frozen shape — grep every call site for the interface before merging lanes.
8. Reaching for a header name the transport drops rather than the one the API reads — see the header-prefix
   rule above and the mechanics reference; the code looks right and the header is simply absent on arrival.
   A sender must also not treat "the API accepted the request" as "the header was set".
9. **Reporting a link-bearing mail as sent because the API answered 201.** The response body's `emailSent`
   field (plus its `note`/`error`) is the only verdict, and the reasons an invite/magic-link message does
   NOT go out are routine rather than errors: the address already has an identity in the auth provider, the
   provider's mailer/SMTP is unconfigured, or the app deliberately fell back to "copy this link instead". A
   caller that ignores the field sends the user to an inbox that will never receive anything; a tester that
   ignores it reports a broken product. Read the field and say which branch actually ran.
10. **A custom template route answering 200 is NOT the mail being wired.** With a self-hosted auth provider
   (GoTrue/Supabase Auth) the body that ships is chosen by a setting on the AUTH SERVICE, not by the app: the
   app can serve `…/api/…/templates/invite`, be byte-identical to the committed tree, and still be unreachable
   because the service's env has no `GOTRUE_MAILER_TEMPLATES_<KIND>` pointing at it — every invite meanwhile
   goes out in the provider's stock template. So when asked "where do the terms/fees actually show?", answer
   per SURFACE (the public explainer URL, the in-app panel and its onboarding gate, the invite mail) and read
   the auth service's own env (`printenv` inside that container, or its compose `.env`) before claiming the
   mail half works; grep the app repo for the variable name and expect ZERO hits, which is the tell. The fix
   is one env line plus a restart of that service — a restart that briefly breaks sign-ins, so state that cost
   and let the user green-light it rather than doing it silently. Same class as rule 9: route live ≠ mail
   wired, and only an actual rendered message proves the second one.

# Rolling the lifecycle onto the next property

Depth layer for `transactional-email-lifecycle`. The registry, the sender wrapper and the subscriber store
are portable; the decision to port them is not automatic. Audit, rank, then sequence one at a time.

## Candidate audit (before promising anything)

Read the candidate's own repo and answer three questions. The answers decide full deployment, light
deployment, or nothing:

| Question | Where to look | What it decides |
|---|---|---|
| Does it take money? | provider SDK imports/keys under the app dir, a `checkout`/`webhook`/`billing` route | Payments = receipts, dunning, cancellation and reactivation are worth owning. No payments = no billing mail at all |
| What already sends mail, and through which provider? | `resend`/`mailgun`/`nodemailer`/`sendgrid` imports, one-off `sendReport`/`sendConfirmation`-style senders, which domains are verified with that provider | One-off senders are the wiring points for a registry; an already-verified domain removes the DNS and deliverability work |
| Is there a list, and where does it live? | a subscribers table, or a CSV (`emails.csv`, `email,consent,source,ts`) | A table = build on it. A CSV is a starting point, not a store: no status column, no unsubscribe state, no race safety, so a real capture table is part of the work |

Rank candidates by (money at risk) x (audience already proven). The cheapest proof an audience exists is the
property's own organic traffic from Search Console — pull it rather than assuming. A property with no
payments, no list and no traffic is not a rollout target; a client property Max does not run the marketing
for is not one at all.

## Shared vs per-property

Shared, ported unchanged:

- the frozen registry interface and the one-file-per-template layout
- the sender wrapper: From normalization, the `h:` header mapping, the `ok`-based result contract
- the subscriber store shape, signed unsubscribe tokens with the previous-key rotation slot, and the
  one-click unsubscribe endpoint
- the preview renderer, so every property can be answered with rendered artefacts

Per-property, and this is the actual work:

- theme constants (palette, wordmark, postal address) and template copy in that property's voice
- sending domain plus provider choice, and which provider the domain is already verified on (a property may
  sit on a different provider than the first site — check the verified list, do not assume)
- event wiring: which of the property's own events (signup, payment, booking, contact form) fire which
  template, and which of those the payment provider already mails on its own

Never fork the template bodies per site: a second copy of twelve templates is exactly the maintenance trap
the shared registry exists to prevent. Port the interface, replace the theme block, rewrite the copy.

## Sequencing

One property at a time, each finished to the same definition of done as the first: sent once for real,
arrived in an inbox, reply path exercised, unsubscribe flips the row, previews looked at. Two sites'
lifecycle mail in flight at once means two unverified sending paths simultaneously.

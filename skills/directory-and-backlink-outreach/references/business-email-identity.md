# Email identity for business outreach

Never let a personal mailbox appear on a business thread. Verified the hard way on 2026-09-14.

## Gmail rewrites the From header

Sending business mail through a personal Gmail account with a business `From:` header does not work:
Gmail (and the Gmail API) rewrite it to the authenticated account. A message composed as
`From: Miami Contact Improv <hello@miamicontactimprov.com>` was delivered to recipients as
`From: Max Petrusenko <max.petrusenko@gmail.com>`. So the recipient sees the personal name and address
regardless of what you put in the header.

## Use Resend, from the business domain, always

Send business outreach through Resend authenticated on the brand domain, with:
- `from`: `"<Business Name> <hello@businessdomain.com>"`
- `reply_to`: the same business address
- `to`: the recipient's own business address
- **no Cc to any personal mailbox** - this was the actual violation; a Cc leaks the address just as badly as a bad From.

Verify every send by re-reading it from the provider, not by trusting the API's 200:
`GET https://api.resend.com/emails/<id>` and confirm `from`, `reply_to`, `to` and `last_event`
(`delivered`). The subject/body is not proof of identity; the headers are.

## Adding a new sending domain (about 10 minutes)

1. `POST https://api.resend.com/domains {"name": "<domain>"}` -> returns an id and the records.
2. Add them in Cloudflare: `resend._domainkey` TXT, `send` MX (priority 10,
   `feedback-smtp.us-east-1.amazonses.com`), `send` TXT (`v=spf1 include:amazonses.com ~all`), and the
   `rsend` CNAME. All of these live on subdomains, so an existing root MX and its forwarding are untouched.
3. `POST https://api.resend.com/domains/<id>/verify`, then poll `GET /domains/<id>` until `status=verified`
   (about 45s). Check live DNS with `dig +short TXT/MX/CNAME`, not just the dashboard.

## Turning on inbound (business mail must not land in a personal inbox)

1. Enable receiving: `PATCH /domains/<id>` with `{"capabilities":{"receiving":"enabled"}}`. Do this BEFORE
   the MX exists - it is harmless then, whereas MX-first risks bounced mail.
2. Root MX becomes one record, priority 10, `inbound-smtp.us-east-1.amazonaws.com`. A working Resend-receiving
   domain is the reference for what this should look like; check one you already own.
3. `POST /domains/<id>/verify`, poll until `status=verified`, and confirm the root MX record itself reads
   `verified` - `sending: enabled` never implies inbound works.
4. Prove it two ways: mail the business address and confirm it appears at `GET /emails/receiving`, AND
   confirm the same message is ABSENT from any personal mailbox. Absence is the actual requirement.

### The Cloudflare Email Routing guard (code 890190)

While Email Routing owns the zone, EVERY MX change is refused -
`"This zone is managed by Email Routing. Disable Email Routing to add/modify MX records."` - including
DELETEs of the routing records themselves. So:

1. Disable Email Routing first. A DNS-scoped token cannot: `/zones/<id>/email/routing/rules` returns
   `Authentication error` (code 10000) even for tokens that pass `/user/tokens/verify`. The legacy **Global
   API key** (`X-Auth-Email` + `X-Auth-Key`) has full account scope and does work:
   `POST /zones/<id>/email/routing/disable` -> then swap the MX -> re-verify.
2. Save the routing rules and MX records BEFORE disabling, so the cutover is reversible.

### Never bulk-delete MX records

A "delete every MX in the zone" cleanup also removed the Resend `send` subdomain MX - the Return-Path and
bounce handler for outbound mail. Sending kept working but had no bounce path until it was restored and the
domain re-verified. Delete by exact record id or name, never by type alone, and re-verify after any MX
surgery.

### Tell the owner what they lose

Cutting inbound over to a receiving API means business mail stops appearing in whatever inbox it used to
forward to. Say that plainly and offer a watcher lane rather than assuming someone will notice replies.

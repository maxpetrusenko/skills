# Inbound mail on a Cloudflare zone: "emails bounce / undeliverable" repair

## Symptom

Customers report that mail to a published address (e.g. `support@<domain>`) bounces as
undeliverable, or support messages "disappear". The site's own contact form still works, which
makes the address look like it "worked before".

## Diagnose in this order (everything here is checkable, don't guess)

1. `dig +short MX <domain>` — **no apex MX = every address at the apex is undeliverable.**
   MX on subdomains (`mg.`, `mail.`) is unrelated: Mailgun/SES put MX there for their own
   sending + feedback paths, and it does NOT make `@apex` mail deliverable.
2. `dig +short TXT <domain>` + `_dmarc` — note SPF/sending providers before changing anything.
3. Cloudflare API (needs a token or the global key + email):
   - `GET /zones?name=<domain>` → zone id (zone must be on this account).
   - `GET /zones/{zone}/dns_records?per_page=100` → truth for what actually exists.
   - `GET /zones/{zone}/email/routing` → `enabled` / `status` (`unconfigured` vs `ready`).
   - `GET /zones/{zone}/email/routing/rules` and `/rules/catch_all`.
   - `GET /zones/{zone}/email/routing/dns` → the exact MX + DKIM records CF wants.
   - `GET /accounts/{acct}/email/routing/addresses` → which destinations are already verified
     (account-level, shared across zones — check before sending a new verification mail).
   - `GET /accounts/{acct}/audit_logs?zone.name=<domain>&per_page=100&direction=desc` → DNS
     history. Answers "did it work before?": if no MX create/delete ever appears for the apex,
     inbound at the apex **never** worked; the "it worked before" was the site's contact form
     (Mailgun/Resend → Gmail), which is a different path.
   - Cloudflare never had `route1/2/3.mx.cloudflare.net` on the apex → check the zone's own
     audit log instead of trusting the user's memory.

## Fix (mirror a zone that already works)

1. Read a working zone's records first (`GET /zones?name=<working-domain>` → MX + apex TXT) and
   copy its shape: MX `route1/2/3.mx.cloudflare.net` at the apex.
2. Create the MX records with `POST /zones/{zone}/dns_records`.
3. **Merge SPF into ONE record.** If the apex already has `v=spf1 include:amazonses.com ~all`,
   do NOT let Email Routing add a second SPF TXT — two SPF records = PermError and it breaks
   sending. `PATCH /zones/{zone}/dns_records/{id}` to
   `v=spf1 include:_spf.mx.cloudflare.net include:<existing> ~all`.
4. Add the `cf2024-1._domainkey.<domain>` TXT from `GET /email/routing/dns` (harmless, mirrored).
5. `POST /zones/{zone}/email/routing/rules` with
   `{"matchers":[{"type":"literal","field":"to","value":"support@<domain>"}],
     "actions":[{"type":"forward","value":["<gmail>"]}],"enabled":true,"priority":0}`.
6. **`POST /zones/{zone}/email/routing/enable`** — this is the step that matters.
   `PATCH /zones/{zone}/email/routing {"enabled":true}` returns 200 but is a no-op that leaves
   `status: unconfigured`; after the POST the same GET shows `enabled: true, status: ready`.
   (A working zone can still report `enabled:false` — that flag alone is not proof of anything.)
7. Verify DNS propagated with `dig @1.1.1.1`. CF normalises the MX priorities at enable time
   (e.g. 56/3/6) — the numbers you posted are not what resolves; that is fine.

## Prove delivery (do not stop at "records exist")

- Send from a **different** mailbox than the destination: Mailgun
  `POST /v3/<sending-domain>/messages` → then read
  `GET /v3/<sending-domain>/events?message-id=<id>`; the `delivered` event names
  `mx-host: routeN.mx.cloudflare.net` and code 250 → the apex accepts mail.
- Then confirm arrival in Gmail via header, not subject alone:
  `Delivered-To: <gmail>` + `Return-Path: <cfbounces+ndrdrop@<domain>>` + `X-Forwarded-To: <gmail>`.
- **Gmail self-send trap:** sending from the destination Gmail to the forwarded address returns
  a copy with the *same Message-ID*, which Gmail dedupes — the test looks like a failure when
  the forwarding actually worked. Always test with an external sender.

## Reply-path gap that hides behind a working contact form

A Mailgun/Resend contact form that sends from `support@mg.<domain>` makes the *notification*
land, but the customer-facing confirmation says "just reply to this email" — and replies to
`support@mg.<domain>` are a black hole unless an inbound route exists. Check
`GET /v3/routes` (total_count 0 = nothing routes) and add one:

```bash
curl -s --user "api:$MAILGUN_KEY" https://api.mailgun.net/v3/routes \
  -F priority=0 -F description='support@mg.<domain> -> Gmail' \
  -F 'expression=match_recipient("support@mg.<domain>")' \
  -F 'action=forward("<gmail>")' -F 'action=store()'
```

Repeat `-F action=` per action; passing a JSON list as one field returns
`invalid action '[...]'`. Read the route list back to confirm.

## Outbound: replying as the brand address when there is no mailbox

Inbound routing and outbound sending are separate problems. Fixing the apex MX does not create a
sender: nothing can send *from* `support@<apex>` until some provider holds the apex as a verified
sending domain.

1. Enumerate what can actually send (a provider only sends from its own verified domain — there
   is no arbitrary `From:`): Mailgun `GET /v3/domains`, Resend `GET /domains` (status per domain).
2. Default working shape when only `mg.<domain>` is verified:
   - `From: <Brand> Support <support@mg.<domain>>`
   - `h:Reply-To: support@<apex>` so the customer's reply travels the inbound route from above
     instead of the sending subdomain.
   Send via the provider API, then prove it with the provider's events: `delivered`, code 250,
   `mx-host gmail-smtp-in.l.google.com`. State whether you proved acceptance or delivery.
3. Sending *as* `support@<apex>` requires adding the apex as a sending domain (its DKIM/SPF
   records, merged into the single SPF record) or using a provider that already verifies it —
   check step 1 rather than assuming.
4. Gmail "send as" is not a fallback you can rely on: `users.settings.sendAs.create` can return
   403 insufficient scopes even when `sendAs.list` works. Report that path as unavailable in this
   setup and send via step 2 instead of stalling the reply.

## Gotchas

- Credential lookup: Cloudflare keys live in Doppler `api_keys` (`CLOUDFARE_API_KEY_GLOBAL` +
  `CLOUDFLARE_EMAIL` for full account access; per-project `*_CF_API_TOKEN` values are usually
  DNS-scoped and 403 on `/email/routing`). Fetch values with the local Doppler token over
  `api.doppler.com` (the CLI can fail on some hosts). Never echo the values.
- Send a normal `User-Agent` on provider API calls made with stdlib clients: Cloudflare-fronted
  APIs (e.g. `api.resend.com`) answer 1010 to default library/user-less UAs, which reads like a
  bad key.
- Snapshot the zone's records to a file before editing, so a rollback is one call away.
- Adding apex MX changes where **all** `@apex` mail goes: the zone's catch-all rule (often
  `drop`, disabled) governs everything else. Keep the new rule literal-scoped to the address
  that is actually published.

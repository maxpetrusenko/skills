# Retiring a brand hostname (Zero-Trace) for the Tantra app

Topical depth for when Max says "we don't use <host>, delete that archive" or the app's brand host must be removed.

## Brand / Zero-Trace invariant

The Tantra brand is ANONYMOUS and must NEVER resolve on a `maxpetrusenko.com` host.
- Canonical app brand host = `app.tantrastudio.app` (single host; Coolify app uuid `dj6dgxzvwuyn7e43shdtbu4m`).
- The old studio subdomain was a second binding, retired 2026-09-11 (NXDOMAIN). It appears in docs/brain only as a historical record, never a live surface.
- KEEP `supabase.maxpetrusenko.com` (self-hosted Supabase auth backend = NOT brand; stripping it breaks auth).
- `studio@maxpetrusenko.com` is the SMTP mail identity, not a resolving brand host — leave it.
- Public brand contact email = `hello@tantrastudio.app` (Resend sender `RESEND_FROM_EMAIL` AND studio notify recipient `STUDIO_NOTIFY_EMAIL`). It is genuinely receivable, not send-only: `dig +short MX tantrastudio.app` -> `inbound-smtp.us-east-1.amazonaws.com` (Resend receiving). **Receivable is not the same as readable in an inbox — there is NO mailbox behind it and NOTHING forwards to Gmail.** Inbound stops in the Resend receiving API until something reads it, so "I didn't get an email" at this brand means nothing forwards; read it with `python3 ~/.hermes/scripts/brand_inbox.py [--action|--new|--read <id>]` instead of looking in a mail client. The scheduled `business-inbox-watch` cron only reports NEW mail (it dedupes against `~/.hermes/state/business-inbox/seen.json`), so its silence is "no new mail", never "no mail". Full recipe + the auto-forward alternative: skill `directory-and-backlink-outreach` -> `references/brand-mailbox-receiving.md`. Never hand a `maxpetrusenko.com` address to a customer as brand contact.

## Authoritative state + mandatory backup

Production app state (clients, enrollments, course progress) lives in the Supabase `tantra_state` table (id=`production`), NOT `data/tantra-store.json`. Before ANY domain/deploy/destructive change, snapshot it from the box and verify it parses:

```bash
ssh max-vps 'sudo docker exec supabase-db psql -U postgres -d postgres -t -A -c "select body from tantra_state where id='production';"' > backups/tantra_state_production_<ts>.json
python3 -c "import json;d=json.load(open('<file>'));print('ok',len(d.get('enrollments',[])),len(d.get('clients',[])),len(d.get('practitioners',[])))"
```

Also copy `data/tantra-store.json` to `backups/` (local fallback, partial). Right host for these is the `backups/` dir of the TantraStudio repo (git-ignored; never commit client data).

## Sequence for "delete that archive"

1. **Back up authoritative state** (above) — non-negotiable first step.
2. **De-archive the persisted traces** (automatable, safe): edit the brain page `brain/shared/projects/tantra-studio.md` (Live surfaces + a dated decision-log entry), `docs/DEPLOYMENT.md`, `site/DEPLOY-AND-REDIRECTS.md`, and the `course-video-deploy.md` skill ref so they say the host is RETIRED, not LIVE. Search for the host string across docs/site/brain to catch every reference.
3. **Verify the host is truly gone** before reporting success: `dig +short <host>` returns nothing AND `curl -sI https://<host>` does not resolve.

## The live unbind is credential-gated — never fake it

The live DNS record + Coolify fqdn removal is NOT automatable from this box:
- Coolify app PATCH rejects `fqdn` (domain removal is dashboard-only).
- The wrangler OAuth token is account/workers scoped — NO `dns_records:edit` / zone scope. `wrangler whoami` shows scopes; no Cloudflare zone token exists in Doppler.
- So the real delete needs a Cloudflare zone token for the `maxpetrusenko.com` zone, or one dashboard action (Coolify -> app -> remove the old studio domain; then delete the DNS A record in Cloudflare).

Rule: stripping the host from docs/brain does NOT delete the live record. Report the de-archive done + the exact credential/dashboard step for the live unbind rather than claiming the host is offline. Verify `dig`/`curl` before declaring closed.

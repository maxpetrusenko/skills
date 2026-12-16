# Domain availability, redemption, and registrar TLD support — 2026-08-06

Session detail for the tantra.studio relaunch: the planned exact-match domain
was NOT actually available, discovered via RDAP. What to check and how.

## RDAP availability check (authoritative)

Raw `whois <domain>` on new gTLDs (.studio, .love, etc.) returns the TLD
registry object (IANA/Identity Digital info), NOT a per-domain record — it
reads like "available" even for registered/expired names. This caused a false
"verified available" claim that survived into the plan.

Use RDAP instead:

```bash
# Identity Digital TLDs (.studio, .love, .energy, ...):
curl -s -o /dev/null -w "%{http_code}\n" -m 15 \
  "https://rdap.identitydigital.services/rdap/domain/<name>"
# 404 = unregistered/available; 200 = registered (parse status + events)

# Verisign TLDs (.com, .net):
curl -s -o /dev/null -w "%{http_code}\n" -m 15 \
  "https://rdap.verisign.com/com/v1/domain/<name>"
```

Batch availability sweep pattern:

```bash
for d in a.studio b.studio c.studio; do
  code=$(curl -s -o /dev/null -w "%{http_code}" -m 15 "https://rdap.identitydigital.services/rdap/domain/$d")
  [ "$code" = "404" ] && echo "$d AVAILABLE" || echo "$d $code (taken)"
done
```

## Interpreting a 200 RDAP response

```bash
curl -s -m 20 "https://rdap.identitydigital.services/rdap/domain/tantra.studio" | \
  python3 -c "import json,sys; d=json.load(sys.stdin); print('status:', d.get('status')); print('events:', json.dumps(d.get('events',[]), indent=1)); print('registrar:', [e.get('roles') for e in d.get('entities',[])])"
```

Key fields:
- `status: ['redemption period']` — domain EXPIRED and is in the post-expiry
  redemption window. Registrant can still restore for ~30 days. After that:
  pending delete (~5 days) then drop — OR it gets pulled into a registry
  auction (Identity Digital expiring names often go to NameJet).
- `events` — `registration` / `expiration` dates tell you the exact lifecycle.
  tantra.studio: registered 2025-05-24, expired 2026-05-24, last-changed
  2026-07-07 (≈ when redemption began) → drop expected ~2026-08-11.
- `nameservers: ['ns1.afternic.com', ...]` — was listed for sale on
  GoDaddy/Afternic marketplace (may be stale after expiry).

## Registrar TLD support verification (Cloudflare)

Do NOT trust memory or old docs for "registrar X supports TLD Y". Verified
2026-08-06: Cloudflare Registrar DOES support .studio, despite the earlier
note claiming otherwise.

- Official page (JS-rendered, but TLD names appear in plain HTML cells):
  `curl -sL https://www.cloudflare.com/tld-policies/` then
  `grep -oE '>[a-z]+</p>'` and look for the TLD. .studio present (registry:
  Identity Digital).
- Fallback: GitHub raw docs
  `https://raw.githubusercontent.com/cloudflare/cloudflare-docs/production/src/content/docs/registrar/top-level-domains/index.mdx`
  (branch is `production`, not `main`).

## Post-registration bind pattern (Cloudflare-native)

Registering in Cloudflare Registrar = domain born in CF → no NS migration,
bind to Pages is instant (vs external registrar requiring NS swap + DNS
propagation). Script shape (`site/bind-tantradomain.sh` in tantraStudio):

1. Verify zone resolves (allow 1–5 min after registration).
2. Bind custom domain: CF dashboard Workers & Pages → project → Custom
   domains → add; or CF API
   `PUT /accounts/{acct}/pages/projects/{proj}/domains/{domain}`.
3. Swap canonicals/sitemap/llms/robots refs from `*.pages.dev` → new domain
   (single sed over all html + sitemap + llms.txt + robots.txt).
4. Redeploy Pages project.
5. Verify `curl -I https://<domain>/` → 200 and canonical tags updated.
6. GSC: verify new domain, submit sitemap, URL Inspect key pages.

## Verified-available alternatives (as of 2026-08-06)

- energywork.studio, presence-atelier.studio, tantrastudio.studio,
  tantra.love, tantra-studio.com, presence-atelier.com — all 404 (available).
- bodywork.com / energy.com / presence.com / somatic.com / healing.com /
  dance.com — all taken (no-hyphen .com keyword slots are gone).

# Domain availability + TLD support probes (Cloudflare Pages static sites)

Use this when a new public site needs a fresh indexed domain and the goal is a
single, low-cost verification path before purchase. Distinct from
`cloudflare-pages-manual-deploy-and-verification.md`, which covers publishing;
this one covers picking the name and TLD.

## Quick availability probe (works from most agent IPs)

```bash
for d in example.com example.studio example.app; do
  ns=$(dig +short NS "$d" 2>/dev/null | head -1)
  if [ -n "$ns" ]; then echo "$d: TAKEN ($ns)"; else echo "$d: available"; fi
done
```

Empty NS = likely available. Any NS record = registered.

`whois` and RDAP both have failure modes from agent IPs:

- `whois <tld>` for the root TLD returns the IANA entry — `domain: STUDIO`,
  `status: ACTIVE` — which is the TLD itself, not the SLD. This is misleading;
  check NS records instead.
- `curl https://rdap.org/domain/<domain>` silently fails on many agent IPs
  without surfacing an error. Use NS records as the primary signal.

For known-parked SLDs, cross-check the NS provider:

| NS pattern | Meaning |
|---|---|
| `dns1.registrar-servers.com` etc. | Namecheap parking — possibly ownable via backorder |
| `ns*.afternic.com` | Afternic for-sale park — premium, NOT safely registrable |
| `ns*.namebrightdns.com` | NameBright park |
| `dns-parking.com` hosts | Various parking marketplaces |

If Afternic / NameBright parking shows up, the domain is registered. Expect a
premium price (often $hundreds–$thousands); do not recommend it as the default
path unless the user has specifically asked to negotiate.

## Cloudflare Registrar TLD support — verify the live list before promising

Cloudflare Registrar at-cost pricing is appealing, but support varies by TLD
and changes over time. Verified 2026-08-06 (this supersedes older notes that
said `.studio` was unsupported):

- `.studio` — SUPPORTED. Listed on the official
  `https://www.cloudflare.com/tld-policies/` page; registry Identity Digital.
- `.app` — SUPPORTED. Dedicated buy-app-domains page exists; ~$9–14/yr at
  cost, HTTPS-forced (fine for Pages).
- `.ai`, `.dev`, `.uk` — separate handling; verify before promising.

The reliable check is the official TLD policies page (grep for the TLD as a
standalone cell; the JS-rendered docs page `top-level-domains/` may not grep
cleanly — use `curl -sL https://www.cloudflare.com/tld-policies/` and search
the raw HTML). CF keeps the `domains.cloudflare.com/tlds` public UI in sync.

Fallback pattern when the target TLD genuinely isn't supported: register at
Porkbun / Namecheap / NameSilo (all support `.studio`, ~$20–35/yr), then point
NS to Cloudflare DNS (free) so the rest of the CF Pages / Coolify stack still
works. The registrar and the DNS provider can be different services — only
the NS records and the registrar lock matter.

## Cloudflare Pages project with a custom external-registered domain

When the domain is registered externally and CF is just DNS/Pages, the binding
looks like this:

1. External registrar holds the domain; set custom NS to Cloudflare's
   assigned nameservers (`<account>.ns.cloudflare.com` — shown in the zone
   setup).
2. CF DNS zone for the new domain (free).
3. CF Pages project → Custom domains → add `example.studio` (and `www.` if
   desired). CF auto-issues the cert.
4. Verify with `curl -I https://example.studio/` — expect 200 with CF headers
   (`server: cloudflare`).

For multi-domain Pages projects where the Pages project is also serving a
legacy domain, redirect the legacy host via Page Rules or via the old
project's `_redirects` file before adding the new domain — do not change the
primary fqdn on the project until redirects are in place, or existing client
links break.

## Reference: tantra.studio (2026-08-05)

- Domain: `tantra.studio` chosen over `presence-atelier.com`, etc. after
  confirming `presenceatelier.com` (no hyphen) was already registered
  (Namecheap, Jun 2025, privacy-guarded — possibly Max's parked holding).
  `bodywork.studio` was TAKEN (Afternic park, likely premium for-sale) so it
  was kept out of the shortlist until a rebrand decision is made.
- Brand: Presence Atelier. Posture: GLOBAL / by-request, no FL/Bali local
  signals. Wyoming LLC chosen for umbrella + referral LLC (no state income
  tax, fast filing, member-managed, privacy).
- Site structure: 10 HTML pages (home / approach / modalities / research /
  referral / faq / about / inquiry / privacy / 404) + `robots.txt`,
  `sitemap.xml`, `llms.txt`. New WhatsApp number `+1 (954) 275 9666` hard-coded
  in the footer of every page and the inquiry + referral CTAs.
- Old-number redirect map at `tantraStudio/site/rebrand-map.js` —
  single-source-of-truth JS module exporting old/new constants. Reuse the
  pattern for any contact or domain move.

## Pitfalls

- Don't trust a single `whois` line. Always cross-check NS records.
- Don't promise "Cloudflare Registrar" for every TLD. Verify the supported
  set first; fall back to Porkbun / Namecheap / NameSilo if needed.
- Don't change the primary fqdn on a Pages project before redirects exist on
  the old domain. Existing client links break instantly.
- Don't recommend a parked SLD as a fallback without flagging the
  premium/for-sale signal. Afternic + NameBright NS records mean the domain
  is not safely registrable at standard rates.
- Don't assume `dig` is in PATH everywhere — verify with `command -v dig` or
  fall back to `getent hosts <domain>` (less reliable for NS specifically).

## Verification commands

```bash
# 1. NS-based availability scan
dig +short NS <domain>

# 2. Confirm Cloudflare Registrar supports target TLD
curl -sL "https://developers.cloudflare.com/registrar/top-level-domains/" \
  | grep -oE "\.(studio|com|net|org|io|co|app|dev|ai|me|us)\b" | sort -u

# 3. Confirm Cloudflare DNS zone is live and Pages is bound
dig +short <domain> A
curl -sI "https://<domain>/" | head -3

# 4. Confirm redirect from old domain
curl -sI "https://<old-domain>/<old-path>" | grep -iE "HTTP|location"
```
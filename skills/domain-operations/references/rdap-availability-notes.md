# RDAP Availability Notes — endpoints, statuses, worked example

## Why not bare whois

On many modern TLDs (.studio, .love, .app, and friends), a bare `whois <domain>`
query returns the IANA/registry-level record (TLD operator, registry nameservers)
for BOTH available and taken names. It looks like a valid record → easy to misread
as "the domain exists" or "available". Real incident (2026-08-06): HANDOFF doc
claimed `tantra.studio` was "verified available"; the original check had used
bare whois. RDAP showed `redemption period` — the domain was taken, expired
2026-05-24, never renewed.

**Rule: availability/state claims must come from RDAP, never bare whois.**

## Registry RDAP endpoints (by TLD family)

| Family | Endpoint | TLDs |
|---|---|---|
| Identity Digital | `https://rdap.identitydigital.services/rdap/domain/<name>` | .studio, .love, .energy, .buzz, .guru, .rest, ... |
| Google | `https://rdap.nic.google/rdap/domain/<name>` | .app, .dev, .page, .new |
| Verisign | `https://rdap.verisign.com/com/v1/domain/<name>` (or /net/) | .com, .net |
| Bootstrap | `https://rdap.org/domain/<name>` | any TLD (follows IANA bootstrap) |

Probe: HTTP 404 = available. HTTP 200 + JSON = registered/taken.

## Parsing a 200 response

Useful fields:
- `status`: array of registry status codes — the FIRST is usually the headline
  (`redemption period`, `pending delete`, `client transfer prohibited`, `active`, ...).
- `events[]`: `registration`, `expiration`, `last changed`, `last update of RDAP database`.
- `entities[]` → `roles: ["registrar"]` → vcardArray `fn` = registrar name.
- `nameservers[]` → `ldhName` — NS pointing at afternic/dan = was listed for sale.

## Status semantics

- **`redemption period`** — expired, previous owner can still restore (~30 days),
  then pending delete (5 days) → drop. NOT purchasable as a normal registration.
  Check whether the registrar (e.g. Sav.com) runs its own expired auction, or
  whether the registry routes to NameJet/DropCatch.
- **`pending delete`** — drops within ~5 days; backorder or race.
- **`client transfer prohibited` / `client delete prohibited`** — actively held.
- Timeline math: expiration + ~45d auto-renew grace → redemption (30d) →
  pending delete (5d) → drop. `last changed` often marks entry into redemption.

## Worked example (2026-08-06)

```
tantra.studio → 200, status: ["redemption period"]
  events: registration 2025-05-24, expiration 2026-05-24, last changed 2026-07-07
  registrar: Sav.com, LLC
  nameservers: ns1.afternic.com / ns2.afternic.com
```
Interpretation: 1-year registration that lapsed; listed on Afternic at some point;
now in redemption since ~Jul 7; drop expected ~Aug 11 (or auction).

## Cloudflare Registrar TLD support — verification recipe

1. `https://www.cloudflare.com/tld-policies/` — parse cells:
   `<p class="f2 fw4 ma0 lh-copy">tld</p>` inside rows
   `<div class="... col-lg-3 col-md-3 col-2">`. Only these exact cells are TLDs;
   com/net/dev appear in a different (featured) section and won't match the cell
   pattern — do NOT conclude "unsupported" from a grep miss on com/net.
2. Docs repo (source of truth): `cloudflare/cloudflare-docs`, branch `production`,
   file `src/content/docs/registrar/top-level-domains/index.mdx` (points to
   tld-policies as the canonical list).
3. TLD-specific buy pages: `https://www.cloudflare.com/products/registrar/buy-<tld>-domains/`
   (e.g. buy-app-domains exists → .app supported).

Verified 2026-08-06: `.studio` (Identity Digital) and `.app` (Google) both
supported at-cost in Cloudflare Registrar. This corrects an earlier stale note
in tantraStudio docs claiming "CF Registrar does NOT support .studio".

## Marketplaces are bot-walled

NameJet, DropCatch, Sav.com auctions, Afternic, Dynadot, domains.cloudflare.com
all sit behind Cloudflare challenges for headless curl/browser. Use RDAP for
registry state, then use the browser/backorder UI (or a human) for actual
bidding/checkout. Registrar API pricing calls (Porkbun, Namecheap) need API keys.

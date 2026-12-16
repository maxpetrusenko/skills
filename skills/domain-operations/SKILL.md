---
name: domain-operations
description: "Use when checking domain availability, DNS records, or inbound mail. RDAP availability, Cloudflare zone/DNS edits, and why mail to a published address bounces."
version: 1.2.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [domains, rdap, dns, registrar, cloudflare, availability, redemption, seo, mx, email-routing, inbound-mail]
    related_skills: [public-web-property-ops, domain-name-brainstormer, web-search-stack]
---

# Domain Operations

## Overview

Covers the mechanics of verifying a domain before you (or Max) spend money on it: availability, registration/expiry state, redemption/drop timing, registrar TLD support, and registrar pricing. The core rule: **RDAP is authoritative, bare `whois` is a trap on modern TLDs.**

## When to Use

- Max asks "is X available?" or "which domain should I register?"
- A plan/doc claims "verified available" — re-verify with RDAP before acting on it.
- You need to know whether a domain will drop (and when), or whether it will go to auction.
- You need to know whether a registrar (especially Cloudflare Registrar) supports a given TLD.
- You need to know why mail to a published address on the domain bounces, or set up/repair
  inbound forwarding (Cloudflare Email Routing, Mailgun routes) on a zone you own.

## Operating Posture

- **Never trust a prior session's "available" claim without re-checking RDAP.** Real incident (2026-08-06): a HANDOFF doc claimed tantra.studio was "verified available"; RDAP showed `redemption period` — the original check had used bare whois, which returns only IANA/TLD registry info on many modern TLDs. Always re-verify live.
- **404 = available.** A registry RDAP endpoint returns HTTP 404 for unregistered domains; 200 with a body means registered/taken.
- Name the exact domain, exact TLD, and what decision the answer feeds (register now / backorder / choose alternative).
- Separate three layers: (a) registry state (RDAP), (b) registrar support (official policies page or docs), (c) actual checkout price (registrar UI/API).

## Standard Workflow

### 1. Check availability with RDAP (the only reliable way)

Use the registry's RDAP endpoint per TLD:

```bash
# Identity Digital registries (.studio, .love, .energy, .buzz, ...)
curl -s -o /dev/null -w "%{http_code}" -m 15 "https://rdap.identitydigital.services/rdap/domain/<name>"
# Google registry (.app)
curl -s -o /dev/null -w "%{http_code}" -m 15 "https://rdap.nic.google/rdap/domain/<name>"
# Verisign (.com / .net)
curl -s -o /dev/null -w "%{http_code}" -m 15 "https://rdap.verisign.com/com/v1/domain/<name>"
# Generic bootstrap (any TLD)
curl -s -o /dev/null -w "%{http_code}" -m 15 "https://rdap.org/domain/<name>"
```

- 404 → AVAILABLE (registerable now).
- 200 → parse JSON: `status` (e.g. `redemption period`, `pending delete`, `client transfer prohibited`), `events` (registration/expiration/last-changed dates), `entities[].roles` (registrar), `nameservers`.

Run the helper script for a batch check:

```bash
~/.hermes/skills/devops/domain-operations/scripts/rdap-check.sh <name1> <name2> ...
```

### 2. Interpret status for expiring domains

| Status | Meaning | Action |
|---|---|---|
| 404 | Available | Register now if wanted |
| `redemption period` | Expired, previous owner can restore; typically 30 days, then pending delete | Wait ~30d + 5d, OR check if registrar/auction house will list it (Sav.com, NameJet, DropCatch, Afternic) |
| `pending delete` | Drops within ~5 days | Backorder (DropCatch/Dynadot/Sav.com) or race the drop |
| `client delete/transfer prohibited` | Actively held | Not obtainable except via aftermarket purchase |
| NS → afternic.com / dan.com | Was listed for sale | Check Afternic/GoDaddy for a buy-now price; if expired it's delisted |

Timeline math: `expiration` + ~45d grace → redemption (30d) → pending delete (5d) → drop. The `last changed` event often marks when it entered redemption.

### 3. Verify registrar TLD support (Cloudflare Registrar)

- Official TLD policies page: `https://www.cloudflare.com/tld-policies/` — parse the table cells `<p class="f2 fw4 ma0 lh-copy">tld</p>` (only cells inside `col-lg-3 col-md-3 col-2` rows).
- Docs source of truth (GitHub, open-source): `cloudflare/cloudflare-docs`, branch `production`, file `src/content/docs/registrar/top-level-domains/index.mdx`. Fetch raw:
  `https://raw.githubusercontent.com/cloudflare/cloudflare-docs/production/src/content/docs/registrar/top-level-domains/index.mdx`
- Known-good as of 2026-08: `.studio` (Identity Digital) and `.app` (Google) ARE supported at-cost; `.com/.net/.org/.dev/.ai` also supported.
- Check for TLD-specific buy pages: `https://www.cloudflare.com/products/registrar/buy-<tld>-domains/`.

### 4. Check actual price

- Cloudflare = at-cost wholesale, same registration/renewal (e.g. tantrastudio.app $14.20/yr; .studio ~$30-35; .com ~$10.11; .app ~$9-14).
- Namecheap/Porkbun may show cheaper intro pricing but higher renewal; CF has no markup.
- Registrar pricing APIs need API keys; fall back to official pages or search snippets. Never invent a price.

### 5. Decide: backorder vs alternative

For a wanted-but-taken domain (esp. keyword-exact):
- Backorder via DropCatch / Dynadot / Sav.com backorder (~$20-70 fee) — risk: auction competition drives price to $100s-1,000s, no guarantee.
- Register a verified-available alternative NOW (always check RDAP first).
- Recommended pattern: register the alternative immediately (locks a working domain today), optionally backorder the exact name in parallel. Do not block the whole site on a drop gamble.

## Pitfalls

- Bare `whois` on modern TLDs returns TLD-registry info, not the domain record — looks like "available" even when taken. RDAP or a registrar whois server only.
- `whois -h whois.porkbun.com` / `whois.namecheap.com` may return empty for unsupported TLDs — that's not "available".
- Domain marketplaces (NameJet, DropCatch, Sav.com auctions, Afternic, Dynadot) are Cloudflare-challenge-walled from headless curl; use RDAP for state, then browser/backorder UI for bidding.
- A `redemption period` domain is NOT purchasable as a normal registration; do not tell Max "just register it".
- Don't extrapolate registrar support from one TLD page; check the specific TLD.
- Updating the site's `rebrand-map.js` / canonical references should happen AFTER the domain is actually registered and resolving, not before.
- Fixing inbound does not fix outbound: after the MX is live nothing can send *from* `support@<apex>` until a provider verifies the apex as a sending domain. Reply with the provider's verified address (`support@mg.<domain>`) plus `Reply-To: support@<apex>`, and give the provider's `delivered` event as proof. Do not plan around Gmail `sendAs.create` — it can 403 on missing OAuth scopes even when `sendAs.list` works.

## References

- `references/rdap-availability-notes.md` — RDAP endpoints, status semantics, worked example (tantra.studio redemption discovery), CF TLD-support verification recipe.
- `references/cloudflare-email-routing-inbound-repair.md` — apex-MX diagnosis, audit-log "did it ever work?", Email Routing enable/rule API (incl. the PATCH no-op trap), SPF merge, Mailgun reply-path route, delivery proof headers, and the outbound reply path (which address can really send, Reply-To shape, provider delivery-event proof).
- `scripts/rdap-check.sh` — deterministic batch availability probe (404=available) for any TLD.

## Verification Checklist

- [ ] RDAP (not whois) used for availability/state claims.
- [ ] Registrar TLD support verified from official source (tld-policies page or docs repo), not assumption.
- [ ] Price stated from a real source or clearly marked unknown.
- [ ] Decision (register/backorder/alternative) names concrete domain(s) and next action.

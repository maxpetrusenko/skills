---
name: insurance-quote-shopping
description: Use when Max needs insurance quotes (flood, home, auto).
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [insurance, quotes, flood, nfip, email, gmail, providers]
    related_skills: [google-workspace, web-search-stack, search]
---

# Insurance Quote Shopping (flood / home / auto)

## When to Use

- Max asks for "who to call" / "top N phone numbers" for insurance quotes (flood, home, auto).
- Max asks to email N providers asking for the cheapest quote for a property (e.g. his home at 917 SW 18th Ct, Fort Lauderdale, FL 33315).
- Comparing NFIP vs private flood, or multi-carrier independent agencies.

## Core Facts About This Domain

- **Private flood carriers** (Neptune, Aon Edge, Palomar, Sterling, Flow) are usually cheaper than NFIP in FL (Neptune claims up to 25% savings, no elevation cert hassle, ~2-min online quote). NFIP is the baseline/required-for-mortgage option.
- **Independent agencies** quote MULTIPLE carriers at once (NFIP + Neptune + others) — one email to an agency = multiple carrier quotes. GreatFlorida, Insurox, Coastal Insurance Solutions, FloodInsuranceGuru, Florida Family are FL examples.
- National carriers (GEICO, Allstate, Liberty Mutual, Progressive) funnel flood through web forms/agents — they rarely accept quote emails; call or use agency instead.
- NFIP direct numbers: buy/referral (877) 336-2627; NFIP Direct claims (800) 638-6620.

## Workflow: Email Quote Blast

1. **Identify top providers** — carriers + independent agencies (agencies > single carriers for "cheapest" ask).
2. **Verify each contact email from the provider's own site/contact page** — never guess from aggregator formats. Use scrapling:
   - `~/.browser-use-env/bin/scrapling extract get <contact-url> out.md --ai-targeted`, then `grep -oiE '[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}' out.md`.
   - JS-heavy pages return EMPTY from `get` — escalate to `stealthy-fetch`. Examples that needed it: aonedge.com (ezflood@aon.com), wrightflood.com (Customerservice@weareflood.com), insurox.com (info@insurox.com).
3. **Draft ONE template email**: property address, ask for cheapest NFIP + private quote, coverage limits, deductibles, elevation cert requirements, effective date/waiting period, reply-by-email preferred.
4. **Send via gws (main Gmail = max.petrusenko@gmail.com)**:
   - `BODY=$(cat /tmp/body.txt)` then `gws gmail +send --to <rcpt> --subject "<subject>" --body "$BODY"`.
   - PITFALL: `gws gmail +send` accepts `--body` only — `--body-file` is a `gog send` option and fails on gws with `unexpected argument '--body-file'`. Don't waste a round-trip.
   - Check send scope once: `gws auth status` should list `gmail.modify` (includes send). GetProfile works even read-only; don't assume.
5. **Verify, don't trust IDs**: each send returns an id + `SENT` label. Then confirm via:
   - `gws gmail users messages list --params '{"userId":"me","q":"in:sent subject:\"<subject>\" newer_than:1d","maxResults":20}' --format json | grep -c '"id":'` → must equal sent count.
   - Spot-check headers: `gws gmail users messages get --params '{"userId":"me","id":"<id>","format":"metadata","metadataHeaders":["To","Subject","From"]}' --format json` — headers come back as `{"name":..., "value":...}` pairs, NOT `"To": "x"`; grep won't match the latter shape.
   - If send succeeds but Sent search shows fewer, don't retry blindly (retry = duplicate emails); investigate per-message.

## Workflow: Phone List

- Same provider research, then pull phone numbers from the provider's own site (scrapling get/stealthy-fetch) or first-party snippets in search results.
- Return a ranked list with number + one-line "why call this one first" (e.g. "cheapest private option", "NFIP baseline", "bundling leverage").

## Workflow: Post-send follow-up & outcome recording

1. **Watch the inbox for replies** (same-day for private carriers is normal):
   - `gws gmail users messages list --params '{"userId":"me","q":"subject:\"<subject>\" newer_than:5d","maxResults":30}' --format json`
   - Read full bodies with base64 decode; headers via metadata format. Distinguish: human reply (real quote/agent referral), auto-ack (Wright `noreply@weareflood.com`), info-request (Sterling wanted more details).
2. **Know the routing quirk: Neptune does NOT quote directly.** Their support replies refer you to **Rocket MGA LLC — Garrett Mitchell** (`Quotes@RocketFlood.com`, (561) 279-6621) or Rocket Flood sales (**William Lucas**, `wlucas@rocketflood.com`, (561) 472-9856, 2005 Vista Pkwy Suite 200, West Palm Beach FL 33411). The Rocket Flood thread is the actual quote/binding channel and may CC the mortgagee.
3. **Record the outcome in GBrain** (property page, not a new page):
   - `gbrain get <property-slug> > /tmp/page.md` → patch the temp file (new dated bullet + bump `updated:` frontmatter) → `gbrain put <property-slug> < /tmp/page.md` → verify with `gbrain get <slug> | grep -c "<new marker>"` → `gbrain sync`.
   - PITFALL: `gbrain put` REPLACES the whole page — always get → patch → put, never put a fragment.
4. **Servicer caveat**: brain says UWM is the OLD mortgage servicer (LoanSphere/Guaranteed Rate is current, loan ending 8726). If a renewal email CCs UWM or a quote asks about mortgagee/payor, flag it and verify the current servicer before any payor changes — never "confirm with UWM" unless live evidence says they're current again.

## Approval / Sending Policy

- External sends are user-visible: if Max explicitly said "send emails to top N", draft + show recipients, then send (Max's literal mode: act, don't over-ask; a clarify timeout = proceed with the explicit instruction).
- Never send half-baked drafts; verify body file on disk isn't PII-redacted before sending (python bytes check for `REDACTED` literal).

## References

- `references/flood-insurance-providers-fl-2026.md` — verified contact list (15 email addresses + phones) compiled 2026-08-11 for Fort Lauderdale 33315.

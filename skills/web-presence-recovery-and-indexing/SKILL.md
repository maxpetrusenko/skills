---
name: web-presence-recovery-and-indexing
description: "Recover removed web content, build a safe indexed presence."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [website, seo, indexing, recovery, git-history, cloudflare-pages, sensitive-services, reputation]
    related_skills: [public-web-property-ops, public-website-risk-operations, location-sensitive-service-website-audit, web-search-stack]
---

# Web Presence Recovery and Indexing

## Overview

Two recurring jobs on Max's sensitive personal/service sites (tantra/somatic,
qigong, etc.):

- **Recovery**: "check logs/content we removed on our website" — find what was
  scrubbed, from previous commits or old deployments, and confirm whether it
  was accidental deletion or deliberate de-indexing.
- **Indexed presence**: "we need another website or domain where I can be part
  of the indexed search for X" — build a NEW findable surface for the same
  practice WITHOUT re-adding the location/booking/pricing signals that were
  deliberately removed earlier for immigration/licensing/safety reasons.

These are the mirror of the removal/hardening skills. Removal skills tell you
what to scrub; this skill tells you how to recover what was scrubbed and how to
rebuild findability safely.

## When to Use

- User asks to check/restore content removed from a website (previous commits,
  deleted pages, old deployments).
- User wants a new site or domain to be indexed for a modality/service search
  ("tantra studio", "somatic work", "qigong") after a prior scrub.
- User asks for plan + presearch before building a new public site.
- You need to decide: new domain vs subdomain, hosting, directory listings,
  schema choice, Google Business Profile, GSC indexing sequence.

## Part A — Recover scrubbed / de-indexed content

1. **Find the surfaces.** The marketing surface is often NOT the app repo.
   Look for static/public sibling folders (e.g. `atelier/index.html`,
   `spirituality.html`) that hold the pre-scrub copy while the live domain
   serves the scrubbed version. Grep the Projects tree for the brand name.

2. **Diff local vs live.** Removed content usually still exists in local
   source even when live was scrubbed. Normalize whitespace first:
   ```bash
   diff <(sed 's/[[:space:]]*//g' local.html) <(sed 's/[[:space:]]*//g' live.html)
   ```
   Strip scripts/styles and collapse whitespace (Python) for readable diffs.

3. **Git deleted-file recovery:**
   ```bash
   git log --oneline -S '<term>' -i --all        # commits adding/removing term
   git log --diff-filter=D --name-only --oneline  # deleted files per commit
   git show <commit>^:<path> > /tmp/recovered.html # pre-delete content
   ```

4. **Confirm de-indexing + deployment history:**
   - `robots.txt` Disallow entries (e.g. `Disallow: /atelier/`) prove
     deliberate crawl removal.
   - Cloudflare Pages keeps old deployments:
     `wrangler pages deployment list --project-name <proj>` — old
     `*.pages.dev` URLs still serve prior builds; fetch them for the removed
     live version.
   - Live search caches (`site:<domain>` via Brave/DDG) often still show the
     OLD title — evidence of what was indexed pre-scrub.

5. **Recovered content is reusable** for the new site (blog drafts, practice
   copy, FAQ) — but re-scan it for the risky terms you must not re-add.

## Part B — Build a NEW indexed presence without recreating the risk

### Domain: separate domain, NOT a subdomain
- Subdomains inherit root-domain robots/authority and mix the de-indexed
  surface with the personal brand. Clean crawl budget needs its own domain.
- Check whether Max already owns the non-hyphenated brand domain (whois:
  registrar, creation date; Namecheap privacy is common) before buying a
  hyphenated variant.
- Quick availability triage (RDAP.org was unreliable from this machine):
  ```bash
  dig +short NS <domain>   # NS present → registered; none → likely free
  whois <domain>           # registrar, creation date, status
  ```
- **Parked/premium signal**: NS pointing at `ns*.afternic.com` (or other
  parking servers) = registered and for-sale (e.g. `bodywork.studio`). Budget
  for a premium price or pick an alternative before the user falls in love
  with a future rebrand target.
- **whois IANA subtlety**: for some TLDs (e.g. `.studio`) an unregistered
  domain returns only the IANA TLD block (`domain: STUDIO`,
  `organisation: Dog Beach, LLC`, `status: ACTIVE`) — that `ACTIVE` is the TLD
  registry's status, NOT the domain being registered. Confirm availability
  with `dig +short NS` first; whois alone misleads.
- **Registrar TLD gaps**: Cloudflare Registrar does NOT support all TLDs —
  `.studio` is not supported. When the pick is a non-CF TLD, register at
  Porkbun/Namecheap/NameSilo (~$20–35/yr for .studio) and point NS to
  Cloudflare DNS (free) so the existing CF Pages/Coolify stack still works.
  Check the CF-supported TLD list before recommending Cloudflare Registrar.

### Hosting: Cloudflare Pages
- $0, already in Max's stack, full SEO control (robots/sitemap/redirects/
  headers), edge CDN, free SSL. Coolify/Contabo is overkill for a static
  content site; Vercel is fine but has a 100GB/mo cap.

### If an existing app already lives on a subdomain (Coolify/Contabo)
When the new domain should host an app that already runs (e.g. TantraStudio
on `<old-studio-host>`, Coolify UUID known, healthy):
- Add the new domain as an app domain in Coolify (or set fqdn) — same app, no
  rebuild needed.
- DNS: new domain A/CNAME → the same ingress that serves the old subdomain
  (CF-proxied to the Contabo IP).
- TLS via Coolify/Let's Encrypt for the new domain.
- Decide keep-vs-301 for the old subdomain with the user (avoid breaking
  existing client links); 301 if they want consolidation, keep both if the old
  URL is shared anywhere.
- Proof: `curl https://<newdomain>/api/status` healthy + homepage renders.

### Indexing: directory-first, then site
- Directory profiles rank faster than a new domain's authority curve and give
  backlinks: TrustedBodyWork, MassageBook, Yelp, ASIS
  (the-asis.org/practitioners), Sexological Bodyworkers, Sacred Eros.
- Minimal site: home, approach/practice, about (E-E-A-T narrative), FAQ
  (incl. "is this sexual?" boundary framing), 2–3 educational blog posts,
  inquiry (name + phone only), privacy.
- Schema: `ProfessionalService` with region-only location + Person founder.
  Do NOT use LocalBusiness/geo/coordinates — that is the exact signal that
  was scrubbed.
- No pricing tiers, no "book now" CTAs, no currency, no "same-day". Keep
  "by request / start an inquiry" posture. Goal is modality ranking, not a
  local service menu.
- `llms.txt` + `.ai.txt` help AI search systems even though Google ignores
  them (Gary Illyes, July 2025).

### Google Business Profile: guarded or skip for MVP
- Google disallows adult-themed content in GBP
  (support.google.com/business/answer/7400114); tantra sits in a gray zone
  with real suspension risk from name/copy/imagery/review signals.
- Safe positioning if used: category "Massage Therapist"/"Alternative Medicine
  Practitioner", clinical imagery, no suggestive copy, ongoing flag monitoring.
- Default recommendation: skip for MVP.

### Indexing sequence + reality
- GSC verify (DNS TXT) → submit sitemap → URL Inspect 3–5 key pages → request
  indexing (≤10/day) → indexed in ~2–5 days.
- New-domain full authority takes months; directories carry the interim.
- Failure modes: noindex everywhere, robots blocking crawl, bad canonical,
  HTTP↔HTTPS mismatch, sitemap listing noindex URLs, firewall blocking
  Googlebot.

### Cloudflare Pages deploy (static site, instant preview)
```bash
export CLOUDFLARE_ACCOUNT_ID=<account-id>   # wrangler whoami lists accounts
wrangler pages project create <name> --production-branch main
cd <site-dir> && wrangler pages deploy . --project-name <name> --branch main
# → live immediately at https://<name>.pages.dev
```
- First hit after deploy may return 522 briefly (origin warm-up); retry after
  ~10–15s before assuming failure.
- Verify all pages + SEO files: `curl -sI https://<name>.pages.dev/`,
  fetch robots/sitemap, and grep live HTML for forbidden/identity terms
  (CDN may serve stale content for a minute after redeploy — re-check).
- Redirect an old static subdomain: deploy a folder containing only
  `_redirects` (`/* https://<new-site>/ 301`) to the OLD Pages project —
  works instantly, no code change.

### Legal/licensing guardrails (research-backed, verify per jurisdiction)
- FL paid hands-on bodywork = LMT license required (Ch. 480 F.S.); "tantra
  framing" does not create an exception.
- Bali: solo foreigner paid bodywork on tourist visa = illegal/deportation
  risk; needs local entity + sponsored KITAS if resumed.
- Google Ads/Meta/Stripe flag tantra-adjacent content; organic SEO +
  professional framing is the safe discovery channel.
- Data minimization: name + phone only satisfies FDBR (FL Digital Bill of
  Rights); no passports/gov IDs/medical/card numbers; simple privacy policy
  with deletion rights.
- Reviews: only from completed sessions (FTC endorsement rules).

### Referral-service architecture (umbrella → referral LLC)

When the new site is not just a practice page but a **referral service** (site
as content hub for a modality family — articles, research, NLP, somatics,
tantra, massage connection, bodywork — that connects clients to practitioners
globally), Max's architecture requirement is two entities:
```text
Max
 ├── Umbrella Company (brand/holding)   ← owns brand, IP, domain, content
 │        └── Referral LLC (operating)  ← referral service, client↔practitioner
 │                                         matching, later referral fees
 ├── Practitioners (independent contractors — 1099, not employees)
 └── Clients (name + phone only)
```

- **Umbrella = brand + content owner** (site, articles, research live here).
- **Referral LLC = service layer** (matching, contracts, later fees). Keep
  marketplace-not-employer posture: no control over how practitioners work,
  no exclusivity, contractors bring their own tools, paid per booking.
- **No money handling in MVP**: referrals/introductions only, no deposits, no
  payments. When money starts later, do it as fees per COMPLETED booking (not
  per lead) — keeps it a legitimate referral program, not lead-selling.
- **No tracking in MVP** (privacy-first). Reserve a light attribution data
  model (ref codes / UTM / source) for later — data model only, not analytics
  SDKs wired in.
- **Formation timing**: umbrella LLC first (WY: ~$100 filing + $50–60/yr +
  registered agent ~$0–100/yr; agents can file via wyobiz.wy.gov with Max's
  approval); referral LLC deferred until matching actually starts. Entity
  formation does NOT block the site build — run in parallel.
- **State pick**: Wyoming for holding entities (no state income tax, fast
  filing 24–48h, member-managed, privacy). FL LLC is the alternative only if
  Max wants local presence.
- Site skeleton for a referral hub adds `/modalities` (category pages) and
  `/referral` (how matching works, name+phone intake → WhatsApp/email
  handoff) on top of the practice pages.

## Part C — Anonymous service-brand posture (corrected goal pattern)

Max may correct the goal mid-build: the new site must be **discoverable but
anonymous** — people find the SERVICE (and the articles), NOT his personal
name/photo on the public page. Direct identity exposure is a legal/safety
problem ("creds because this is illegal"). This flips several defaults from
Part B:

- **Public brand = service brand, never the person.** No personal name/photo
  on any public surface: page titles, meta descriptions, OpenGraph/Twitter,
  JSON-LD schema, about page copy, contact emails, form handlers.
- **Schema leak is the classic miss.** Remove `Person` founder/mainEntity
  from JSON-LD; use `Organization`/`ProfessionalService` with brand name
  only. Grep for the personal name across all HTML AFTER deploy too — CF CDN
  can serve a stale identity for a bit after redeploy.
- **Contact via service WhatsApp number only** (e.g. `wa.me/19542759666`),
  not a personal email on the page. WhatsApp-first inquiry keeps intake
  private and routes to the agent number.
- **Referral-first copy**: the service matches clients to practitioners; the
  owner is one of them, privately. No "I", no personal training history, no
  personal testimonial attribution.
- **Exposure-vs-safety dial — ask, don't guess.** The old page ranked on
  exact-match local keywords ("Tantric Massage Ubud, Bali ... Available
  Now") and that is how people found him. The new site can carry softer
  global phrasing ("tantra-informed somatic work") or sharper discoverable
  terms ("tantra massage", "tantra studio"). It's a genuine tradeoff (more
  exposure vs more legal exposure); ask which side before writing content.
- **Keyword retention is the default answer Max gave (2026-08-05): keep the
  SAME search phrases people already use.** When corrected, the user's words:
  "new website should have same keywords, people search for ubud tantra
  massage and similar keywords in diff order". So: pull the exact keyword
  set from the old ranking page (`grep -oiE` the old page for
  modality+place+service combinations, e.g. "tantra massage ubud", "tantra
  massage bali", "tantric massage in ubud", "tantra sessions in ubud",
  "couples tantra", "nervous system reset", "somatic massage") and put them
  in the NEW site's titles, meta descriptions, H1, hero copy, an SEO section
  near the top, and FAQ entries — while keeping the anonymous brand (no
  name/photo). "Tantra-informed somatic work" is what nobody types; the
  keyword phrases are what people found him with. Anonymous + keyworded is
  the combo, not either/or.
- **Search-equity redirect is the bridge**: 301 the old de-indexed ranking
  URLs (spirituality/somatic/tantra-massage-ubud/mindfold + old subdomain)
  → the new keyworded site so the equity follows. Without redirects, the new
  keywords start from zero authority.
- **Canonicals/sitemap point at the LIVE pages.dev URL** until the real
  domain is registered/bound — otherwise indexing is blocked on a
  non-resolving host. Swap back after binding.
- **Preserve search equity**: 301 old de-indexed surfaces → new site
  (`_redirects` file `/* https://<new-site>/ 301` on the old CF Pages
  project for static subdomains; CF Page Rules or next.config `redirects()`
  for the personal Next.js site).
- **Write a HANDOFF.md** capturing the corrected goal, non-negotiables,
  identity-leak fixes, and next actions. Max corrects goals mid-project; the
  handoff is the current truth for the next agent. Read it first.
- Keep old→new constants in one file (e.g. `rebrand-map.js`) so number/site
  swaps stay in sync across repos (~28 refs in the Presence Atelier case).

## Deliverable shape (plan-first class of task)

- **Recovery report**: what was removed, where it still lives, was it
  intentional.
- **Presearch doc**: domain matrix (costs, availability), hosting compare,
  indexing strategy, safety guardrails, risks/open questions.
- **Slice-based implementation plan with proof gates**: register domain →
  deploy → GSC verify → directory profiles. Get Max's explicit pick BEFORE
  buying anything: domain choice, market posture (global/by-request vs
  FL-local), GBP yes/no.
- **Rate-the-prompt pattern (Max's correction, 2026-08-05).** When Max says
  something like "rate prompt, i think its not clear what to do", he wants:
  (1) a bike-table style rating (+ / ~ / - per doc: clarity, actionability,
  completeness, verdict) of the existing docs/handoff, and (2) a rewritten
  HANDOFF/prompt as a strict ORDERED action list with acceptance criteria —
  not prose. Research-heavy docs without "do this now" steps read as unclear.
  The #1 ambiguity in this class of task was the keyword gap: the brief said
  "tantra-informed somatic work" while people actually search "tantra
  massage ubud/bali". Check keyword coverage against the old ranking page
  BEFORE declaring the prompt clear.

## Pitfalls

- Diffing local vs live without whitespace normalization → every line diffs.
- Assuming the marketing page lives in the app repo (check static siblings).
- RDAP.org as the availability source (unreliable here; use `dig +short NS` +
  whois).
- Subdomain instead of separate domain — inherits root robots/authority.
- Re-adding `LocalBusiness`/geo schema or prices after a scrub.
- Promising immediate indexing; snippets lag until recrawl (2–5 days for
  requested pages, months for full authority).
- Delegated research subagents write reports to their own cwd — pass the exact
  output path in the task, or copy files into `docs/` after they finish.

## Related skills
- `public-web-property-ops` / `public-website-risk-operations` /
  `location-sensitive-service-website-audit` — the removal/hardening direction
  (user-owned; adopt via `hermes curator adopt` to let curation update them).
- `web-search-stack` — search/extraction providers for the research lanes.

# Absorbed skill: public-website-risk-operations

Original active skill package: `security/public-website-risk-operations`. Archived package will be under `.archive/umbrella-pass-20260604-163916/security/public-website-risk-operations`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `public-website-risk-operations--` prefix when present.

Support files re-homed:
- `references/public-website-risk-operations--professional-availability-postures.md`
- `references/public-website-risk-operations--bali-tantra-footprint-2026-05.md`
- `references/public-website-risk-operations--location-sensitive-service-website-audit.md`
- `references/public-website-risk-operations--defensive-language-softening.md`
- `references/public-website-risk-operations--intake-handoff-concierge-pattern.md`
- `references/public-website-risk-operations--service-page-to-practice-inquiry-refactor.md`

---

---
name: public-website-risk-operations
description: Use when auditing, refactoring, deploying, or verifying public websites whose copy, schema, AI concierge behavior, local-service wording, booking flows, or SEO artifacts could create legal, immigration, licensing, privacy, safety, or reputation risk.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [security, website, compliance, seo, schema, ai-concierge, deployment, reputation]
    related_skills: [prod-app-infra-triage, cso, dogfood]
---

# Public Website Risk Operations

## Overview

Use this class-level skill when a public site needs more than ordinary copy editing or deployment: the visible page, metadata, structured data, AI concierge, forms, redirects, or production cache can expose the owner to location-specific work signals, licensing/regulatory claims, sensitive-service misunderstandings, privacy leaks, or reputational harm.

The goal is to preserve legitimate professional identity and search equity while removing risky machine-readable and human-readable signals. Treat the live public site as the source of truth: a clean source repo does not matter if the deployed domain, static mirror, schema, chatbot, WhatsApp template, sitemap, or search snippet still advertises the risky posture.

## When to Use

Load this skill when Max asks to:

- make a service/personal website safer around travel, visas, immigration, licensing, venues, or local work;
- remove or soften location-specific service wording while preserving reputation and SEO;
- audit booking CTAs, prices, packages, WhatsApp links, forms, or AI concierge behavior for sensitive services;
- check JSON-LD/schema, OpenGraph, sitemap, redirects, static mirrors, or `.ai`/`llms.txt` crawl surfaces for risky claims;
- deploy or verify a public site change where content-risk hardening matters;
- investigate why search snippets, previews, or an AI agent still claim availability after a source cleanup.

Do not use this as a generic deployment skill for database/container/auth wiring; use `prod-app-infra-triage` for that unless the public content/risk surface is central.

## Core Posture

- Preserve the legitimate professional identity; remove the risky local-commercial footprint.
- Do not fabricate facts, misrepresent legal status, or help evade law. Reframe availability accurately: “by request,” “text for availability,” “private practice,” “online/remote,” or “not currently accepting local bookings” when true.
- Treat this as reputation + compliance risk reduction, not just SEO copy editing.
- Verify public output, built output, metadata, schema, redirects, and static mirrors before declaring done.
- Keep sensitive details out of final replies; report categories and exact files/routes instead of exposing addresses, account IDs, or private contact details unnecessarily.

## Workflow

1. Define the risk terms and jurisdictions.
   - Infer obvious local/place/service keywords from the user’s concern; ask only when missing details materially change the scan.
   - Search for city, neighborhood, country, venue, “near me,” “in-person,” “private studio,” “serving X,” “book,” “available,” “same-day,” “address,” currency symbols, public prices, and service-specific local phrases.

2. Research the actual risk briefly.
   - Prefer official immigration/licensing/business guidance and reputable practitioner examples.
   - Keep the result practical: what wording/schemas/CTAs create local-work or regulated-service signals, and what safer competitors do.
   - Avoid pulling huge pages into context; use targeted extraction and cite concise evidence.

3. Choose a reputation-preserving copy strategy.
   - Keep high-level modality/identity terms if they matter professionally.
   - Remove jurisdiction + service-availability combinations.
   - Replace local booking language with “Request availability,” “Text for availability,” “Private sessions by request,” “Online sessions available,” or inquiry language as appropriate.
   - Avoid venue/studio specifics unless legally and practically safe.
   - Prefer calm professional boundary language over defensive/legalistic disclaimers.

4. Remove risky signals across all layers, not just visible text.
   - Page copy, headings, CTAs, FAQs, testimonials, alt text.
   - Metadata: titles, descriptions, OpenGraph, Twitter/X cards.
   - JSON-LD/schema: `LocalBusiness`, `ProfessionalService`, `Service`, `Offer`, `ScheduleAction`, `Reservation`, `areaServed`, `priceRange`, exact coordinates, service catalogs, and service-area fields.
   - AI concierge prompts/tool lists/APIs: remove pricing, calendar-slot tools, booking promises, local-studio context, and invented appointment availability.
   - Forms and messaging links: WhatsApp/SMS prefilled text should ask about availability, not book a local session.
   - Public prices, package menus, “available now,” “same-day,” “mobile sessions,” hotel/villa visit language, and currency-localized offers.
   - Sitemap/routes/robots/llms.txt/.ai.txt/hidden keywords.
   - Legacy static HTML mirrors, built output, cached generated files, and image filenames/paths that leak location/service availability.
   - Structural residue: `services` → `practice`, `booking` → `inquiry`, price CSS classes → practice-note semantics, `bookService` helpers → inquiry/practice helpers when the public posture changed.

5. Preserve SEO safely.
   - Redirect risky legacy local-service URLs to safer canonical pages instead of leaving them live.
   - Remove risky pages from sitemap and crawl guidance.
   - Keep broader topical authority pages if they do not advertise local availability.
   - Expect search snippets to lag until recrawl; recommend Search Console refresh/removal after deploy.

6. Deploy and verify production when requested.
   - Do not stop at `git push` if the user needs the public site changed now.
   - Build/test locally, deploy via the project’s real platform, then fetch the custom domain rather than only the preview URL.
   - For Cloudflare Pages, check the production branch before deploying; deploying the wrong branch can create only a preview while the custom domain remains stale.
   - If the site has an AI concierge/API, test a booking-intent prompt against the live endpoint and verify it does not quote prices, slots, or confirmed local availability.

7. Report with evidence and remaining gaps.
   - Summarize what changed by layer: visible copy, schema, concierge, redirects, sitemap, live domain.
   - Name exact files/routes and verification commands.
   - Call out off-site surfaces the repo cannot change: Google Business Profile, practitioner directories, LinkedIn/X/Instagram bios, Linktree, WhatsApp Business catalog/profile, cached search snippets.

## Verification Commands and Patterns

Adapt paths and terms to the project:

```bash
npm run build
npm run test
rg -n "Bali|bali|Ubud|ubud|Gianyar|LocalBusiness|ProfessionalService|addressLocality|addressRegion|geo|priceRange|ScheduleAction|Reservation|Book .*session|Private studio|serving .*|in-person|same-day|villa|hotel" . nextjs/.next public dist
```

Representative live checks:

```bash
curl -L https://example.com/ | tee /tmp/site.html >/dev/null
python3 - <<'PY'
from pathlib import Path
html = Path('/tmp/site.html').read_text(errors='ignore')
for needle in ['LocalBusiness','ProfessionalService','priceRange','ScheduleAction','Reservation','book','available']:
    if needle.lower() in html.lower():
        print('found', needle)
PY
```

If app and static pages are separate, run both local servers and fetch representative routes before final handoff.

## Common Pitfalls

- Do not delete the professional modality entirely if the user wants to keep reputation. Safer copy often keeps the discipline while removing local availability.
- Do not leave `LocalBusiness` or `ProfessionalService` schema with coordinates after changing visible copy; search engines and LLM crawlers still read it.
- Do not forget static siblings outside the app directory; projects often have a Next app plus root HTML/atelier pages.
- Do not promise search results changed immediately. Indexed snippets can persist until recrawl; use redirects, sitemap updates, and Search Console.
- Do not overcorrect into suspicious/legalistic language. Too much denial can create the association the site is trying to avoid.
- Do not stop at local verification when production is still stale. The live site is what border officials, search snippets, customers, and directories may see.
- Do not leave an AI concierge as a hidden booking surface. If the website posture is “not publicly working here / by request only,” the assistant must behave the same way: intake, boundary/fit questions, human handoff, no calendar or price quote.

## Support Files

- `references/public-website-risk-operations--location-sensitive-service-website-audit.md` — absorbed source skill with detailed location-sensitive audit workflow.
- `references/public-website-risk-operations--bali-tantra-footprint-2026-05.md` — concrete refactor notes for removing Bali/Ubud local-service signals while preserving modality and SEO redirects.
- `references/public-website-risk-operations--defensive-language-softening.md` — softening over-defensive sexual/legal disclaimers into polished boundary language.
- `references/public-website-risk-operations--service-page-to-practice-inquiry-refactor.md` — converting service pages into practice/inquiry pages by changing schema, CTAs, IDs, CSS/JS names, and price semantics.
- `references/public-website-risk-operations--intake-handoff-concierge-pattern.md` — converting AI concierge/forms from booking agents into private intake + human handoff flows.
- `references/public-website-risk-operations--professional-availability-postures.md` — posture ladder and copy patterns for reputation-preserving availability language.

## Verification Checklist

- [ ] Risk terms/jurisdictions identified.
- [ ] Visible copy, metadata, schema, sitemap, redirects, static mirrors, and AI concierge checked.
- [ ] Local build/test or equivalent project verification completed.
- [ ] Live custom domain fetched after deploy when production was in scope.
- [ ] Search/cache lag and off-site copies called out if relevant.
- [ ] Final report avoids unnecessary sensitive details and distinguishes source changes from live production state.

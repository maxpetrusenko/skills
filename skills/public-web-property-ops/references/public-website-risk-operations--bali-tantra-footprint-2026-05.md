# Bali/Ubud tantra footprint refactor — 2026-05

Session pattern worth reusing: Max wanted to keep professional reputation around Tantra-informed somatic work while removing evidence of local in-person work availability in Bali/Ubud.

## Effective strategy

- Preserve identity: keep phrases like “Tantra-informed somatic work” and broad spirituality/somatic positioning.
- Remove local-service pairing: delete/replace “Bali,” “Ubud,” “Gianyar,” neighborhood names, “in-person,” “serving Ubud,” “private studio in Ubud,” and local booking CTAs.
- Replace CTAs with low-footprint availability language: “Text for availability,” “Request availability,” “Private sessions by request.”
- Move from local shop positioning to private practice/by-request positioning.
- Redirect legacy local SEO slug instead of leaving it live: `/tantra-massage-ubud` → `/spirituality`.
- Remove route from sitemap/predeploy UI scans so it is not promoted as a current page.

## Layers that mattered

- Next.js pages and metadata.
- Static root HTML mirrors like `atelier/index.html` and `spirituality.html`.
- JSON-LD/schema in `nextjs/lib/seo/structured-data.ts` and SEO components.
- Hidden SEO keyword components.
- `llms.txt`, `.ai.txt`, `robots.txt`, and public LLM-crawler guidance files.
- Testimonials, articles, CMS fixtures, concierge context, FAQ schema.
- WhatsApp prefilled messages: changed from local booking intent to availability inquiry.

## Final local verification pattern

- Build and tests passed.
- Recursive source and built-output scans found no Bali/Ubud/Gianyar/LocalBusiness/addressLocality hits except intentional legacy redirect path strings.
- Secondary hardening removed public USD/IDR price signals, “year-round availability,” “available now,” “same-day,” “mobile sessions,” “villa,” “book” CTAs, and ambiguous phrases like “sensual mapping.”
- Added explicit modality boundaries where appropriate: non-sexual spiritual/somatic practice, not erotic services, no genital touch, no happy endings, no nudity requirement.
- Served Next app on an alternate port because ports 3000/3001 were occupied.
- Served static root with `python3 -m http.server` to inspect `/atelier/` separately.
- Caught leftover “Private studio”/“studio stocked” wording in the static atelier page during local inspection and replaced with “Private setting” / “details confirmed privately by request.”

## Copy examples

Risky:
- “Tantric Massage Ubud”
- “Book your Ubud session”
- “Private studio in Ubud”
- “Serving Ubud, Sayan, Penestanan…”

Safer:
- “Tantra-informed somatic work”
- “Private sessions by request”
- “Text for availability”
- “Any session details, materials, and setting are confirmed privately by request.”

## Handoff note

After deploy, recommend sitemap resubmission and Search Console refresh/removal for old indexed snippets. Do not claim public search results changed immediately; recrawl lag is expected.

Production/public cleanup checklist:
- Deploy the cleaned repo before relying on the posture; public production can remain stale and risky after local verification.
- Purge CDN/Cloudflare caches if used.
- Use Search Console URL inspection/removal/recrawl for legacy local-service slugs.
- Check external profiles/directories: LinkedIn, X/Instagram bios, WhatsApp Business profile/catalog, Linktree/about pages, Google Business Profile, practitioner directories, and any cached snippets.

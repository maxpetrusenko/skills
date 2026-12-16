# Absorbed skill: location-sensitive-service-website-audit

Original active skill package: `security/public-website-risk-operations/legacy-missing-path(references/location-sensitive-service-website-audit)`. Archived package will be under `.archive/umbrella-pass-20260604-163916/security/public-website-risk-operations/legacy-missing-path(references/location-sensitive-service-website-audit)`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `location-sensitive-service-website-audit--` prefix when present.

Support files re-homed:

---

---
name: location-sensitive-service-website-audit
description: Audit and refactor a personal/service website when location-specific service wording, schema, CTAs, or SEO pages could create immigration, licensing, safety, or regulatory exposure while preserving reputation and search equity.
---

# Location-Sensitive Service Website Audit

Use when Max asks to make a website safer around travel, visas, local work, licensing, regulated services, sensitive venues, or any situation where the site should preserve a professional reputation without advertising local availability in a risky jurisdiction.

## Core posture

- Preserve the legitimate professional identity; remove the risky local-commercial footprint.
- Do not help fabricate facts, misrepresent status, or evade law. Reframe availability accurately: “by request,” “text for availability,” “private practice,” “online/remote,” or “not currently accepting local bookings” when true.
- Treat this as reputation + compliance risk reduction, not just SEO copy editing.
- Verify public output, built output, metadata, schema, redirects, and static mirrors before declaring done.

## Workflow

1. Define the risk terms and jurisdictions.
   - Ask only if necessary; otherwise infer obvious local/place/service keywords from the user’s concern.
   - Search for city, neighborhood, country, venue, “near me,” “in-person,” “private studio,” “serving X,” “book,” “available,” “same-day,” “address,” and service-specific local phrases.

2. Research the actual risk briefly.
   - Prefer official immigration/licensing/business guidance and reputable practitioner examples.
   - Keep the result practical: what wording/schemas/CTAs create local-work signals, and what safer competitors do.
   - If web research is needed, use Scrapling/gstack-style extraction and avoid dragging huge pages into context.

3. Choose a reputation-preserving copy strategy.
   - Keep high-level modality/identity terms if they matter professionally.
   - Remove jurisdiction + service-availability combinations.
   - Replace local booking language with “Request availability,” “Text for availability,” “Private sessions by request,” or “Online sessions available” as appropriate.
   - Avoid venue/studio specifics unless legally and practically safe.

4. Remove risky signals across all layers, not just visible text.
   - Page copy, headings, CTAs, FAQs, testimonials, alt text.
   - Metadata: titles, descriptions, OpenGraph, Twitter cards.
   - AI concierge/server prompts/tool lists: a chatbot can preserve risky local-work claims even after page copy is cleaned. Remove pricing, calendar-slot tools, booking promises, and local-studio context from model-visible system prompts and APIs.
   - `LocalBusiness`, `ProfessionalService`, `Service`, `Offer`, `areaServed`, `priceRange`, exact coordinates, service catalogs, and service-area fields can all preserve a commercial/local-work signal after visible copy is cleaned. `ProfessionalService` is especially risky because Schema.org places it under `LocalBusiness`; prefer `WebPage`/`Person`/`Organization`-centric schema for a reputation page unless a local registered business posture is intentional.
   - Sitemap/routes/robots/llms.txt/.ai.txt/hidden keywords.
   - Legacy static HTML mirrors and generated/static public files.
   - Messaging links: WhatsApp/SMS prefilled text must not say “book my [location] session”; prefer “I’d like to ask about availability.” For AI intake, use a deterministic handoff template that collects location/timing/intention/expectations and clearly does not confirm booking.
   - Public prices, package menus, “available now,” “same-day,” “mobile sessions,” villa/hotel visit language, and currency symbols can be local-work evidence even after location words are removed.
   - A page can still read like a paid services menu after obvious cleanup. Rename/soften structural residue too: `services` → `practice`, “booking” → “inquiry,” “book/reserve/text for availability” → “start an inquiry/explore fit,” `.price` → `.practice-note`, and JS helpers like `bookService`/`scrollToBooking` → `selectPractice`/`scrollToInquiry`.
   - Modality boundary words matter: replace ambiguous bodywork phrases like “sensual mapping” with “boundary mapping.” Prefer calm, professional boundary language (“clear agreements,” “respectful boundaries,” “consent-led”) over defensive/legalistic disclaimers. Only add explicit no-erotic/no-genital/no-happy-ending/no-nudity language when the user specifically wants it or a public page already invites that misunderstanding.
   - Image paths and filenames if they leak location/service availability.

5. Preserve SEO safely.
   - Redirect risky legacy local-service URLs to a safer canonical page rather than leaving them live.
   - Remove risky pages from sitemap and crawl guidance.
   - Keep broader topical authority pages if they do not advertise local availability.
   - Expect search snippets to lag until recrawl; recommend Search Console refresh/removal after deploy.

6. Verify locally.
   - Build/test the site if applicable.
   - Run recursive searches over source and built output for the risky terms and schema keys.
   - Serve local variants if the project has both app output and static pages.
   - Check redirect behavior for old risky URLs.
   - If a scan finds a generic phrase like “private studio,” decide whether it is still a risky local-availability signal and remove if the user asked for no local footprint.

## Pitfalls

- Don’t delete the professional modality entirely if the user wants to keep reputation. Safer copy often keeps “Tantra-informed somatic work” while removing “Tantric massage in Ubud / book in Bali.”
- Don’t leave `LocalBusiness` schema with coordinates after changing visible copy. Search engines and LLM crawlers still read it.
- Don’t forget static siblings outside the app directory; projects often have a Next app plus root HTML/atelier pages.
- Don’t promise search results changed immediately. Indexed snippets can persist until recrawl; use redirects + sitemap + Search Console.
- Don’t overcorrect into suspicious/legalistic language. Professional, neutral availability language is safer than “I am not working illegally in X.” If a first pass adds defensive disclaimers (“no erotic services / no happy endings / legally permitted”), remove or soften them when reputation/polish is the goal; too much denial can create the exact association the site is trying to avoid.
- Don’t stop at local verification when production is still stale. Call out the deploy/cache/Search Console gap explicitly; the live site is what border officials, search snippets, and directories may see.
- Don’t forget off-site copies: LinkedIn, X/Instagram bios, WhatsApp Business catalog/profile, Linktree/about pages, Google Business Profile, practitioner directories, and cached snippets can preserve the risky claim after the repo is clean.
- Don’t leave an AI concierge as a hidden booking surface. If the website posture is “not publicly working here / by request only,” the assistant must behave the same way: intake, boundary/fit questions, human handoff, no calendar or price quote.

## Verification commands/patterns

Adapt paths to the project:

```bash
npm run build
npm run test
rg -n "Bali|bali|Ubud|ubud|Gianyar|LocalBusiness|addressLocality|addressRegion|geo|Private studio|serving .*|in-person|Book .*session" . nextjs/.next
```

If app and static pages are separate, run both local servers and curl/render representative pages before final handoff.

## References

- `references/location-sensitive-service-website-audit--bali-tantra-footprint-2026-05.md` — concrete example of refactoring Max’s tantra/somatic website to remove Bali/Ubud local-service signals while preserving the modality and SEO redirects.
- `references/location-sensitive-service-website-audit--defensive-language-softening.md` — how to soften over-defensive sexual/legal disclaimers into polished boundary language for sensitive modality pages.
- `references/location-sensitive-service-website-audit--service-page-to-practice-inquiry-refactor.md` — how to finish converting a cleaned local service page into a non-commercial practice/inquiry page by changing schema, CTAs, section IDs, CSS/JS names, and price-slot semantics.
- `references/location-sensitive-service-website-audit--intake-handoff-concierge-pattern.md` — how to convert AI concierge/forms from booking agents into private intake + WhatsApp/human handoff flows for sensitive service sites.
- `references/location-sensitive-service-website-audit--professional-availability-postures.md` — posture ladder and copy patterns for preserving tantra/somatic reputation without public local paid-work signals.

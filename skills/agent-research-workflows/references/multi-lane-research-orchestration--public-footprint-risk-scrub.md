# Public footprint / compliance-risk website scrub pattern

Use when Max wants to preserve reputation while removing web signals that imply risky local availability, licensing/immigration exposure, regulated services, or public claims that should not be indexed.

## Why this matters

A normal copy edit is not enough. Public risk signals live in visible copy, SEO metadata, JSON-LD, sitemap entries, generated static artifacts, LLM/AI crawler files, hidden keyword components, old redirecting routes, image alt text, and prefilled contact CTAs. Search engines and officials can inspect snippets long after the visible page is changed.

## Lane shape

1. Risk/source lane
   - Find official/regulatory constraints first when the risk is legal, immigration, medical, financial, or licensing-adjacent.
   - Treat forums/social as weak signal only; use them for enforcement patterns and practitioner failure modes.

2. Competitor/reputation lane
   - Inspect reputable peers in the same field.
   - Extract how they preserve professionalism without implying local transactional availability.
   - Useful patterns: “by request”, “current availability”, “online sessions”, “private practice”, “invitation-based”, “education”, “somatic work”, “not currently taking local clients”.

3. Repo/static-footprint lane
   - Search source and generated/static files for risky terms, locations, CTAs, schema keys, and route slugs.
   - Include: `app/`, `components/`, `lib/seo`, `public/`, `.ai.txt`, `llm.txt`, `llms.txt`, sitemap/robots, exported HTML, static landing pages.

4. Implementation lane
   - Replace risky local-service framing with reputation-preserving neutral copy.
   - Prefer an availability model over an erasure model when reputation matters: “Text for availability” is safer than “Book local session”.
   - Remove LocalBusiness/address/geo JSON-LD when the goal is to stop local map/near-me association.
   - Redirect old location-heavy slugs to a generic canonical page rather than serving stale local copy or creating dead 404s.

5. Verification lane
   - Run build/tests.
   - Scan built output, not just source.
   - Confirm remaining hits are intentional route/redirect strings, not visible content, schema, metadata, or AI-crawler text.

## Copy moves that worked

- “Tantra massage in Ubud / Bali” -> “Tantra-informed somatic work”
- “Book Tantra” / “Book via WhatsApp” -> “Text for availability”
- “Private studio in Ubud” -> “Private sessions are scheduled by request”
- Specific villages/service areas -> “By request” or no location list
- “same-day / year-round availability” -> “current availability”

## Verification checklist

- [ ] Official/regulatory source checked when compliance risk is the driver.
- [ ] Peer/reputation examples checked before deciding copy posture.
- [ ] Source search covers visible copy, metadata, schema, routes, sitemap, robots, LLM/AI files, and static exports.
- [ ] LocalBusiness/address/geo JSON-LD removed or neutralized if local availability is the risk.
- [ ] Location-heavy pages redirect to a safer canonical page.
- [ ] Build/test pass.
- [ ] Built output scan shows no risky visible/metadata/schema hits except intentional redirect route strings.
- [ ] Final report distinguishes local changes from deployed/search-index state.

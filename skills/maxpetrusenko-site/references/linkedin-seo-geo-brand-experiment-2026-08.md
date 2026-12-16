# LinkedIn SEO/GEO brand experiment for maxpetrusenko.com

Use when Max asks to apply a LinkedIn/SMM positioning insight across `maxpetrusenko.com` or other Max-owned sites with measurable analytics.

## First-test posture

Do not update every website immediately. Start with one credible phrase, one canonical page, one approved LinkedIn post, and a measurement window. Roll out only after signal.

## Starting phrase candidates

Tech/AI lane first:
- `AI agent infrastructure consultant`
- `AI workflow automation consultant`
- `human-in-the-loop AI automation consultant`
- `AI operator for founders and small teams`

Keep Mindfold/somatic language separate unless Max explicitly asks for a bridge page.

## Recommended first experiment

- Lane: tech/AI only.
- Page: `/tech` or `/pricing`, depending on CTA.
- CTA: TidyCal intro or paid working hour.
- LinkedIn post: phrase in first line, proof-oriented body, UTM-tagged link.
- UTM: `?utm_source=linkedin&utm_medium=social&utm_campaign=linkedin-seo-experiment&utm_content=<keyword-slug>`

## Files likely touched on execution

- `app/tech/page.tsx`
- `app/pricing/page.tsx`
- `lib/seo/structured-data.ts`
- `app/sitemap.ts` if adding a new static page/article
- `data/articles/*.md` if creating a support article

## Measurements

- LinkedIn: impressions, reactions, comments, reposts, profile/search appearances if available, link clicks.
- Site: UTM sessions, CTA clicks, booking/TidyCal clicks, email/newsletter captures, engaged sessions.
- Search/GEO: exact phrase SERP, Search Console impressions/clicks/position, whether LinkedIn/site pages rank, whether AI/search surfaces cite the LinkedIn post or site page.

## Pitfalls

- GA4 hooks may exist but no-op if `NEXT_PUBLIC_GA_ENABLED` is not true in the active env. Verify before posting.
- Do not pollute the somatic/spirituality lane with AI-consulting SEO phrases.
- Do not claim AI Overview visibility as achieved without a fresh manual snapshot.
- Verify live `www.maxpetrusenko.com`, not just a Cloudflare Pages preview.

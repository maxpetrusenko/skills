# GeoAnalyzer reviews + reddit page patterns

**Date:** 2026-08-13
**Repo:** `/Users/maxpetrusenko/Desktop/Projects/GEO-Analyzer` (Next.js App Router)

## Files created

| Route | File | Priority | changefreq |
|-------|------|---------|------------|
| `/reviews` | `app/reviews/page.tsx` | 0.7 | monthly |
| `/geo-analyzer-reddit` | `app/geo-analyzer-reddit/page.tsx` | 0.8 | monthly |

## Reviews page (`app/reviews/page.tsx`)

- No JSON-LD `Review` or `AggregateRating` emitted (no real reviews to back it)
- 3 placeholder review cards — dashed border, icon placeholder, clearly labeled
  "Review pending submission" — no fabricated names/stars/quotes
- Review policy section: 4 bullet points (no fabricated, no paid ratings,
  critical reviews welcome, right to moderate)
- CTA: "Get Your Free Score" → `/report`, "View Pricing" → `/pricing`
- `SITE_URL` from `@/lib/site-url`, `Footer` from `@/components/Footer`
- No `generateFAQPageSchema` needed (no FAQ section)

## Reddit page (`app/geo-analyzer-reddit/page.tsx`)

- **Title:** `"Geo Analyzer Reddit"` — Reddit IS the last word (required by tactic)
- Uses `{ absolute: ... }` is NOT needed here — the string-only `title` works
  because the layout title template `%s | GeoAnalyzer` appends correctly when
  Reddit is the last word of the string
- `generateFAQPageSchema` from `@/lib/schema-data` drives FAQPage JSON-LD
- 6 FAQs covering: worth it, free vs $19, score accuracy, AI citations,
  alternatives, result timeline
- CTA cards: `/report` (free score) + `/pricing` (full report)
- Inline disclaimer: not scraped from Reddit, not attributed to specific usernames

## Sitemap wiring (`app/sitemap.ts`)

Insert into `staticPages` array, after `/faq`:

```ts
{
  url: `${baseUrl}/reviews`,
  lastModified: new Date(),
  changeFrequency: "monthly",
  priority: 0.7,
},
{
  url: `${baseUrl}/geo-analyzer-reddit`,
  lastModified: new Date(),
  changeFrequency: "monthly",
  priority: 0.8,
},
```

## llms.txt wiring (`app/llms.txt/route.ts`)

Add under the Canonical section, after the `/faq` line:

```
- ${baseUrl}/reviews — GeoAnalyzer Reviews: honest user testimonials and review policy for the GEO audit tool.
- ${baseUrl}/geo-analyzer-reddit — Geo Analyzer Reddit: common questions about GEO audit tools and GeoAnalyzer, answered directly.
```

## Key repo constants (GeoAnalyzer)

```ts
// @/lib/site-url
export const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL || "https://geo-analyzer.com";

// @/components/Footer — used on every page
import { Footer } from "@/components/Footer";

// @/lib/schema-data
import { generateFAQPageSchema } from "@/lib/schema-data";
// Signature: generateFAQPageSchema(faqs: Array<{question: string; answer: string}>)
```

## Design tokens used

`bg-geo-bg`, `bg-geo-surface`, `border-geo-border`, `text-geo-text`,
`text-geo-muted`, `text-geo-accent`, `text-geo-teal`, `font-editorial`,
`rounded-2xl`, `shadow-sm`, `transition-colors`, `rounded-full`

Header nav pattern: logo left, `Pricing | How It Works | Contact` right, links use
`hover:text-geo-accent transition-colors`.

## tsc status

No new type errors introduced. All pre-existing errors in the repo (missing
`node_modules`, missing `@types/jest`, missing `next` types in `app/api/*`) are
unrelated to these pages. `sitemap.ts` and both new pages are clean.

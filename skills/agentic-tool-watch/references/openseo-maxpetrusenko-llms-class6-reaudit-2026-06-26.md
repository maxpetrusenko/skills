# maxpetrusenko.com llms.txt class-6 re-audit — 2026-06-26

## Context

Daily OpenSEO project-value scan selected `maxpetrusenko.com/nextjs` after mini SSH failed twice and the orchestrator fell back to local repo inspection plus public HTTP probes. OpenSEO/DataForSEO paid path was not used because no `DATAFORSEO_API_KEY` or budget allow flag was available.

## Durable finding

This is a **class 6 AEO/GEO failure**: the AI guidance surface is technically valid but under-informative at the standard entrypoint.

Public probe results:

- `https://www.maxpetrusenko.com/` → `200`, `84,764B`, healthy canonical/OG/Twitter, 20 JSON-LD blocks, 1 H1.
- `https://www.maxpetrusenko.com/robots.txt` → `200`, `1,462B`, real `User-Agent` rules and `Sitemap:`.
- `https://www.maxpetrusenko.com/sitemap.xml` → `200`, `206,060B`, 1,086 `<loc>` entries and 825 distinct `<lastmod>` values.
- `https://www.maxpetrusenko.com/llms.txt` → `200`, `333B`, 8 lines, no `## Sections` block.
- `https://www.maxpetrusenko.com/llm.txt` → `200`, `843B`, richer but still not the primary standard path.
- `https://www.maxpetrusenko.com/.ai.txt` → `200`, `11,365B`, detailed AI discovery protocol already exists.
- `https://www.maxpetrusenko.com/llms-full.txt` → `404`, `17,858B`, noindex page.

Repo evidence:

- `nextjs/public/llms.txt:1-8` is the 333B stub.
- `nextjs/public/llm.txt:1-21` has richer guidance.
- `nextjs/public/.ai.txt:1-227` has detailed AI discovery protocol.
- `nextjs/app/robots.ts:11-14` advertises AI guidance files.
- `nextjs/components/forms/StackAnalysisLeadMagnet.tsx:138` contains `you@company.com` as a form placeholder; low priority unless AI scrapers quote it as a real address.

## Diagnosis rule

When a site has a rich `.ai.txt` or `llm.txt` but a tiny `/llms.txt`, do **not** call the AI-guidance surface healthy just because some guidance file exists. Treat `/llms.txt` as the primary entrypoint for AI-crawler curation. If it lacks `## Summary` and `## Sections`, classify as class 6 even when robots and sitemap are healthy.

This differs from class 3:

- Class 3: discovery assets are missing or 404/chrome-stamped.
- This class-6 shape: `/llms.txt` exists and is valid text, but is too sparse to guide crawlers through a large site.

## Recommended fix recipe

1. Rewrite `nextjs/public/llms.txt` into a 2–5KB llms.txt-spec file with:
   - `# Max Petrusenko`
   - `> one-line positioning`
   - `## Summary`
   - `## Sections` with curated links to `/tech`, `/spirituality`, `/blog`, `/about`, `/links`, `/mindfold/events`, and other canonical public surfaces.
   - `## Notes for LLMs` covering preferred citation, contact, and boundaries around by-request somatic work.
2. Add `nextjs/public/llms-full.txt` or `app/llms-full.txt/route.ts` using the richer `public/.ai.txt` / `public/llm.txt` content as source material.
3. Re-probe after deploy:
   - `curl -sL https://www.maxpetrusenko.com/llms.txt | wc -c` should be `> 2000`.
   - `curl -sL -o /dev/null -w '%{http_code}' https://www.maxpetrusenko.com/llms-full.txt` should be `200`.

## Report wording

Best compact report line:

> `/llms.txt` is only 333B while `/.ai.txt` is 11.3KB and the sitemap has 1,086 URLs. Promote the rich AI guidance into the standard llms.txt path and add llms-full.txt; otherwise AI crawlers start from a near-empty directory.

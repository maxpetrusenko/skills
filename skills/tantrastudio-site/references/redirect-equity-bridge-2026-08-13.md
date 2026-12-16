# Redirect / Link Equity Bridge — research + decision (2026-08-13)

Context: `maxpetrusenko.com/spirituality` (old slug `/tantra-massage-ubud`, ranks #2
for "tantra massage ubud" on Brave) vs the anonymous `tantrastudio.app` (new domain,
"Discovered - currently not indexed" in GSC). Question: how to move the ranked
traffic to the studio without permanent name exposure.

## Research verdicts (websearch 2026-08-13, deep research.sh run)

1. **Equity is NOT transferred once — it flows continuously while the redirect/link
   lives.** Google's own guidance: keep redirects live ≥ 12 months; "short-lived
   redirects (removed within weeks) → equity doesn't fully transfer". Removing the
   source (404) stops the flow → destination rank decays unless it has independent
   authority (own backlinks).
2. **301/308 leak ~15% of organic traffic** (Moz 2016 case study; chain redirects
   lose ~15% per hop; no observed recovery). John Mueller 2022 confirmed equity can
   be lost through 301s — update old internal links to preserve it.
3. **Google only passes equity through redirects on 1:1 replacements.** Redirecting
   a page to a DIFFERENT page risks soft-404 handling → 0 equity passed (Ann Smarty
   Nov 2025, citing Google guidance; also r/SEO: backlinks on internal pages →
   redirect to the relevant internal page, not the root).
4. **For expired/unavailable pages the recommended pattern is: keep the page live
   with a "sold out"/paused note + LINK to the replacement.** A link passes at
   least some equity where a redirect may pass 0. UX-SE agrees: unavailability
   pages should offer a direct CTA, not a redirect.
5. A 301 is not itself a ranking factor — it consolidates/transfers signals to the
   canonical.

Key sources: moz.com/learn/seo/redirection; annsmarty.com/p/301-redirects-and-seo-the-hidden;
seroundtable.com/google-301-redirects-full-credit-33576; rankability.com/ranking-factors/google/301-redirects;
redirect.pizza/resources/redirects/are-redirects-bad-for-seo;
reddit.com/r/SEO/comments/1dw9p5y (Domain Authority and redirection);
ux.stackexchange.com/questions/108729 (splash page CTA).

## Option comparison (presented to Max)

- **A. Full 308 redirect** — strongest equity push + forced-crawl kick for the new
  domain; costs ~15% leak, soft-404 risk (studio content is NOT a 1:1 copy),
  permanent public connection, kills the source page. Never "redirect then remove".
- **B. CTA link (CHOSEN)** — keeps the ranking page alive, passes equity via a
  do-follow link, reversible, no soft-404 risk. Slower/weaker than a redirect.
- **C. No connection** — zero exposure, slowest; studio must earn authority via
  GBP/directories/money pages.

## What shipped (2026-08-13, commit c76f5cf on maxpetrusenko.com main)

- `/spirituality` hero primary CTA: "Sessions via Tantra Studio" →
  `https://tantrastudio.app/sessions` (new tab), label replaced the old personal-
  number inquiry button; hero copy now: "Direct booking is paused — sessions are
  available through Tantra Studio."
- "Join inquiry list" button moved to `wa.me/19542759666` (studio 954; main's hero
  previously used Max's personal 786 — the WIP branch had already moved to 954 and
  the page's DirectAnswer schema already cited 954, so 954 is the coherent number).
- "View practice site" (atelier backlink) button untouched.
- "Turn page off later" caveat: a 404 stops the equity flow — turning the page off
  is only feasible once the studio ranks on its own authority.

## Logging

- `tantraStudio/docs/TASKS.md` → SEO / Indexing section, completed item.
- `manager/brain/shared/projects/tantra-studio.md` → open-lane 5 (Old tantra redirects).

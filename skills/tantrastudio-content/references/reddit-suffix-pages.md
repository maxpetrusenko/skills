# Reddit-suffix pages + reviews page (Sturm tactics 1+2)

> Moved verbatim out of SKILL.md in the 2026-09-10 size split (SKILL.md was 109,289 chars). Content is unchanged.

## Reddit-suffix pages + reviews page (2026-08-13, Sturm tactics 1+2)

Applied Edward Sturm's reel tactics (@edward.builds, transcript in
`manager/docs/edward-sturm-seo-reel-transcript.md`):

- **Tactic 1 — review capture:** `site/reviews.html` (dedicated review page,
  linked from trust.html). Includes video-review-with-full-transcript pattern
  (LLMs read text, not video), Review JSON-LD placeholder (NEVER fabricate —
  same rule as trust.html). Added to sitemap CORE (`reviews`, weekly 0.8) in
  gen-sitemap.py + llms.txt Core. trust.html reviews section now links to it.
- **Tactic 2 — Reddit-suffix pages:** 12 pages `blog/tantra-massage-studio-<city>-reddit.html`
  (fort-lauderdale, miami, new-york, los-angeles, ubud-bali, bangkok, london,
  paris, berlin, amsterdam, lisbon, barcelona). Title = "Tantra Massage &
  Tantra Studio <City> Reddit" — **no "| Tantra Studio" suffix** so the word
  Reddit is LAST (this is the tactic). Canonical ends in `-reddit`. One page
  covers BOTH keywords (tantra massage + tantra studio). BlogPosting JSON-LD,
  tag "Reddit" on blog/index cards, llms.txt entries, sitemap via
  gen-sitemap.py. **All 12 reddit pages now have unique hero images (see
  City-hero sweep below) — the old "FLL + Miami have NO hero, omit figure"
  rule is STALE since commit `63cce3f`.**
- Deploy: commit only site/** + site-tools/gen-sitemap.py changes, push → CI
  (publish-site.yml) validates + deploys + IndexNow. Verify with the 12 URLs
  returning 200 after ~40s.
- Content rule for reddit pages: never invent reddit usernames/threads/quotes —
  paraphrase as "people commonly ask".

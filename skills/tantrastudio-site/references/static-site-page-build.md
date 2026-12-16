# tantrastudio.app static site — adding a blog page

The marketing site is plain HTML under `site/`, deployed to Cloudflare Pages. A
blog page is not shipped by creating the file: four surfaces move together.

## Template

Copy `site/blog/tantra-massage-bangkok.html` (or `tantra-massage-koh-phangan.html`)
and replace EVERY city-specific value — title, meta description, canonical, OG +
Twitter blocks, JSON-LD headline/description/url/datePublished/dateModified, the
`post-meta` line, `h1`, `.lede`, hero `img` + `alt`, and all body copy. When
copying a sibling page, strip every destination-specific claim with it (a Bali or
Ubud reference must not survive onto the Phuket page).

Page shape that the gates expect: self-referencing canonical, OG + Twitter tags,
the five favicon links, the Google News publisher script, the PostHog block
unchanged, header/nav, `p.post-meta`, `h1`, `p.lede`, `figure.post-hero`,
`h2` sections, a FAQ block written as `<p><strong>Q</strong><br>A</p>`, a
`btn-row` CTA, a `post-related` group of 3 cards, the footer, then the trailing
`chat.js` and `analytics.js` scripts. Exactly ONE valid `BlogPosting` JSON-LD.

## The four surfaces

1. `site/blog/<slug>.html` — the page itself.
2. `site/blog/index.html` — a card inside the matching region section
   (`Find · Asia`, `Find · Americas`, …), within that section's `<div class="grid">`.
3. `site/sitemap.xml` — `<url><loc>https://tantrastudio.app/blog/<slug></loc><changefreq>monthly</changefreq><priority>0.7</priority></url>`;
   the clean URL, no `.html`.
4. `site/llms.txt` — a `- [Title](https://tantrastudio.app/blog/<slug>) — one-line description.`
   entry in the blog list.

## Gates (all must exit 0 before claiming done)

```
python3 site-tools/validate-site.py
python3 site-tools/check-jsonld.py site
python3 site-tools/check-analytics-wiring.py
```

`validate-site.py` is the strict one: it cross-checks sitemap ↔ page files ↔ blog
index ↔ llms.txt and requires a canonical + a valid `BlogPosting` on every blog
file. Its summary line reports the blog-article and sitemap-URL counts — compare
those against the previous run so a silently dropped entry is visible.

## Deploy (only when Max authorizes)

```
npx --yes wrangler@latest pages deploy site --project-name=tantra-studio --branch=main
```

Verify the CUSTOM DOMAIN, never the preview alias:

```
curl -sS https://tantrastudio.app/blog/<slug> | grep -E 'canonical|BlogPosting|<slug>'
curl -sS https://tantrastudio.app/sitemap.xml | grep '<slug>'
curl -sS https://tantrastudio.app/llms.txt | grep '<slug>'
```

## Tone constraints (reputation-sensitive lane)

- Boundaries-first, non-sexual framing. No genital touch, no required nudity, no
  happy endings except in explicitly negated definitional copy.
- Current WhatsApp number only: `https://wa.me/19542759666`.
- No hardcoded prices and no `LocalBusiness` schema.
- Claim only what exists: if there is a referred practitioner and not a resident
  studio, say exactly that.
- Anonymous brand — no personal name or photo of Max anywhere in the copy.

## Adding a SURFACE (a route family rendered from a data file)

A single blog page is the four-surfaces case above. A new surface — a hub plus
one page per record, driven by a data file — is a different, stricter sequence.
Each step is a gate the next one trips on, and they land in ONE commit.

1. **Data file + generator, never a hand-typed page.**
   `site/data/<thing>.json` → `site-tools/gen-<thing>.py` → explicit
   `<!-- GEN:<THING>-*:START/END -->` marker regions, with `--check` wired into
   `publish-site.yml`. Copy a shipped generator (`gen-calendar.py`, `gen-jams.py`)
   rather than inventing a shape: they already carry the required-field abort
   (exit 2, naming the field) and the scan of their OWN rendered output for a
   price-shaped token, which is what keeps a price off a page that
   `check-card-pricing.py` would otherwise catch later.
2. **Register every route in `gen-sitemap.py`'s `CORE` tuple.** The generator is
   lossless only for `CORE`: a plain `--write` DELETES any URL not listed there,
   so the page ships, the next regeneration drops it from the sitemap, and no
   gate goes red. For a page family, also make it scan that directory the way it
   scans `site/blog/*.html`.
3. **Add the structured-data baseline for the new routes in the same commit.**
   The SD gate runs ENFORCING with `site/sitemap.xml` as its coverage manifest,
   so a new route with no baseline entry is an error-band block —
   `python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --update-baseline`
   rewrites the per-route JSON **and** `_index.json`; one without the other
   re-raises the coverage errors. Route-level exemptions go in `coverage_optional`
   in `sd-gate.toml`, never in workflow YAML.
4. **Satisfy the site-wide per-page validators**: `assets/chat.js` on every
   deployable page (only `site/onboarding/**` is exempt), `assets/analytics.js`
   declared BEFORE it (both `defer`), a real analytics token, valid JSON-LD, a
   self-referencing canonical, and no price-shaped token in rendered text.
5. **Wire discoverability by hand, because no gate covers it.** `validate-site.py`
   cross-checks sitemap → file in ONE direction, so a page that is in no sitemap
   and no nav passes every check and stays invisible forever. If the nav/footer
   block is generator-owned (`gen-courses.py` owns the Practice dropdown and the
   footer Practice column of `courses.html`, `sessions/tantra-guide.html`,
   `sessions/shibari-guide.html`), edit `site-tools/courses-templates/*.tmpl` and
   regenerate — a hand-edit of those pages fails the drift test.
6. **Publishing is a deploy, not a database write.** Content approved in the app
   (or in a review queue) is invisible on the public host until a data file is
   regenerated, committed and deployed. Never present an approval as live.
7. **Ship an honest empty state, never seed data.** An invented organiser, venue,
   date or rating in `site/data/*.json` to make a layout look real is the same
   defect class as the fabricated review that was a production incident here; it
   also silently becomes a published listing. Fixtures belong under `tests/`.

The same ordered checklist applies to any new Max-owned generator-driven static
site, not just this one — only the route names and the validator set change.

## Pitfall

A city can be fully supported in the app (present in the concierge `CITIES`
list and the matcher `KNOWN_CITIES`) while having NO content page at all. Check
the lists first: the missing asset is the page, not a city-list edit.

# Chrome, locales and structured-data honesty — the site-wide pass

Measured 2026-09-14 on `feat/chrome-i18n-shell` (`maxpetrusenko/TantraStudio`), the pass that
wired `/pricing` + `/leave-a-review` into the duplicated nav/footer, added the locale switcher,
and corrected eight invented `Offer.price` values in session JSON-LD.

## 1. A landing chrome change is ONE scripted pass, and the tree is not homogeneous

`site/**` has no nav include, so a nav or footer edit is ~130 duplicated blocks and **no gate
guards it**: `check-courses-nav.py` guards only the Courses dropdown, and `check-card-pricing.py`
/ `validate-site.py` see nothing at all. One Python pass over `site/**/*.html`, print the
before/after count per edit, and re-run to prove idempotency. A partial edit is caught by nothing.

**Do not anchor on a literal string.** Only **110 of 132** pages match
`<a href="/blog/what-is-tantra-massage">Tantra practices &amp; teachings</a>`. The variants are real:

| Variant | Pages | Difference |
| --- | --- | --- |
| `team/zarya/**` (en) | 6 | spells `Tantra practices and teachings` (no `&amp;`) |
| `team/zarya/**` (es/ru) | 12 | whole dropdown translated (`Prácticas y enseñanzas de tantra`, `Практики и обучение тантре`) |
| `sessions/tantra-online-course.html` | 1 | `<a class="drop-title">` where every other page uses `<span class="drop-title">` |
| `team/zarya/**` footer | 18 | `<footer class="site-footer zarya-footer">`, not `<footer class="site-footer">` |
| `team.html`, five `team/*.html`, all `team/zarya/**` | 23 | About column has **no** Reviews link (it has Team / How introductions work instead) |

Anchor on **structure**, not text:

- **Nav** — inside the Practice `.nav-drop` block (`<div class="nav-drop"><a href="/sessions">`,
  scanned forward only as far as `</nav>`), insert the new link immediately before that locale's
  `Healing` drop-title (`Healing` / `Guérison` / `Sanación` / `Хилинг`).
- **Footer** — insert immediately before `<a href="/privacy">`. On the pages that have a Reviews
  link this IS the wiring-notes position ("after the existing Reviews link"), because Reviews sits
  directly before Privacy; on the 23 pages that do not, it lands in the identical slot.
- **Two pages are correct to skip**: `site/onboarding/collaborator-onboarding{,-template}.html`
  carry no `<nav>` and no `.footer-column`. They are private, robots-disallowed, outside
  `validate-site.py`'s chat gate and declared `markup_optional` in `sd-gate.tfml`'s sibling config —
  there is no chrome on them to wire.

**Translated pages take a translated LABEL with the English href.** That is the tree's own
convention (`/blog/what-is-tantra-massage` is already labelled in Russian on the ru pages), and a
hard-coded English label inside a Russian menu is the visible-artifact version of the bug.

## 2. A new header element must take its colour from `.nav a`, never an inline hex

The site has **two header themes**: default is dark `rgba(17,17,16,.92)` with `#f5f2ea` links, but
the `team/zarya/**` pages carry `body.zarya-page`, so `.zarya-page .nav a { color: var(--zarya-ink) }`
beats site.css's `.nav a { color:#f5f2ea }` while the header background is cream
`rgba(247,241,235,.92)`.

Both failure modes were measured, not reasoned about:

- a locale chip hardcoded `#f5f2ea` rendered **invisible** on 18 pages;
- a `<span>` sibling of the nav links rendered at the wrapper's `0.72rem` while `.nav a` forced
  the alternates to `0.9rem`, so the current locale was visibly smaller than its neighbours.

Fix that survives both themes: make **every** item an `<a>` so `.nav a` supplies colour, size and
hover; mark the current locale `aria-current="page"`; dim it with an inline **opacity**
(theme-agnostic) instead of an inline colour. No `site.css` change, so nothing to cache-bust.

Verify by MEASURING `getComputedStyle(el).color` on a zarya page AND a normal page at 1440 and 390,
plus `documentElement.scrollWidth <= innerWidth` at every breakpoint — the 760px nav breakpoint is
where a new nav row overflows.

**Measure over `python3 -m http.server`, never `file://`.** Pages reference assets site-absolutely
(`/assets/site.css`), so under `file://` the CSS never loads: the first pass against sessions.html
reported a 216px-tall header and `scrollWidth 648` at a 390px viewport, all of it an unstyled page.

Cached Chromium lives at
`~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell`;
drive it with `--headless --window-size=W,H --dump-dom <url>` against a copy of the real page that
appends a script writing the measurements into a `<pre>` you then parse out.

## 3. A locale switcher must be driven by a data file, and must render nothing when there is nothing to switch to

`site/data/locales.json` is the contract — `routes: { "<default-locale path>": { "<locale>": "<canonical URL>" } }`,
every locale with a real page listed explicitly (`en` included), a locale absent from a route has
no page there. The switcher renders **only** locales that resolve, and renders **nothing at all** on
a one-locale route: on this site that is 20 of 132 pages (the `fr` pair plus six `team/zarya/**`
en/es/ru groups). There is then no code path that can emit a dead locale link.

Before emitting hreflang, CHECK what exists. Reciprocal hreflang + `x-default` was already present
and correct on all 20 twin pages, and `<html lang>` already matched the URL on all 132 (119 en /
6 es / 6 ru / 1 fr). Verifying beats re-emitting: rewriting correct tags is pure churn and makes the
diff unreadable.

## 4. `sd-check.py` is ERROR band for any JSON-LD shape change or new coverage route

Two separate mechanisms, both `[E]`, both easy to trip while doing something unrelated:

- **`shape-digest`** hashes types/required-present/values, so replacing an `Offer` node *at all* —
  even to fix a lie — changes the digest.
- **`sitemap.xml` IS the gate's `coverage_manifest`**, so adding a `<loc>` there makes the route
  declared and produces `[E] coverage … has no baseline entry`.

Measured on this pass: `error=10` (8 shape-digest + 2 coverage) with `report_only = false`, i.e.
`publish-site.yml`'s structured-data step is RED on the branch and on `main` until the baseline is
re-captured. That is expected, not a broken change — the baseline is orchestrator-owned, captured
once after every lane has landed. Do **not** run `--update-baseline` per lane (it blesses whatever
half-finished state that lane saw) and do not hand-edit the fixture; state the exact error count and
route list in the PR, and expect a `docs/wiring-notes.md` prediction of "a warning" to be wrong.

## 5. Never emit a figure `site/data/pricing.json` does not publish — absence is the honest markup

Fixing fabricated `Offer.price` values (`"222"` on seven session pages, `"400"` on couples — none
of them ever quoted to anyone, and couples was explicitly assigned no figure) means checking each
page against `pricing.json`'s tiers / `typical_range` / `unpriced` keys, **not** blanketing a
plausible range:

| Pages | New `offers` |
| --- | --- |
| the three that ARE a tantra massage | `AggregateOffer` `lowPrice` 200 / `highPrice` 500 + `priceSpecification{min,max}` |
| teachings, lingam healing, yoni healing, yoni practices, couples | `AggregateOffer` with `priceCurrency` + `url`, **no figure** |

The file prices exactly one thing (a 90-minute tantra massage, typically 200–500) and lists couples
and multi-practitioner formats under `unpriced`; emitting any number for the other five would repeat
the original mistake in a nicer shape. Give every replacement `url: https://tantrastudio.app/pricing`
so the machine-readable answer points at the page that owns the numbers. `check-card-pricing.py`
strips `<script>` blocks, so **no gate can see any of this** — the honesty is on you.

## 6. A sitemap generator with a WHITELIST is lossy: wire the route into the GENERATOR, same commit

`site-tools/gen-sitemap.py` rebuilds `site/sitemap.xml` from its `CORE` tuple plus a blog scan, so a
`<loc>` line added by hand to the XML is not a route at all — the next `--write` DELETES it. Here the
deleted routes were `/pricing` and `/leave-a-review`, i.e. the pass would have shipped every page it
built while quietly dropping two commercial URLs from the sitemap. Add the tuple
(`("pricing", "monthly", "0.9")`) **in the same change** that adds the page or the sitemap line, so
generation is the source of truth rather than a hand-edit that survives only until someone rebuilds.

Order matters when you run the generator by hand:

- `--check` is **text-exact** and prints per-URL `MISSING` / `STALE`, so run it BEFORE any `--write`.
  Run it AFTER a `--write` and it merely confirms the file the generator just wrote — which is
  precisely how a hand-added route's loss becomes invisible and self-consistent.
- Verify a regeneration in BOTH directions by diffing the URL SET, not the file:
  `diff <(grep -o 'https://tantrastudio.app[^<]*' before.xml | sort) <(grep -o 'https://tantrastudio.app[^<]*' after.xml | sort)`.
  A regeneration that adds your route and loses nothing is the only passing result.

This is the sitemap-side twin of §4's mechanism and the two arrive together: `sitemap.xml` doubles as
`sd-check.py`'s `coverage_manifest`, so the same edit that adds a `<loc>` both risks a lossy rewrite
and creates a new `[E] coverage` route needing a baseline entry.

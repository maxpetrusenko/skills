# Facebook Marketplace research via logged-in session

Worked end-to-end 2026-08-04: 1BR rental hunt near Moksa Ubud (Bali) using the
user's real FB login in Brave Default, imported via browser-session-cookies.

## Prereqs
- Logged-in session imported + verified (see SKILL.md workflow). Login check:
  page body contains `Marketplace` / profile name.

## Location switching (critical)
Marketplace defaults to the account's home location. Ubud search returned FL
listings until location changed:
1. Click the location control — JS:
   ```js
   [...document.querySelectorAll('div[role=button]')].find(e => (e.getAttribute('aria-label')||'').startsWith('Location')).click()
   ```
2. Fill the location combobox (snapshot ref, e.g. `@e13`) with the city, wait for
   suggestions, click the suggestion option.
3. Click `Apply` — URL becomes `https://www.facebook.com/marketplace/<locid>/search/?query=...`.
   `locid` is the marketplace location id (e.g. Ubud = 112356482109204).

## Listing extraction
- Search URL: `https://www.facebook.com/marketplace/<locid>/search/?query=1%20bedroom`
- Collect cards (dedupe by item id):
  ```js
  [...document.querySelectorAll('a[href*="/marketplace/item/"]')].map(a => a.href)
  ```
- Per-listing detail page (`/marketplace/item/<id>/`):
  - Description = first `[dir=auto]` block with 80 < len < 1800, excluding nav
    markers (`Report this listing`, `Marketplace access`, `Browse all`).
    The raw `document.body.innerText` is dominated by the left sidebar — do NOT
    slice from page text directly.
  - Images = `[...document.querySelectorAll('img')].map(i=>i.src).filter(s=>s.includes('fbcdn'))`,
    dedupe, keep first ~10.
  - Seller name: regex `Seller details\n([^\n]+)` on innerText (FB seller links
    aren't always `profile.php` hrefs anymore).

## Phone numbers (FB behavior)
- FB masks numbers server-side in Marketplace descriptions: `+628****2900`.
- The masked digits NEVER appear in the HTML — only hashes. Do not waste time
  grepping the raw HTML for the full number.
- Unmasked numbers appear only when the seller typed them plainly in the
  description (e.g. `+62 813-5331-7457`, `wa.me/628...`).
- Contact path for masked: FB Message (works with the imported session), or the
  seller's WA if listed in a related post.
- Regex for phones in listing text: `(\+62[\s\-0-9]{8,14}|08[0-9]{7,12}|628[0-9]{7,12})`

## Photo downloads
- fbcdn URLs work with plain curl + UA header. Swap `p720x720`→`p960x960` for
  bigger. `t45.5328-4/*` URLs are video previews — usually 403, skip.
- Photos may not show AC/kitchen/bathroom even when the description promises
  them; treat "not visible in photos" as "confirm on viewing", not absence.

## Worked example — Ubud/Bali rental hunting (market context, Aug 2026)
- Moksa Ubud II: Jl. Melati, Katik Lantang, Sayan/Penestanan, Ubud 80571
  (≈ -8.5074, 115.2455). Nominatim: `https://nominatim.openstreetmap.org/search?q=Moksa+Ubud`
  (Google geocoding is blocked on this machine).
- Budget 10kk = 10 juta/month. Marketplace 1BR listings in Ubud area 5-10jt,
  mostly `/month` (some yearly local-style). Sayan/Penestanan 1BR with AC+kitchen:
  7-10jt/month typical.
- Distance from Moksa by area (scooter): Penestanan Kelod ~1-2 min, Sayan ~3 min,
  Penestanan Kaja ~5-7 min, Ubud Kelod ~5-8, Peliatan ~10-12, Pliatan/Tegallalang
  ~15-20 (too far).
- Distance check: haversine from Moksa coords; Google Maps links in listings can
  be resolved with `curl -sIL <goo.gl>` and reading the `location: ...?q=lat,lon`.

## Companion Telegram step
FB alone misses the Russian-speaking expat market. The same goal's Telegram
channels: УБУД | ЧАТ (topic Жилье 66538), Secret Talks (topic Жилье на Бали 24149),
Бали Объявления, Активный Убуд. See `references/telegram-cli-mining.md`.

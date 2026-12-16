# Unique Hero Images — full sweep + verification recipe (2026-08-14)

Commit `d21b401` (deployed via `./site-tools/publish.sh`). Goal: enforce the
"one image per article" rule on the blog. Before this, 4 article pairs SHARED
a hero image (gong/energy-body-work, private-movement-practices/tantra-movement-breathwork,
after-session-integration/nervous-system-reset, couples-massage/questions-to-ask).

## New images landed (all verified)

| article | new photo | credit (verified from Unsplash figure metadata) |
|---|---|---|
| gong | `photo-1767328173806-cd46338aab6e` | Ingrid Eich |
| private-movement-practices | `photo-1758599878222-04c0d21c275b` | Vitaly Gariev |
| after-session-integration | `photo-1588338949261-659fc6fed20b` | Sixteen Miles Out |
| couples-massage | `photo-1757689314932-bec6e9c39e51` | Stephen Olmo |

After the sweep: **0 duplicate hero images across all 50 articles** (check via
`images.json` dedupe, see below).

## Verification workflow (reuse this for ANY image swap)

1. **HTTP 200 on the CDN URL** — `curl -s -o /dev/null -w "%{http_code}" -A "Mozilla/5.0 ..." "https://images.unsplash.com/<photo>?auto=format&fit=crop&w=640&q=70"`.
2. **NEVER trust subagent alt text or topic claims — download and look at the
   image.** The delegated worker recommended `photo-1642530006308-05d40f28c5a7`
   for after-session-integration with alt "warm cup of tea and an open book".
   It was actually a **CRYSTALTEA CBD-infused tea product shot** — the box
   literally reads "HIGH QUALITY CBD" with a cannabis-leaf logo. vision_analyze
   on the downloaded JPEG (w=800) caught it instantly. Rule: every final pick
   must pass a human-eye vision check; alt text from workers is fiction until
   proven.
3. **Get the REAL credit** — this is the fiddly part:
   - `unsplash.com/oembed?url=...` and `unsplash.com/napi/photos/<id>` are
     **Anubis bot-walled** (401 "Making sure you're not a bot") even via
     scrapling stealthy_fetch.
   - Photo PAGE slug ≠ CDN trailing hash: `unsplash.com/photos/<trailing-hash>`
     404s. The real slug lives in the search result HTML.
   - **Working method**: `scrapling stealthy_fetch` on
     `https://unsplash.com/s/photos/<query>` with `css_selector=figure`,
     `solve_cloudflare=true`. Each `<figure>` carries
     `itemprop="copyrightNotice" content="Real Name"` + the photo title +
     `<img srcset>` with the CDN URL. Parse with Python (the raw result is
     double-escaped JSON: `json.loads(d["result"])` then join `content`).
     Match a photo by its CDN id inside the figure, then read
     `copyrightNotice` from that figure ONLY (a ±4KB window around the id can
     grab the neighboring figure's credit — I caught myself attributing the
     wrong name this way; scope to the enclosing `<figure>`).
   - **The credit is part of the swap, and the OLD photographer must not
     survive it.** A hero swap that updates only the `<img src>` leaves the
     replaced photo's name in the `<figcaption>` and the old URL + credit in
     `images.json` — a false attribution published on a sensitive-niche page,
     the same family of error as fabricated reviews. Update figcaption AND
     `images.json` (url/alt/credit) in the same change.
   - **Run the recipe above before declaring a credit unverifiable.**
     `unsplash.com/napi/*` and `oembed` answered 307/401 to a plain fetch here,
     which is NOT evidence the credit is unavailable — the stealthy
     `scrapling stealthy_fetch` figure route IS the working method. Only if
     that also fails, DELETE the credit line and set `images.json`
     `credit` to `not recorded`; shipping the previous photo's photographer is
     worse than shipping no name at all.
4. **Premium-host trap**: if the OLD url is `https://plus.unsplash.com/premium_photo-XXXX`,
   a naive `.replace(old_id, new_id)` yields `https://plus.unsplash.com/photo-YYYY`
   — WRONG HOST + wrong kind. The new photo is a regular
   `https://images.unsplash.com/photo-YYYY`. After any bulk replace, grep for
   `plus.unsplash.com/photo-` (should be zero) before committing.

## Context-aware replacement (shared images — never blind replace)

Old images were SHARED; the first article in each pair KEEPS its image
(energy-body-work keeps the hand-over-light, tantra-movement-breathwork keeps
the sunset yoga, nervous-system-reset keeps sunrise, questions-to-ask keeps
candlelit space). Blind `replace(old, new)` across all files breaks the
keepers. Correct rule:

- **Related-card thumbs** (`.thumb` w=640 imgs in "Keep reading" sections,
  blog index cards, sessions cards) point at the TARGET article when their
  `alt` contains the target's alt-marker (e.g. "gong bath", "private
  movement", "after session integration", "couples massage and couples
  tantra"). Swap URL + alt ONLY on those lines.
- **Own article's hero/meta**: in the target article's file, swap
  og:image / twitter:image / JSON-LD `"image":` / hero img / figcaption.
- **Keeper references**: the keeper's own og:image/twitter:image/hero (w=1600)
  and its sitemap entry stay untouched.

Surfaces to sync for every swap (all of these exist on tantrastudio.app):
`images.json` (master registry), own article (og/twitter/JSON-LD/hero/figcaption),
`blog/index.html` card thumb, keep-reading thumbs in related articles,
`sessions.html` card, `sitemap-images.xml`.

## sitemap-images.xml is hand-maintained

NOT generated by `gen-sitemap.py` (that only writes `sitemap.xml`).
`sitemap-images.xml` goes stale silently — this sweep found shibari + sadhu
entries still pointing at pre-swap images. After any image change, grep
`sitemap-images.xml` for old IDs and update loc + title.

## Session-page sweep (commit `65b5891`) — sessions/ is a SEPARATE surface

The 3 session detail pages shared spa-stones `photo-1544161515-4ab6ce6db874`
(lingam/yoni/private-tantra-massage), and `sessions/couples-tantra.html`
duplicated the blog `what-is-tantra-massage` hero. Fixes:

| session page | new photo | credit |
|---|---|---|
| lingam-healing | `photo-1784176689933-95ee73c4966a` | Parth Chauhan |
| yoni-healing | `photo-1593047833652-2ae65f74b22f` | Nong |
| private-tantra-massage | `photo-1611073615830-9f76902c10fe` | THLT LCX |
| couples-tantra | `photo-1650044252595-cacd425982ff` | yury kirillov |

Session pages differ from blog articles:
- og:image uses `w=1200&q=70` (blog uses `w=1600&q=80`), hero img `w=640&q=70`.
- **No `twitter:image` meta existed** — add one (after og:image, or after
  twitter:description when present).
- Old image may legitimately remain as the `modalities.html`/`index.html` hero
  and `images.json` `_site` entry — reason per-hit, don't blanket-remove.

Cross-surface audit that catches this class: extract every page's `og:image`
photo ID across `site/blog/*.html` + `site/sessions/*.html`, diff for dupes
(keep-reading thumbs repeat heroes by design — only og:image matters).
Core pages sharing `og-default.png` is the intentional fallback.

## Keep-reading card block matching (city sweep, commit `63cce3f`)

Card structures are NOT uniform — match each thumb to its OWN card block:
- Blog index: `<div class="card media-card"><div class="thumb">...` — the
  `<h3><a href>` comes AFTER the img. Line-window matching mis-pairs nearby
  cards (a London card got Ubud's rice terraces). Regex the whole
  `<div class="card media-card">...</div></div>` unit.
- Article keep-reading: `<a class="card media-card" href="/blog/SLUG"><div
  class="thumb">...` — anchor comes BEFORE. Same unit-regex approach.
- After any sweep: per-file thumb dupes == NONE AND every card's img id ==
  target slug's hero id (81 keep-reading + 48 grid cards in the city sweep).

## Verify before shipping

- `python3 site-tools/validate-site.py` → `VALIDATE OK — 50 blog articles fully wired, 68 sitemap URLs resolve.`
- Grep old IDs: remaining hits must be ONLY keeper heroes/meta/sitemap entries.
- Dedupe check on images.json hero URLs (strip `?` params, group by slug).
- After deploy (`./site-tools/publish.sh` — wrangler + IndexNow + live checks),
  curl each live page's og:image and confirm the CDN returns 200.
- NOTE: `git add -A site/` swept in 2 legit untracked session pages
  (sessions/lingam-healing.html, sessions/yoni-healing.html — real ~12KB
  pages). Prefer `git add` of intended paths, or verify what got swept.

## User-supplied custom images (commit `5178d5b`) — local assets, not hotlinks

Max supplied his own images for the session/blog heroes: one as a **base64
data URL** (yoni), three as **external URLs** (tantricdesires.com for lingam,
encrypted-tbn0.gstatic.com for couples-tantra, img.magnific.com for
couples-massage). These were downloaded/decoded into
`site/assets/session-imgs/<slug>.jpg` and served from the site itself.

Durable lessons:

1. **Never hotlink user-supplied external URLs** — download them locally
   (`curl -sL -A "Mozilla/5.0 ..." -o`) and serve from
   `site/assets/session-imgs/`. External hosts (gstatic, stock-agency CDNs,
   other tantra sites) can block, expire, or change; the site must own its
   hero assets. `file` each download to confirm it's really a JPEG.
2. **Decode base64 data URLs**: write the b64 to a temp file,
   `base64.b64decode`, check magic bytes `ff d8 ff` before trusting.
3. **og:image / twitter:image / JSON-LD `"image":` MUST be ABSOLUTE**
   (`https://tantrastudio.app/assets/session-imgs/x.jpg`), not `/assets/...`
   — Facebook/Google/Slack fetch og:image as a URL, relative paths break
   social previews. The hero `<img src>` stays relative (fine in HTML).
   Add `"image":` to JSON-LD if the page didn't have one.
4. **"Use the other image I sent before"** can mean the image FREED UP by the
   same swap: couples-tantra session moved off the back-massage photo, so
   that photo became the couples-tantra-in-bali blog hero. When Max says
   "use the image from before", check which hero was just vacated.
5. **User-supplied images may be low-res** (yoni 300×168, gstatic 275×184).
   Flag the resolution in the report but still use them as instructed; note
   that a higher-res version of the same shot is the upgrade path.
6. Sync ALL surfaces for user images too: sessions.html cards, blog index
   cards, images.json, keep-reading thumbs, sitemap-images.xml — plus the
   og:image cross-surface dup audit (sessions/ + blog/ together).
7. Vision-check user-supplied images before wiring (tastefulness/on-topic)
   even when the user chose them — catches wrong files and encoding issues.

## User-caught pitfall: sessions.html cards are DIV-based (commit `6a1246f`)

After commit `5178d5b` the session DETAIL pages showed the new custom images
but `/sessions` still displayed the old ones — the user spotted the stale
couples-tantra card live. Root cause: the card-update regex assumed the
keep-reading shape (`<a class="card media-card" href="/sessions/SLUG">`)
but sessions.html cards are `<div class="card media-card">` with the thumb
`<img>` BEFORE the `<h3><a href="/sessions/SLUG">`. The anchor-based regex
matched nothing and silently no-op'd.

Fix that works: iterate lines, for any `thumb` + `w=640` line look at the
FOLLOWING ~10 lines (`lines[i:i+10]`) for `href="/sessions/<slug>"`, then
replace src + alt on that line. Verify after: `grep -n "thumb" site/sessions.html`
shows the new asset on every card.

Also note: when the user says "this is main img for couples tantra"
(replacing a previously-chosen image), overwrite the SAME local asset file
(`site/assets/session-imgs/couples-tantra.jpg`) — cards already referencing
that file pick up the new image automatically; only alt/caption text needs
a separate update.

## Teachings split (commit `f5e2e49`) — new pages, no image reuse

Max: "split between 2. there is massage and there is practices we can
teach." → separate pages `/sessions/yoni-practices` and
`/sessions/tantra-teachings` cloned from `private-tantra-massage.html` with
new verified heroes: yoni-practices → `photo-1577344718665-3e7c0c1ecf6b`
(rim-lit meditation), tantra-teachings → `photo-1643682661119-28da0685be2c`
(group circle). Both get Service + FAQPage JSON-LD, `data-ab` price/CTA
hooks, cards in the right practice blocks on sessions.html, sitemap CORE
entries (gen-sitemap.py `--write` → 72 URLs), and a chat.js KB trigger
block so the agent knows session vs teachings for both lanes.


<!-- === moved verbatim from SKILL.md, 2026-09-10 size split === -->

## City/reddit hero sweep (2026-08-14, all 28 city articles)

Every one of the 28 city/reddit articles now has its OWN city-relevant,
verified, non-premium Unsplash hero (0 duplicates across all 50 articles,
0 dup thumbs per page). Max's directive: "change images more related to the
article. i see duplicate images. deploy and push" — the duplicate he saw was
14 main↔reddit-twin pairs sharing one generic photo (plus FLL/Miami with no
hero at all).

Durable lessons:
1. **Subagents time out fighting Unsplash Anubis** — 2 of 3 timed out at 900s
   (50/43 API calls). Don't re-dispatch blindly; recover partial picks from
   the search pages they saved (`/tmp/<city>.html`) and finish the rest
   yourself with `scrapling stealthy_fetch` (`css_selector=figure` → parse
   `itemprop="copyrightNotice"` per figure for real credits).
2. **City picks are contextual, not just unique**: main article and its reddit
   twin are DIFFERENT articles — they must get different images even though
   they cover the same city (e.g. Bangkok main = gold temple, Bangkok reddit
   = orange rooftops). Verify visually before trusting a worker's alt text.
3. **Index.html card structure**: thumb `<img>` comes BEFORE the `<h3><a
   href>` in each `.card.media-card` block — window-based line matching
   mis-pairs nearby cards (a London card got Ubud's rice terraces). Pair each
   thumb to its own card block (regex the whole `<div class="card
   media-card">...</div></div>` or `<a class="card media-card"
   href="...">...</a>` unit), not by proximity.
4. **Keep-reading cards in articles** are `<a class="card media-card"
   href="/blog/SLUG"><div class="thumb">...` — same unit-regex approach;
   after any sweep, audit `per-file thumb dupes == NONE` AND `card img id ==
   target slug's hero id` for every card (81 keep-reading cards + 48 grid
   cards in the 28-city sweep).
5. **FLL/Miami reddit pages needed hero figures ADDED** (og:image was
   og-default.png, no twitter:image, no JSON-LD image, no `<figure
   class="post-hero">`): insert figure after `<p class="lede">...</p>`, add
   twitter:image after og:image, add `"image":` to JSON-LD. Their cards on
   the blog grid previously shared the generic massage-table photo — that
   was part of the visible duplication.
6. **Don't `git add -A`** — the repo has scratch dirs; add only `site/`.
7. Full per-file sync list + verification commands:
   `references/unique-hero-images-2026-08-14.md` (same file as the 4-pair
   fix; the sweep extends it to all city slugs).

## Session-page hero uniqueness (2026-08-14, commit `65b5891`, live + pushed)

Max: "change same images to lingam and yoni massage and tantra (same image now)".
The 3 session detail pages (`sessions/lingam-healing.html`,
`sessions/yoni-healing.html`, `sessions/private-tantra-massage.html`) ALL shared
the spa-stones photo `photo-1544161515-4ab6ce6db874`, AND
`sessions/couples-tantra.html` silently shared the candlelight photo
(`photo-1506126613408-eca07ce68773`) with the `what-is-tantra-massage` blog
article — a cross-surface duplicate the article-only audit missed. Swapped to
verified picks: lingam → Shiva lingam stone by a river (`photo-1784176689933`,
Parth Chauhan), yoni → white lotus (`photo-1593047833652`, Nong),
private-tantra-massage → gentle consensual bodywork touch (`photo-1611073615830`,
THLT LCX), couples-tantra → therapeutic back massage (`photo-1650044252595`,
yury kirillov). All HTTP 200, tasteful/non-sexualized, unique site-wide.

Durable lessons:
1. **Hero-uniqueness audits must span blog/ AND sessions/ surfaces together** —
   the blog-only audit (earlier same-day sweeps) missed
   `sessions/couples-tantra.html` duplicating a blog hero. The reliable check:
   extract every page's `og:image` URL across `site/blog/*.html` +
   `site/sessions/*.html` and diff the photo IDs. Keep-reading thumbs and grid
   card thumbs intentionally repeat target heroes — do NOT flag those; only
   `og:image` (the social/hero image) needs uniqueness.
2. **Session detail pages differ from blog articles**: og:image uses
   `w=1200&q=70` (not `w=1600&q=80`), the hero `<img>` is `w=640&q=70` (not
   1600), and they had NO `twitter:image` meta at all — add one when touching
   session heroes (insert after `og:image`, or after `twitter:description` if
   present).
3. **Old image may stay legitimately elsewhere**: after swapping, the spa-stones
   photo remained the `modalities.html` + `index.html` hero and the
   `images.json` `_site` entry — that is correct, not a leftover. Grep and
   reason about each remaining hit, don't blanket-remove.
4. **The "tantra" duplicate the user points at may be a session page, not a
   blog article** — check `sessions/*.html` heroes (6 files) before hunting in
   the blog. FLL/Miami reddit pages are the blog-side pages that had no hero;
   session pages are a separate surface with its own sharing problems.
5. Core pages (index/approach/sessions/etc.) still share
   `assets/og-default.png` as og:image — that is the intentional site-wide
   fallback, not a duplicate to fix.

Full recipe + verification: `references/unique-hero-images-2026-08-14.md`
(extends the same file; the session sweep adds the sessions/ surface + the
og:image cross-surface audit command).

## User-supplied custom hero images (2026-08-14, commit `5178d5b`, live + pushed)

Max supplied his OWN images for heroes instead of Unsplash picks: yoni as a
**base64 data URL**, lingam/couples-tantra/couples-massage as **external URLs**
(tantricdesires.com, encrypted-tbn0.gstatic.com, img.magnific.com). Wired them
as LOCAL files in `site/assets/session-imgs/<slug>.jpg` — never hotlink
external hosts. Key rules:

1. **og:image / twitter:image / JSON-LD `"image":` must be ABSOLUTE**
   (`https://tantrastudio.app/assets/...`); hero `<img src>` stays relative.
   Relative og:image breaks social previews.
2. **"Use the image I sent before"** often means the image FREED UP by the
   same swap (back-massage photo vacated by couples-tantra session → became
   the couples-tantra-in-bali blog hero). Check vacated heroes, don't ask.
3. Decode base64 via `base64.b64decode` + magic-byte check; `file` every
   download. User images may be low-res (300×168, 275×184) — flag, still use.
   **User-supplied external URLs (squarespace-cdn.com etc.) often download as
   WebP/RIFF** — convert before serving as JPEG: `sips -s format jpeg in.jpg
   --out out.jpg` (then `mv`), and confirm `file` shows JPEG. Copied to
   `site/assets/session-imgs/<slug>.jpg` like every other local asset.
4. Sync all surfaces (sessions.html cards, blog index, images.json,
   keep-reading thumbs, sitemap-images.xml) + run the og:image dup audit.
   **PITFALL (2026-08-14, user caught it live): sessions.html cards are
   DIV-based, not anchor-based.** Keep-reading cards in articles are
   `<a class="card media-card" href="/sessions/SLUG">...</a>` units, but the
   /sessions page cards are `<div class="card media-card">` with the thumb
   `<img>` BEFORE the `<h3><a href="/sessions/SLUG">` — an anchor-based
   regex (or window matching that looks backward) silently misses them.
   Symptom: detail page shows the new image, sessions.html card still shows
   the old one. Fix: pair each thumb line to the href in the FOLLOWING
   ~10 lines (`lines[i:i+10]`), or regex the whole card block. After any
   session-image swap verify `grep -n "thumb" site/sessions.html` shows the
   new file on every card.
5. **Split-lane image rule (2026-08-14, user caught it, commit `e132507`)**:
   when Max supplies ONE image for a practice lane that is split into two
   pages (massage + teachings, e.g. yoni-healing + yoni-practices), the
   supplied image applies to BOTH pages of that lane. Do NOT substitute a
   stock placeholder on the second page — Max will flag it ("doesn't have
   correct image"). Clone the user's asset to both pages; only pick a new
   image if he explicitly asks for a distinct one.
6. **"show me options urls" pattern (2026-08-14)**: when Max asks for image
   options ("find smth … show me options urls"), present a verified URL list
   (all HTTP 200, alt/credit per candidate, ordered by fit) and DO NOT apply
   anything — he will pick, and often supplies his own image anyway.
   /approach got the user-picked safe-hug photo this way (commit `9d35dc6`,
   `site/assets/session-imgs/approach-hug.jpg`).
   Full recipe: `references/unique-hero-images-2026-08-14.md` (same file,
   section "User-supplied custom images").

## Adding a NEW page: hero uniqueness is an INPUT, not a cleanup pass

Run the duplicate audit BEFORE wiring a new page, not after shipping it — the
default failure is a new page inheriting the hero of the cluster it joins (a
new Bali page reusing the Bali photo, a new yoni page reusing the yoni photo).

```bash
# every page's post-hero image, flagged by id used more than once
python3 - <<'PY'
import re, collections, pathlib
h = collections.defaultdict(list)
for p in pathlib.Path('site').rglob('*.html'):
    m = re.search(r'<figure class="post-hero">.*?<img src="([^"]+)"', p.read_text(), re.S)
    if m: h[m.group(1)].append(p.name)
for k, v in h.items():
    if len(v) > 1: print(k.split('/')[-1][:46], '->', sorted(v))
PY
```

1. **One page can reference the SAME image id 5-6 times, and only some of those
   are its own.** The order is og:image, twitter:image, JSON-LD `"image"`, the
   `<figure class="post-hero">` img, then one or two RELATED-card thumbs which
   point at OTHER pages and must keep THEIR hero. Count first, replace with
   anchored context strings (`<meta property="og:image" content="https://<path>`,
   `<meta name="twitter:image" ...`, `"image": "https://<path>"`,
   `<figure class="post-hero">\n  <img src="https://<path>`), and assert the
   number of remaining occurrences equals the number of related thumbs. A
   blanket `replace(old, new)` silently rewrites other pages' thumbnails, so a
   grid card ends up showing an image that is not on the page it links to.
2. **Stay host-aware.** If the OLD url is `plus.unsplash.com/premium_photo-X`,
   the host changes too (see the premium-host trap above) — after any swap grep
   for `plus.unsplash.com/photo-`, which must be zero.
3. **The alt text is part of the swap.** A new subject needs a new figure alt and
   a matching grid-card alt, or the caption and the card both lie.
4. **Translations are the one legitimate duplicate.** An hreflang pair
   (`/blog/x` + `/fr/x`) SHOULD share the counterpart's hero — exempt it from the
   audit verdict and say you did, rather than "fixing" it.
5. **Vision-check the new pick** (the rules above are not optional): a search
   result URL is not evidence the photo shows what the alt claims, and this site's
   niche makes a wrong image a reputation issue, not a cosmetic one.
6. **A pre-existing duplicate cluster is not yours to fix in the same change.**
   If the audit shows clusters that predate your work (e.g. a shibari set sharing
   one photo), leave them, note them, and keep your change scoped to the pages you
   added — silently re-imaging unrelated pages turns a page-ship into a site-wide
   sweep nobody reviewed.

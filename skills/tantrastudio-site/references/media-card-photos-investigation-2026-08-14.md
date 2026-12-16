# Media-card / photos blocks investigation — 2026-08-14 (follow-up to header fix)

User: "better but still this block does not render card media-card on most articles + photos blocks"
(screenshot: `/Users/maxpetrusenko/Desktop/Screenshot 2026-08-14 at 8.41.41 PM.png` — note U+202F
in filename; copy to /tmp before OCR/vision, see macos-screenshot-ocr skill).

## What was actually true (verified live, don't re-investigate)

1. **/sessions media-cards DO render.** Pixel-analysis of the user's screenshot crops:
   `crop_left` avg (204,191,184) with 48,906 distinct colors, `crop_right` 17,262 distinct
   colors — real photos loaded, not blank boxes. DOM in their DevTools matched live:
   `.card.media-card > .thumb > img` with computed `width:100%; height:100%;
   object-fit:cover` (site.css:106) + `img { max-width:100% }` (site.css:181).
   The `img [Attributes Style] { width:640px; aspect-ratio:auto 640/400; height:400px }`
   in DevTools is the HTML attribute layer, NOT a rendering failure.

2. **Blog articles have NO media-card or photos markup at all.** `grep -o 'class="[^"]*"'`
   across `site/blog/*.html`: only `post-hero` figures (48), plain `card` (50 = the
   twitter:card meta + index cards), `tag`, `post`, `lede`. Live check on /blog/shibari:
   `{imgs:1, figures:["post-hero"], cards:0}`. So "media-card/photos don't render on
   most articles" is really **the photography is missing from the article experience**,
   not a CSS/JS failure.

3. **Blog index cards are text-only.** Live /blog: 50 `.grid .card`, ALL `hasImg:false`,
   `mediaCards:0`, `imgs:[]`. Compare: index.html + sessions.html use `.card.media-card`
   with `.thumb` images — the visual inconsistency the user is pointing at.

4. **Article hero renders tiny + distorted.** `.post-hero { max-width:360px }` and
   `.post-hero img { width:100%; height:auto }` → live /blog/gong: img renders 360×233
   from natural 1600×1035, `object-fit: fill`. Not broken, but far smaller than the
   sessions-page cards.

5. **maxpetrusenko.com spirituality articles use lazy SVG covers that don't fire on
   initial render.** /spirituality/blog/what-is-kyo-tai: 4 article images, only 1 loaded
   (`complete:true`), 3 stuck `complete:false naturalWidth:0`:
   `spirit-kyo-tai-session.svg`, `spirit-questions-screening.svg`, `spirit-temple-space.svg`.
   They're lazy and SVG (also bad for prefetch/OG). Check each with
   `img.complete && img.naturalWidth===0` AFTER scroll — lazy images legitimately report
   `complete:false, w:0` until scrolled into view, so scroll before calling anything broken.

6. **New regression in the user's screenshot**: on /sessions, scrolling so the
   "Body-first regulation" practice-block sits under the sticky header hides the desc
   line ("return you to presence — the foundation of every Tantra Studio session")
   behind the pinned `.site-header` (sticky, top:0). Needs scroll-margin/scroll-padding
   on sections so anchored/scrolled content clears the header.

## RESOLVED 2026-08-14 (commit 4558a3c, deployed + live-verified) — do not re-investigate

All pending items below were fixed in one batch (52 files: site.css + 51 blog html):

- **Blog index → media-cards.** Scripted transform: every `<div class="card">` in
  `site/blog/index.html` became `<div class="card media-card">` with a
  `.thumb` (640w crop from images.json hero) + `.media-body` wrapper. Verified:
  `{mediaCards:50, thumbs:50, broken:0}` live on tantrastudio.app/blog.
- **Related-article block on every article.** Each `site/blog/*.html` gained a
  `section.post-related` ("Keep reading") with 3 `.card.media-card` thumbnails,
  inserted right before the closing `</div>\n  </article>`. Relatedness via topic
  clusters (tantra basics / somatic / couples / energy / lingam-yoni / shibari /
  city) with a fill-from-other-clusters fallback. Live: `{related:3, relatedBroken:0}`.
- **Hero widened 360px → 720px** (`.post-hero`, `.post figure`) so article photos
  actually render large; added `.photos` grid block CSS (16/10 cards w/ captions)
  for future multi-image galleries.
- **Sticky-header overlap fixed**: `html { scroll-padding-top: 92px }` — anchored
  and scrolled content now clears the 74px sticky header (verified
  `practice-block top:79 > header bottom:74` on /sessions).
- **Deploy**: `./site-tools/publish.sh` (validate → wrangler deploy → IndexNow) →
  `PUBLISH OK`; live checks all 200.

### Durable repo facts learned while fixing

- **images.json only covers ~25 non-city slugs.** The 24 city/reddit article slugs
  are NOT in `site/blog/images.json` — their heroes must be scraped from each
  article's own `property="og:image"` (or `post-hero` alt). Two reddit pages
  (fort-lauderdale, miami) have NO hero at all → fallback to a generic spa image
  for thumbs.
- Blog index has exactly 50 cards, all slugs resolvable to images.json OR the
  og:image scrape. `validate-site.py` passes after the transform.
- Local preview BEFORE deploy: `cd site && python3 -m http.server 8899` then
  browse `localhost:8899/blog/index.html` — nested pages need the `.html` suffix
  (python http.server has no clean-URL rewriting; CF Pages does).
- **Image-selection subagent (user's explicit ask) was dispatched but NOT applied
  at session end**: shibari (photo-1518241353330-0f7941c2d9b5 = lotus, shared with
  tantra-and-boundaries) and sadhu-nails (photo-1508672019048-805c876b67e2 =
  sunrise, shared with nervous-system-reset + after-session-integration) still need
  dedicated topic images tagged in images.json + the 640w thumbs on sessions.html +
  post-hero in the articles. Check delegation result before touching them.

## Techniques that worked

- Pixel-blankness probe for "is the image actually rendering": PIL crop + count distinct
  colors — thousands of distinct colors = real photo; near-uniform = blank/broken.
  Fast and deterministic when vision_analyze is flaky.
- Lazy-load check: `scrollTo` first, THEN re-read `img.complete/naturalWidth`; the
  predicate for broken is `complete && naturalWidth===0`.
- Reproduce at the USER's viewport: `$B viewport 1493x787 --scale 2` matched the
  2986×1574 @2x screenshot (same as the 1211/2422 pair from the header fix).

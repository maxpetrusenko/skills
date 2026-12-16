# Favicon / og:image / Google SERP icon audit — 2026-08-14

Max's complaint: "in google search the icon is still a green yellow circle."
Screenshot showed tantrastudio.app/sessions — the SERP favicon was Google's
default colored circle because the site's declared favicon didn't meet Google's
requirements. Same class of problem existed on maxpetrusenko.com.

## Google SERP favicon requirements (the rules that matter)

- Google does NOT use SVG favicons in SERP. Serve PNG or ICO.
- The favicon must be >= 48px (Google's docs recommend 48px+ / multiples of 48).
  A single 32x32 link is too small → default circle.
- Apple touch icons must be PNG (180x180), not SVG (iOS ignores SVG).
- Google caches the icon for days after re-crawl — asset 200 now, SERP refresh lags.

## tantrastudio.app (static site, Cloudflare Pages `tantra-studio`)

Before: only `<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">`
in every page head; no og:image on 17 main pages (twitter:card was
`summary_large_image` with no image → broken shares).

Fix (commit df6822a, all 71 site HTML files bulk-updated):
1. Favicon set: 16/32/48/96 PNGs + `/favicon.ico` (multi-size ICO from Pillow,
   `fav32.save('favicon.ico', format='ICO', sizes=[(16,16),(32,32),(48,48)])`)
   + apple-touch-icon 180. favicon-48/-96 existed in `site/assets/` but were
   never linked.
2. Generated `site/assets/og-default.png` 1200x630 branded card (logo-hands +
   brand colors from site.css: bg #e8e8e5, ink #111110, accent #fec76f).
3. Added `og:image` + `twitter:image` to the 17 pages that lacked them
   (404.html, about, approach, blog/index, faq, index, inquiry, modalities,
   practitioners, privacy, referral, research, reviews, sessions, trust, 2
   reddit pages).
4. Sitemap: leave `/blog` (no slash) — validator + canonical + Cloudflare 308
   convention is `/blog` → maps to blog/index.html; changing to `/blog/` makes
   `validate-site.py` fail ("no file for sitemap URL"). Google handles the 308.
5. Stale untracked `site/sessions/lingam-healing.html` + `yoni-healing.html`
   exist on disk but NOT in git (content moved to /blog/) — do not `git add site/`
   blindly; unstage them.

Deploy: `./site-tools/publish.sh` (validate → wrangler pages deploy
`--project-name=tantra-studio --branch=main` → IndexNow ping). Verify live:
`curl -s -o /dev/null -w "%{http_code}" https://tantrastudio.app/assets/favicon-96.png`
etc. Custom domain lags ~20s after deploy; first curl can 404 — sleep + re-curl.

## maxpetrusenko.com (Next.js, Cloudflare Pages `maxpetrusenko-nextjs`)

Before: `<link rel="icon" href="/favicon.svg">` + `/apple-touch-icon.svg` (SVG
only → Google default circle). Default og:image `og-default.svg` (SVG ignored by
WhatsApp/LinkedIn/X). 16 article pages used `.svg` covers as og:image. And the
og PNGs referenced by /spirituality metadata were NEVER committed to main →
404 on live.

Fix (worktree clean-ship from origin/main, commits on main):
1. Generated PNG favicon set from `images/brand-mark.svg` (teal→gold "M"):
   `sips -s format png images/brand-mark.svg --out /tmp/brand-mark.png` then
   Pillow resize to 16/32/48/96 + 180 apple-touch-icon.png + favicon.ico.
2. Updated icons in BOTH `nextjs/app/layout.tsx` AND `nextjs/lib/seo/metadata.ts`
   (array of PNG sizes + /favicon.ico + apple: "/apple-touch-icon.png").
3. `nextjs/config/site.ts` `SEO_DEFAULTS.ogImage` → `/images/og-home.png`.
   `blog/[slug]/page.tsx` fallback → `/images/og-home.png`.
4. Converted all 20 `nextjs/public/images/article-covers/*.svg` → `.png` via
   `sips -s format png`, rewrote 16 page.tsx `ogImage:` refs `.svg` → `.png`
   (regex: `ogImage:\s*["'](/images/article-covers/[^"']+)\.svg["']`).
5. Copied `og-home.png` / `og-tech.png` / `og-spirituality.png` from the feature
   branch into the worktree so they get COMMITTED to main (they were branch-only,
   which is why live /spirituality og:image 404'd).

Verify with `git cat-file -e origin/main:nextjs/public/images/og-home.png` and
`curl -s -o /dev/null -w "%{http_code}" https://www.maxpetrusenko.com/images/og-home.png`.

## Lessons

- The green-yellow SERP circle is almost always "favicon missing / SVG / <48px".
  Grep the live head for `<link rel="icon"` before touching anything.
- Assets referenced by metadata MUST be committed to origin/main — a branch-only
  asset 404s in prod even when the metadata change deployed fine.
- Two icon declaration points in Next.js (root layout + metadata helper).
